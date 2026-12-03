package com.qiju.service;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.qiju.model.QijuModels.*;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

import java.util.*;
import java.util.stream.Collectors;

@Service
public class ClassicalHybridRetriever {
    private static final Logger log = LoggerFactory.getLogger(ClassicalHybridRetriever.class);

    private final JdbcTemplate jdbc;
    private final SpatialRuleAnalyzer spatialAnalyzer;
    private final ObjectMapper mapper;

    @Value("${qiju.ai.llm-base-url:https://api.deepseek.com/v1}")
    private String llmBaseUrl;

    @Value("${qiju.ai.llm-api-key:}")
    private String llmApiKey;

    @Value("${qiju.ai.llm-model:deepseek-chat}")
    private String llmModel;

    public ClassicalHybridRetriever(JdbcTemplate jdbc, SpatialRuleAnalyzer spatialAnalyzer, ObjectMapper mapper) {
        this.jdbc = jdbc;
        this.spatialAnalyzer = spatialAnalyzer;
        this.mapper = mapper;
    }

    /**
     * Multi-stage Parent-Child Hybrid Retrieval:
     * 1) Semantic cosine_similarity over child chunk vectors
     * 2) Lexical keyword / tsvector score over child chunks
     * 3) Reciprocal Rank Fusion (RRF) -> Parent chunk deduplication & traceback
     */
    public List<CitationDto> retrieveCitations(String keywordQuery, double[] queryVec, int topK) {
        String vecLiteral = Arrays.stream(queryVec)
                .mapToObj(d -> String.format(Locale.US, "%.5f", d))
                .collect(Collectors.joining(",", "ARRAY[", "]::double precision[]"));

        String query = keywordQuery == null ? "" : keywordQuery.trim();
        String[] tokens = query.split("\\s+");
        List<String> cleanTokens = Arrays.stream(tokens)
                .map(String::trim)
                .filter(s -> s.length() >= 2)
                .distinct()
                .limit(10)
                .toList();

        // Semantic ranking query
        String sqlVec = """
                SELECT c.parent_id, cosine_similarity(c.embedding, %s) AS sim
                FROM kb_chunk_child c
                ORDER BY sim DESC, c.id
                LIMIT 10
                """.formatted(vecLiteral);

        List<Map<String, Object>> vecRows = jdbc.queryForList(sqlVec);
        Map<Long, Double> rrfScores = new HashMap<>();
        int kConst = 10;
        for (int rank = 0; rank < vecRows.size(); rank++) {
            Long pid = ((Number) vecRows.get(rank).get("parent_id")).longValue();
            rrfScores.merge(pid, 1.0 / (kConst + rank + 1), Double::sum);
        }

        // Match explicit query tokens and corpus keywords embedded in unsegmented Chinese questions.
        List<Map<String, Object>> allChildRows = jdbc.queryForList(
                "SELECT parent_id, chunk_text, keywords FROM kb_chunk_child ORDER BY id");
        List<Map.Entry<Long, Integer>> lexHits = new ArrayList<>();
        for (Map<String, Object> row : allChildRows) {
            Long pid = ((Number) row.get("parent_id")).longValue();
            String keywords = (String) row.get("keywords");
            String searchableText = row.get("chunk_text") + " " + keywords;
            Set<String> matches = new HashSet<>();
            for (String token : cleanTokens) {
                if (searchableText.contains(token)) matches.add(token);
            }
            for (String keyword : keywords.split("\\s+")) {
                if (keyword.length() >= 2 && query.contains(keyword)) matches.add(keyword);
            }
            if (!matches.isEmpty()) {
                lexHits.add(Map.entry(pid, matches.size()));
            }
        }
        lexHits.sort((a, b) -> Integer.compare(b.getValue(), a.getValue()));
        for (int rank = 0; rank < lexHits.size(); rank++) {
            Long pid = lexHits.get(rank).getKey();
            rrfScores.merge(pid, 1.0 / (kConst + rank + 1), Double::sum);
        }

        List<Long> topParentIds = rrfScores.entrySet().stream()
                .sorted(Map.Entry.<Long, Double>comparingByValue().reversed()
                        .thenComparing(Map.Entry.comparingByKey()))
                .limit(topK)
                .map(Map.Entry::getKey)
                .toList();

        if (topParentIds.isEmpty()) {
            return List.of();
        }

        String parentPlaceholders = String.join(",", Collections.nCopies(topParentIds.size(), "?"));
        List<Map<String, Object>> parents = jdbc.queryForList("""
                SELECT p.id, d.book_title, d.author_dynasty, p.section_title, p.classical_text, p.vernacular_note
                FROM kb_chunk_parent p
                JOIN kb_document d ON d.id = p.doc_id
                WHERE p.id IN (%s)
                """.formatted(parentPlaceholders), topParentIds.toArray());

        Map<Long, Map<String, Object>> parentMap = new HashMap<>();
        for (Map<String, Object> r : parents) {
            parentMap.put(((Number) r.get("id")).longValue(), r);
        }

        double maxRrf = rrfScores.values().stream().mapToDouble(Double::doubleValue).max().orElse(0.1);
        List<CitationDto> result = new ArrayList<>();
        for (Long pid : topParentIds) {
            Map<String, Object> r = parentMap.get(pid);
            if (r == null) continue;
            double normScore = Math.round((0.72 + 0.26 * (rrfScores.get(pid) / maxRrf)) * 100.0) / 100.0;
            result.add(new CitationDto(
                    (String) r.get("book_title"),
                    (String) r.get("author_dynasty"),
                    (String) r.get("section_title"),
                    (String) r.get("classical_text"),
                    (String) r.get("vernacular_note"),
                    normScore
            ));
        }
        return result;
    }

