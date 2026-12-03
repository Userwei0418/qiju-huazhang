#!/usr/bin/env python3
"""Evaluate parent evidence retrieval on the PostgreSQL seed files."""

import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import unicodedata

HERE = Path(__file__).resolve().parent
INIT = HERE.parent / "deploy" / "sql" / "init"
RRF_K = 60
DEPTH = 20
TOPICS = 12
UNIT_TOLERANCE = 2e-12
BM25_K1 = 1.2
BM25_B = 0.75

# The project seed VALUES contain SQL strings, IDs and float arrays.
SQL_VALUE = re.compile(
    r"\s*(?:('(?:[^']|'')*')|(ARRAY\[[^\]]*\])|([+-]?\d+))"
    r"(?:\s*::(?:jsonb|double precision\[\]))?\s*"
)
WORD_SPAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]+|[a-z0-9]+")


@dataclass(frozen=True)
class Child:
    id: int
    parent_id: int
    text: str
    embedding: tuple


def read_insert(sql, table):
    match = re.search(
        rf"^INSERT INTO {table}\s*\(([^)]+)\)\s+VALUES\s+(.*?)\nON CONFLICT\b",
        sql,
        re.MULTILINE | re.DOTALL,
    )
    if match is None:
        raise ValueError(f"找不到 {table} 的 VALUES 段")
    columns = [column.strip() for column in match[1].split(",")]
    pending = match[2].strip()
    while pending:
        if not pending.startswith("("):
            raise ValueError(f"{table} 预期一行 VALUES，实际为 {pending[:50]!r}")
        pending = pending[1:]
        values = []
        for field in columns:
            value = SQL_VALUE.match(pending)
            if value is None:
                raise ValueError(f"{table}.{field} 无法解析 {pending[:50]!r}")
            string, array, integer = value.groups()
            if string is not None:
                parsed = string[1:-1].replace("''", "'")
            elif array is not None:
                parsed = tuple(float(item) for item in array[6:-1].split(","))
            else:
                parsed = int(integer)
            values.append(parsed)
            separator = ")" if len(values) == len(columns) else ","
            pending = pending[value.end():]
            if not pending.startswith(separator):
                raise ValueError(f"{table}.{field} 缺少 {separator!r}")
            pending = pending[1:]
        yield dict(zip(columns, values))
        pending = pending.lstrip()
        if pending:
            if not pending.startswith(",") or not pending[1:].strip():
                raise ValueError(f"{table} 的 VALUES 行之间缺少下一行")
            pending = pending[1:].lstrip()


def unit_vector(values, label, *, require_unit=True):
    if len(values) != TOPICS or any(
        type(value) not in (int, float) or not math.isfinite(value) for value in values
    ):
        raise ValueError(f"{label} 必须为 {TOPICS} 维有限数值")
    norm = math.hypot(*values)
    if not norm or (require_unit and abs(norm - 1) > UNIT_TOLERANCE):
        raise ValueError(f"{label} 向量范数无效，得到 {norm:.15g}")
    return tuple(value / norm for value in values)


def load_corpus(seed_sql, expanded_sql):
    documents, parents, children = {}, {}, {}
    for expanded, sql in enumerate((seed_sql, expanded_sql)):
        for row in read_insert(sql, "kb_document"):
            if row["id"] in documents:
                raise ValueError(f"文档 ID 重复 {row['id']}")
            documents[row["id"]] = row
        for row in read_insert(sql, "kb_chunk_parent"):
            if row["id"] in parents or row["doc_id"] not in documents:
                raise ValueError(f"父块 ID 重复或文档不存在 {row['id']}")
            parents[row["id"]] = row
        for row in read_insert(sql, "kb_chunk_child"):
            child_id = row["id"]
            if child_id in children or row["parent_id"] not in parents:
                raise ValueError(f"子块 ID 重复或父块不存在 {child_id}")
            children[child_id] = Child(
                child_id,
                row["parent_id"],
                row["chunk_text"] + " " + row["keywords"],
                unit_vector(row["embedding"], f"子块 {child_id}", require_unit=bool(expanded)),
            )
    return documents, parents, list(children.values())


