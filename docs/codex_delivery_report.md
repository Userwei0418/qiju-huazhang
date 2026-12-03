已交付古籍扩充 SQL、30 题检索评测和两份国赛答辩材料。改动仅落在指定路径。

- [古籍扩充 SQL](/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/deploy/sql/init/03_expanded_classical_corpus.sql) 新增 18 个文档、32 个父块、64 个子块、33 个图谱实体、55 条关系及 87 条映射。新增引文附底本入口，按刊本将《园冶·借景》定位到卷三。
- [30 题评测集](/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/knowledge-corpus/rag_benchmark_suite.json)、[纯 Python 评测脚本](/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/knowledge-corpus/evaluate_hybrid_rrf.py)和[实测报告](/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/knowledge-corpus/RAG_EVAL_REPORT.md)均已生成，报告可复跑得到相同输出。
- [五分钟路演逐字稿与演示剧本](/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/competition-pack/01-国赛路演答辩逐字稿与演示剧本.md)覆盖五大模块、操作节奏和追问备答。[团队分工与软著提纲](/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/competition-pack/02-团队分工与软件著作权材料提纲.md)覆盖三人、五人两套配置。实机动线按总体设计编排，尚未联调验收。

| 离线检索策略 | Top-3 | Top-5 | MRR |
|---|---:|---:|---:|
| 单路向量 | 100.0% | 100.0% | 0.9333 |
| 单路关键词（BM25） | 90.0% | 93.3% | 0.8575 |
| 双路 RRF | 100.0% | 100.0% | 0.9500 |

RRF 与单路向量的总体命中率持平，整体 MRR 小幅提升。空间诊断子集的 MRR 从 0.9750 降到 0.9250，报告保留了逐题排名。评测使用项目内人工标注的查询向量，指标衡量古籍证据定位。

**数据库验证通过。** PostgreSQL 17.12 按 01→02→03 成功导入，重跑 03 后六张目标表的数据快照一致。新增向量均为 12 维，L2 范数最大误差约为 7.6×10⁻¹³。