    /**
     * 2-Hop Knowledge Graph Subgraph Expansion from seed entities
     */
    public KgSubgraphDto expandTwoHopGraph(Collection<String> seedKeys) {
        if (seedKeys == null || seedKeys.isEmpty()) {
            return loadFullGraph();
        }
        Set<String> visited = new LinkedHashSet<>(seedKeys);
        List<KgEdgeDto> edges = new ArrayList<>();
        Set<String> edgeDedup = new HashSet<>();

        Set<String> frontier = new LinkedHashSet<>(seedKeys);
        for (int hop = 0; hop < 2 && !frontier.isEmpty(); hop++) {
            List<String> fList = new ArrayList<>(frontier);
            String ph = String.join(",", Collections.nCopies(fList.size(), "?"));
            List<Object> relArgs = new ArrayList<>(fList.size() * 2);
            relArgs.addAll(fList);
            relArgs.addAll(fList);
            List<Map<String, Object>> rels = jdbc.queryForList("""
                    SELECT source_key, target_key, relation_type
                    FROM kg_relation
                    WHERE source_key IN (%s) OR target_key IN (%s)
                    """.formatted(ph, ph), relArgs.toArray());
            Set<String> nextFrontier = new LinkedHashSet<>();
            for (Map<String, Object> rel : rels) {
                String src = (String) rel.get("source_key");
                String dst = (String) rel.get("target_key");
                String label = (String) rel.get("relation_type");
                String sig = src + "->" + dst + ":" + label;
                if (edgeDedup.add(sig)) {
                    edges.add(new KgEdgeDto(src, dst, label));
                }
                if (visited.add(src)) nextFrontier.add(src);
                if (visited.add(dst)) nextFrontier.add(dst);
            }
            frontier = nextFrontier;
        }

        if (visited.isEmpty()) return new KgSubgraphDto(List.of(), List.of());
        List<String> vList = new ArrayList<>(visited);
        String nodePh = String.join(",", Collections.nCopies(vList.size(), "?"));
        List<KgNodeDto> nodes = jdbc.query("""
                SELECT entity_key, name, entity_type, era, description
                FROM kg_entity
                WHERE entity_key IN (%s)
                """.formatted(nodePh),
                (rs, i) -> new KgNodeDto(
                        rs.getString("entity_key"),
                        rs.getString("name"),
                        rs.getString("entity_type"),
                        rs.getString("era"),
                        rs.getString("description")
                ), vList.toArray());
        return new KgSubgraphDto(nodes, edges);
    }

    public KgSubgraphDto loadFullGraph() {
        List<KgNodeDto> nodes = jdbc.query(
                "SELECT entity_key, name, entity_type, era, description FROM kg_entity",
                (rs, i) -> new KgNodeDto(rs.getString("entity_key"), rs.getString("name"),
                        rs.getString("entity_type"), rs.getString("era"), rs.getString("description")));
        List<KgEdgeDto> edges = jdbc.query(
                "SELECT source_key, target_key, relation_type FROM kg_relation",
                (rs, i) -> new KgEdgeDto(rs.getString("source_key"), rs.getString("target_key"), rs.getString("relation_type")));
        return new KgSubgraphDto(nodes, edges);
    }

    public MentorInspectResponse inspectScene(IslandSceneJson scene, String question) {
        SpatialRuleAnalyzer.SpatialAnalysisResult analysis = spatialAnalyzer.analyze(scene, question);
        List<CitationDto> citations = retrieveCitations(analysis.ragKeywordQuery(), analysis.queryEmbedding(), 3);
        KgSubgraphDto kg = expandTwoHopGraph(analysis.seedEntityKeys());

        String providerMode = "LOCAL_HYBRID_RAG";
        String commentary = buildDeterministicInspectionCommentary(analysis, citations);

        if (llmApiKey != null && !llmApiKey.isBlank()) {
            String cloudText = tryCallCloudLlm(
                    "你是《栖居华章》随行营造先生，熟读明代文震亨《长物志》、计成《园冶》与北宋《营造法式》。请用温润典雅又简明易懂的中文（140字以内）点评当前用户3D居室布局，结合已检出的空间问题给出雅正建议。",
                    "场景摘要：" + analysis.sceneSummary() + "\n问题列表：" + analysis.defects() + "\n古籍引文：" + citations
            );
            if (cloudText != null) {
                commentary = cloudText;
                providerMode = "CLOUD_LLM";
            }
        }

        return new MentorInspectResponse(
                analysis.score(),
                providerMode,
                analysis.sceneSummary(),
                commentary,
                analysis.defects(),
                citations,
                kg,
                analysis.patches()
        );
    }