def validate_cases(suite, documents, parents, children):
    if suite["schema_version"] != 1 or len(suite["topic_axes"]) != TOPICS:
        raise ValueError("评测集版本或主题轴配置有误")
    cases = suite["cases"]
    if len(cases) != 30 or len({case["id"] for case in cases}) != 30:
        raise ValueError("标准评测集必须有 30 道题且 ID 唯一")
    if len({case["question"] for case in cases}) != len(cases):
        raise ValueError("评测题问题有重复")
    sources_with_children = {child.parent_id for child in children}
    for case in cases:
        case_id = case["id"]
        unit_vector(case["query_vector"], case_id)
        if not case["question"].strip() or not case["expected_sources"]:
            raise ValueError(f"{case_id} 缺少问题或预期证据")
        for source in case["expected_sources"]:
            parent_id = source["parent_id"]
            if parent_id not in sources_with_children:
                raise ValueError(f"{case_id} 的证据父块 {parent_id} 不存在或无法检索")
            parent = parents[parent_id]
            doc = documents[parent["doc_id"]]
            chapter = doc["chapter_name"] + " " + parent["section_title"]
            keywords = source["chapter_keywords"]
            if (
                source["book_title"] != doc["book_title"]
                or not keywords
                or any(not keyword or keyword not in chapter for keyword in keywords)
            ):
                raise ValueError(f"{case_id} 的预期书目或章节词与父块 {parent_id} 不一致")
    return cases


def tokenize(value):
    normalized = unicodedata.normalize("NFKC", value).casefold()
    for span in WORD_SPAN.findall(normalized):
        if span.isascii():
            yield span
        else:
            for width in (2, 3):
                for start in range(len(span) - width + 1):
                    yield span[start:start + width]


class KeywordIndex:
    def __init__(self, children):
        self.term_counts = {child.id: Counter(tokenize(child.text)) for child in children}
        self.lengths = {child_id: sum(counts.values()) for child_id, counts in self.term_counts.items()}
        frequency = Counter(token for counts in self.term_counts.values() for token in counts)
        self.avg_length = math.fsum(self.lengths.values()) / len(children)
        self.idf = {
            token: math.log1p((len(children) - count + 0.5) / (count + 0.5))
            for token, count in frequency.items()
        }

    def score(self, child, query_tokens):
        counts = self.term_counts[child.id]
        length_norm = 1 - BM25_B + BM25_B * self.lengths[child.id] / self.avg_length
        return math.fsum(
            self.idf[token] * counts[token] * (BM25_K1 + 1)
            / (counts[token] + BM25_K1 * length_norm)
            for token in query_tokens
            if token in counts
        )


def rank_parents(scored_children, *, positive_only=False):
    ordered = sorted(scored_children, key=lambda pair: (-pair[0], pair[1].id))
    parents = dict.fromkeys(
        child.parent_id for score, child in ordered if not positive_only or score > 0
    )
    return list(parents)[:DEPTH]


def fuse_rrf(*rankings):
    scores = Counter()
    for ranking in rankings:
        for rank, parent_id in enumerate(ranking, 1):
            scores[parent_id] += 1 / (RRF_K + rank)
    return sorted(scores, key=lambda parent_id: (-scores[parent_id], parent_id))


def first_rank(ranking, relevant):
    return next((rank for rank, parent in enumerate(ranking, 1) if parent in relevant), None)


def evaluate(cases, children):
    index = KeywordIndex(children)
    for case in cases:
        vector = unit_vector(case["query_vector"], case["id"])
        query_tokens = sorted(set(tokenize(case["question"])))
        vector_rank = rank_parents(
            (math.fsum(a * b for a, b in zip(vector, child.embedding)), child)
            for child in children
        )
        keyword_rank = rank_parents(
            ((index.score(child, query_tokens), child) for child in children),
            positive_only=True,
        )
        rankings = (vector_rank, keyword_rank, fuse_rrf(vector_rank, keyword_rank))
        relevant = {source["parent_id"] for source in case["expected_sources"]}
        yield case, [first_rank(ranking, relevant) for ranking in rankings], rankings


METHODS = ("单路向量", "单路关键词（BM25）", "双路 RRF")


def metrics(ranks):
    count = len(ranks)
    top3 = sum(rank is not None and rank <= 3 for rank in ranks)
    top5 = sum(rank is not None and rank <= 5 for rank in ranks)
    mrr = math.fsum(1 / rank for rank in ranks if rank is not None) / count
    return top3, top5, mrr


def append_metrics(lines, results):
    count = len(results)
    lines += [
        "| 检索策略 | Top-3 命中率 | Top-5 命中率 | MRR |",
        "| --- | ---: | ---: | ---: |",
    ]
    for method, ranks in zip(METHODS, zip(*(ranks for _, ranks, _ in results))):
        top3, top5, mrr = metrics(ranks)
        lines.append(f"| {method} | {top3}/{count}（{top3 / count:.1%}） | "
                     f"{top5}/{count}（{top5 / count:.1%}） | {mrr:.4f} |")