    public MentorAskResponse askQuestion(String question, IslandSceneJson optionalScene) {
        String q = (question == null || question.isBlank()) ? "请讲解夹头榫与《长物志》书斋陈设之道" : question.trim();
        double[] qVec = spatialAnalyzer.encodeQuestionVector(q);
        Set<String> seeds = spatialAnalyzer.extractQuestionEntities(q);
        List<CitationDto> citations = retrieveCitations(q, qVec, 3);
        KgSubgraphDto kg = expandTwoHopGraph(seeds);

        String providerMode = "LOCAL_HYBRID_RAG";
        String answer;
        if (llmApiKey != null && !llmApiKey.isBlank()) {
            String cloud = tryCallCloudLlm(
                    "你是《栖居华章》随行营造先生，熟读《长物志》《园冶》《营造法式》。请依据提供的古籍检索证据准确回答用户问题，兼顾古典规制与现代家居应用（180字以内）。",
                    "用户提问：" + q + "\n古籍检索证据：" + citations
            );
            if (cloud != null) {
                answer = cloud;
                providerMode = "CLOUD_LLM";
            } else {
                answer = synthesizeGroundedAnswer(q, citations, kg);
            }
        } else {
            answer = synthesizeGroundedAnswer(q, citations, kg);
        }

        return new MentorAskResponse(answer, providerMode, citations, kg);
    }

    private String buildDeterministicInspectionCommentary(
            SpatialRuleAnalyzer.SpatialAnalysisResult analysis,
            List<CitationDto> citations) {
        StringBuilder sb = new StringBuilder();
        sb.append("先生雅鉴：此室空间规整（").append(analysis.sceneSummary()).append("），空间综合雅度评定 ")
          .append(analysis.score()).append(" 分。");
        if (!citations.isEmpty()) {
            CitationDto top = citations.get(0);
            sb.append("依").append(top.bookTitle()).append("所载：").append(top.vernacularNote());
        }
        if (analysis.defects().isEmpty()) {
            sb.append(" 当前案几受光端正、屏风障景合宜、过道疏朗留白，深得“古器今居”清雅之妙！");
        } else {
            sb.append(" 惟见 ").append(analysis.defects().size()).append(" 处可臻完善之处（如【")
              .append(analysis.defects().get(0).title()).append("】），已在下方为您拟定一键调改方案，点击即可预览移位效果。");
        }
        return sb.toString();
    }

    private String synthesizeGroundedAnswer(String q, List<CitationDto> citations, KgSubgraphDto kg) {
        if (citations.isEmpty()) {
            return "依传统营造之法，器物陈设贵疏不贵密，讲究借四时天光竹影入室，实现古器与现代起居的和谐共生。";
        }
        CitationDto c1 = citations.get(0);
        StringBuilder sb = new StringBuilder();
        sb.append("据 ").append(c1.authorDynasty()).append(" ").append(c1.sectionTitle()).append(" 记载：「")
          .append(c1.classicalText()).append("」\n\n");
        sb.append("【营造释义与今居应用】：").append(c1.vernacularNote());
        if (citations.size() > 1) {
            CitationDto c2 = citations.get(1);
            sb.append(" 此外，参照 ").append(c2.bookTitle()).append(" 相关规制，").append(c2.vernacularNote());
        }
        if (!kg.edges().isEmpty()) {
            KgEdgeDto e = kg.edges().get(0);
            sb.append("（图谱关联脉络：").append(kg.edges().size()).append(" 条古籍营造知识边已同步展开）。");
        }
        return sb.toString();
    }

    private String tryCallCloudLlm(String systemPrompt, String userContent) {
        try {
            RestClient client = RestClient.builder().baseUrl(llmBaseUrl).build();
            Map<String, Object> body = Map.of(
                    "model", llmModel,
                    "messages", List.of(
                            Map.of("role", "system", "content", systemPrompt),
                            Map.of("role", "user", "content", userContent)
                    ),
                    "temperature", 0.4
            );
            String raw = client.post()
                    .uri("/chat/completions")
                    .header("Authorization", "Bearer " + llmApiKey)
                    .header("Content-Type", "application/json")
                    .body(body)
                    .retrieve()
                    .body(String.class);
            JsonNode root = mapper.readTree(raw);
            return root.path("choices").path(0).path("message").path("content").asText(null);
        } catch (Exception ex) {
            log.warn("Cloud LLM call skipped/fallback to deterministic Hybrid RAG: {}", ex.getMessage());
            return null;
        }
    }
}