def render_report(results, parent_count, child_count, inputs):
    count = len(results)
    lines = [
        "# 栖居华章古籍检索离线评测报告",
        "",
        f"在同一批 {count} 道题、{parent_count} 个父块、{child_count} 个子块上比较三种检索策略。"
        "候选来自 02 基础种子和 03 扩充种子。旧种子的引文及卷次沿用原数据参与排序，评测证据标注使用本次核校的父块。",
        "",
    ]
    append_metrics(lines, results)
    lines += ["", "## 分题型结果", ""]
    for category in dict.fromkeys(case["category"] for case, _, _ in results):
        subset = [result for result in results if result[0]["category"] == category]
        lines += [f"### {category}（{len(subset)} 题）", ""]
        append_metrics(lines, subset)
        lines.append("")
    lines += [
        "## 测量口径",
        "",
        f"- 两路均以子块为检索单位，返回父块。每条路线按分数降序扫描子块，"
        f"同一父块保留最佳子块，只取前 {DEPTH} 个不同父块。同分子块按 ID 升序。",
        "- 向量路计算 12 维余弦相似度。两组种子的向量都按范数参与余弦计算，"
        "另对新增子块和评测查询校验 12 维 L2 单位范数。",
        f"- 关键词路对问题、子块正文与关键词作 NFKC 归一化，使用中文双字和三字片段及英文数字词，"
        f"运行 BM25（k1={BM25_K1}，b={BM25_B}），仅召回正分候选。",
        f"- RRF 用父块名次累加 1 / ({RRF_K} + rank)，合并两路候选，同分按父块 ID 升序。",
        "- Top-K 指前 K 个父块含预期证据的题目比例。MRR 在各方法返回的完整候选榜计算首个"
        "正确父块的倒数排名后取均值，未命中记为 0。书目与章节关键词只用于校验评测标签。",
        "",
        "题目、证据和查询主题由项目内人工标注。本次测量覆盖检索与父块定位。"
        "线上自动查询向量、PostgreSQL 全文检索实现、图谱扩展、答案质量、交互时延及跨语料泛化需各自验证。",
        "",
        "## 逐题追踪",
        "",
        "名次从 1 开始，破折号表示该路候选未召回预期父块。末列展示 RRF 前五个父块 ID。",
        "",
        "| 题号 | 标注证据父块 | 向量首命中 | 关键词首命中 | RRF 首命中 | RRF 前五 |",
        "| --- | --- | ---: | ---: | ---: | --- |",
    ]
    for case, ranks, rankings in results:
        expected = "、".join(str(source["parent_id"]) for source in case["expected_sources"])
        rank_cells = " | ".join(str(rank) if rank is not None else "—" for rank in ranks)
        top_five = "、".join(str(parent) for parent in rankings[-1][:5])
        lines.append(f"| {case['id']} | {expected} | {rank_cells} | {top_five} |")
    lines += [
        "",
        "## 复现",
        "",
        "在项目根目录执行 `python3 knowledge-corpus/evaluate_hybrid_rrf.py`，即可重生成本报告。",
        "",
        "| 输入文件 | SHA-256 |",
        "| --- | --- |",
    ]
    lines.extend(f"| `{path.name}` | `{sha256(data).hexdigest()}` |" for path, data in inputs)
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=Path, default=INIT / "02_seed_classics_and_artifacts.sql")
    parser.add_argument("--expanded", type=Path, default=INIT / "03_expanded_classical_corpus.sql")
    parser.add_argument("--suite", type=Path, default=HERE / "rag_benchmark_suite.json")
    parser.add_argument("--report", type=Path, default=HERE / "RAG_EVAL_REPORT.md")
    args = parser.parse_args()
    try:
        inputs = [(path, path.read_bytes()) for path in (args.seed, args.expanded, args.suite)]
        seed_sql, expanded_sql, suite_json = [data.decode("utf-8") for _, data in inputs]
        documents, parents, children = load_corpus(seed_sql, expanded_sql)
        cases = validate_cases(json.loads(suite_json), documents, parents, children)
        results = list(evaluate(cases, children))
        args.report.write_text(render_report(results, len(parents), len(children), inputs), encoding="utf-8")
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.exit(1, f"评测失败：{error}\n")
    for method, ranks in zip(METHODS, zip(*(ranks for _, ranks, _ in results))):
        top3, top5, mrr = metrics(ranks)
        print(f"{method}  Top-3 {top3}/{len(cases)}  Top-5 {top5}/{len(cases)}  MRR {mrr:.4f}")
    print(f"报告已写入 {args.report}")


if __name__ == "__main__":
    main()
