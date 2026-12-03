package com.qiju;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.qiju.common.UserSession;
import com.qiju.model.QijuModels.*;
import com.qiju.service.ClassicalHybridRetriever;
import com.qiju.service.CulturalPlatformService;
import com.qiju.service.SpatialRuleAnalyzer;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.transaction.annotation.Transactional;

import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

import static org.hamcrest.Matchers.contains;
import static org.hamcrest.Matchers.containsString;
import static org.hamcrest.Matchers.hasItem;
import static org.hamcrest.Matchers.hasSize;
import static org.hamcrest.Matchers.not;
import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest(properties = "qiju.ai.llm-api-key=")
@AutoConfigureMockMvc
class QijuBackendTests {

    @Autowired
    private SpatialRuleAnalyzer spatialAnalyzer;

    @Autowired
    private ClassicalHybridRetriever hybridRetriever;

    @Autowired
    private CulturalPlatformService platformService;

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private ObjectMapper objectMapper;

    @Test
    void testSpatialAnalyzerDetectsDoorClashAndNarrowWalkway() {
        IslandSceneJson defectiveScene = new IslandSceneJson(
                List.of(List.of(-2.2, -2.0), List.of(-2.2, 2.0), List.of(2.2, 2.0), List.of(2.2, -2.0)),
                List.of(
                        new OpeningSpec(0, 0.5, 1.9, "win_icecrack"),
                        new OpeningSpec(2, 0.5, 0.95, "door_open")
                ),
                "tianqing",
                "冬至",
                20.5,
                List.of(
                        new PlacedItem("u_desk", "song_pingtouan", 0.5, 0.0, 0.0),
                        new PlacedItem("u_chair", "ming_quanyi", 0.5, -0.82, 32.0),
                        new PlacedItem("u_shelf", "duobaoge_shelf", 0.55, 0.25, 0.0)
                )
        );

        SpatialRuleAnalyzer.SpatialAnalysisResult res = spatialAnalyzer.analyze(defectiveScene, null);
        assertEquals(17.6, res.areaSqm(), 0.2);
        assertTrue(res.defects().stream().anyMatch(d -> "DOOR_CLASH_DESK".equals(d.code())));
        assertTrue(res.defects().stream().anyMatch(d -> "NARROW_WALKWAY".equals(d.code())));
        assertTrue(res.defects().stream().anyMatch(d -> "NIGHT_LANTERN_NEEDED".equals(d.code())));
        assertFalse(res.patches().isEmpty());
    }

    @Test
    void testHybridRagAndExpandedTwoHopKnowledgeGraph() {
        MentorAskResponse askRes = hybridRetriever.askQuestion("什么是夹头榫与步步高赶枨？出自哪部古籍？", null);
        assertNotNull(askRes.answer());
        assertFalse(askRes.citations().isEmpty());
        assertTrue(askRes.citations().stream().anyMatch(c -> c.bookTitle().contains("营造法式")));
        assertTrue(askRes.kgGraph().nodes().size() >= 4);
        assertFalse(askRes.kgGraph().edges().isEmpty());

        MentorAskResponse tea = hybridRetriever.askQuestion("宋代点茶、建盏和《大观茶论》有什么关系？", null);
        assertTrue(tea.kgGraph().nodes().stream().anyMatch(node -> "prin_song_diancha".equals(node.id())));
        assertTrue(tea.kgGraph().edges().stream().anyMatch(edge -> "book_daguan_tea".equals(edge.target())));
    }

    @Test
    void testExpandedAssetsInSpatialRules() {
        List<List<Double>> walls = List.of(
                List.of(-3.0, -2.4), List.of(-3.0, 2.4), List.of(3.0, 2.4), List.of(3.0, -2.4));
        List<OpeningSpec> openings = List.of(
                new OpeningSpec(3, 0.5, 1.92, "win_guang_manzhou"),
                new OpeningSpec(2, 0.5, 0.95, "door_open"));
        PlacedItem table = new PlacedItem("guqin", "song_guqin_table", 0, 0, 0);
        PlacedItem chair = new PlacedItem("rose", "song_rose_chair", 0, -0.85, 0);
        IslandSceneJson scene = new IslandSceneJson(walls, openings, "tianqing", "冬至", 20.0, List.of(
                table, chair,
                new PlacedItem("rug", "modern_floor_rug_ink", 0, 0, 0),
                new PlacedItem("scroll", "wall_landscape_scroll", 0, 0, 0),
                new PlacedItem("plaque", "wall_calligraphy_plaque", 0, 0, 0),
                new PlacedItem("tea", "song_tea_whisk_set", 0, 0, 0),
                new PlacedItem("silk_lamp", "lamp_suzhou_silk", 0, 0, 0)));
        SpatialRuleAnalyzer.SpatialAnalysisResult result = spatialAnalyzer.analyze(scene, null);
        assertTrue(result.sceneSummary().contains("满洲窗"));
        assertTrue(result.defects().stream().anyMatch(d -> "BACKLIGHT_DESK".equals(d.code())));
        assertTrue(result.defects().stream().anyMatch(d -> "DOOR_CLASH_DESK".equals(d.code())));
        assertFalse(result.defects().stream().anyMatch(d -> List.of(
                "NARROW_WALKWAY", "PLAIN_WINDOW", "NIGHT_LANTERN_NEEDED").contains(d.code())));

        IslandSceneJson screenedScene = new IslandSceneJson(walls, openings, "tianqing", "冬至", 20.0, List.of(
                table, chair, new PlacedItem("screen", "qing_zitan_throne_screen", 1.45, 0, 90),
                new PlacedItem("cabinet", "ming_painting_cabinet", 1.45, 0, 0),
                new PlacedItem("tree_lamp", "ai_sanxingdui_lamp", -2.2, 1.4, 0)));
        SpatialRuleAnalyzer.SpatialAnalysisResult screened = spatialAnalyzer.analyze(screenedScene, null);
        assertFalse(screened.defects().stream().anyMatch(d -> List.of(
                "DOOR_CLASH_DESK", "NIGHT_LANTERN_NEEDED").contains(d.code())));
        assertTrue(screened.defects().stream().anyMatch(d -> "NARROW_WALKWAY".equals(d.code())));
    }

    @ParameterizedTest
    @CsvSource({
            "arch_ganpai_skywell, 1.43",
            "arch_hakka_weiwu, 1.55"
    })
    void testJiangxiArchitectureBlocksDoorSightlinesWithinItsFootprint(String code, double halfDepth) {
        List<List<Double>> walls = List.of(
                List.of(-3.0, -3.5), List.of(-3.0, 3.5), List.of(3.0, 3.5), List.of(3.0, -3.5));
        List<OpeningSpec> openings = List.of(new OpeningSpec(2, 0.5, 0.95, "door_open"));
        PlacedItem desk = new PlacedItem("desk", "song_pingtouan", 0, 0, 0);

        IslandSceneJson screened = new IslandSceneJson(walls, openings, "tianqing", "春分", 12.0,
                List.of(desk, new PlacedItem("building", code, 1.5, halfDepth - 0.01, 0)));
        IslandSceneJson exposed = new IslandSceneJson(walls, openings, "tianqing", "春分", 12.0,
                List.of(desk, new PlacedItem("building", code, 1.5, halfDepth + 0.01, 0)));

        assertFalse(spatialAnalyzer.analyze(screened, null).defects().stream()
                .anyMatch(d -> "DOOR_CLASH_DESK".equals(d.code())));
        assertTrue(spatialAnalyzer.analyze(exposed, null).defects().stream()
                .anyMatch(d -> "DOOR_CLASH_DESK".equals(d.code())));
    }

    @Test
    @Transactional
    void testPlatformServicesForkAndGen3d() {
        List<EraChronicleDto> eras = platformService.listChronicleEras();
        assertEquals(5, eras.size());

        List<List<Double>> customL = List.of(
                List.of(-3.0, -2.5), List.of(-3.0, 2.5), List.of(1.0, 2.5),
                List.of(1.0, 0.0), List.of(3.0, 0.0), List.of(3.0, -2.5)
        );
        ForkIslandResponse forkRes = platformService.forkIslandIntoFloorplan(
                1L, new ForkIslandRequest(customL, null));
        assertNotNull(forkRes.forkedScene());
        assertEquals(6, forkRes.forkedScene().walls().size());
        assertFalse(forkRes.forkedScene().items().isEmpty());

        Gen3dResponse craft = platformService.generate3dCraft(
                new Gen3dRequest("帮我生成一盏敦煌藻井纹样的新中式落地灯", "宋明新中式"),
                UserSession.defaultScholar());
        assertEquals("SUCCEEDED", craft.status());
        assertEquals("ai_dunhuang_lamp", craft.artifact().code());
    }

    @Test
    @Transactional
    void testCraftRoutingChoosesSpecificAssetsBeforeGenericWords() {
        Map<String, String> routes = Map.of(
                "三星堆青铜神树台灯", "ai_sanxingdui_lamp",
                "青花瓷音响", "ai_bluewhite_speaker",
                "宠物用鲁班斗拱架", "ai_mortise_cat_tree",
                "敦煌藻井台灯", "ai_dunhuang_lamp",
                "青铜回纹沙发边几", "ai_bronze_table",
                "苏绣团扇台灯", "lamp_suzhou_silk",
                "六角流苏羊角灯", "lamp_palace_hex",
                "仲尼古琴桌", "song_guqin_table",
                "建盏与点茶桌配套", "song_tea_whisk_set",
                "错金青铜博山炉", "han_boshan_censer");
        routes.forEach((prompt, code) -> {
            Gen3dResponse craft = platformService.generate3dCraft(new Gen3dRequest(prompt, null), UserSession.defaultScholar());
            assertEquals("SUCCEEDED", craft.status(), prompt);
            assertEquals(code, craft.artifact().code(), prompt);
        });
    }

    @Test
    void testChronicleTectonicsAndVernacularRegions() throws Exception {
        byte[] tectonicsResponse = mockMvc.perform(get("/api/chronicle/tectonics"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.code").value(200))
                .andExpect(jsonPath("$.data[*].eraCode", contains("qinhan", "tang", "song", "mingqing", "modern")))
                .andExpect(jsonPath("$.data[*].sortOrder", contains(1, 2, 3, 4, 5)))
                .andExpect(jsonPath("$.data[1].dougongHeightRatio").value(0.5))
                .andExpect(jsonPath("$.data[1].roofCurveWeights", contains(0.0, 0.19, 0.42, 0.69, 1.0)))
                .andReturn().getResponse().getContentAsByteArray();

        byte[] regionsResponse = mockMvc.perform(get("/api/chronicle/vernacular-regions"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.code").value(200))
                .andExpect(jsonPath("$.data[*].sortOrder", contains(1, 2, 3, 4, 5, 6, 7, 8, 9)))
                .andExpect(jsonPath("$.data[0].regionCode").value("gan_central"))
                .andExpect(jsonPath("$.data[0].linkedArtifactCode").value("arch_ganpai_skywell"))
                .andExpect(jsonPath("$.data[0].isJiangxiFeatured").value(true))
                .andExpect(jsonPath("$.data[1].regionCode").value("gan_hakka"))
                .andExpect(jsonPath("$.data[1].linkedArtifactCode").value("arch_hakka_weiwu"))
                .andExpect(jsonPath("$.data[1].isJiangxiFeatured").value(true))
                .andExpect(jsonPath("$.data[?(@.regionCode == 'lingnan_alley')].latitude", contains(23.13)))
                .andExpect(jsonPath("$.data[?(@.regionCode == 'lingnan_alley')].winterNoonSolarDeg", contains(43.43)))
                .andExpect(jsonPath("$.data[?(@.regionCode == 'lingnan_alley')].summerNoonSolarDeg", contains(89.69)))
                .andReturn().getResponse().getContentAsByteArray();

        JsonNode regions = objectMapper.readTree(regionsResponse).get("data");
        for (int i = 0; i < regions.size(); i++) {
            JsonNode region = regions.get(i);
            String code = region.get("regionCode").asText();
            double winter = region.get("winterNoonSolarDeg").doubleValue();
            double summer = region.get("summerNoonSolarDeg").doubleValue();
            assertTrue(0.0 < winter && winter < summer && summer <= 90.0, code);
            assertEquals(i < 2, region.get("isJiangxiFeatured").booleanValue(), code);
        }

        byte[] dashboardResponse = mockMvc.perform(get("/api/insights/dashboard"))
                .andExpect(status().isOk())
                .andReturn().getResponse().getContentAsByteArray();
        JsonNode dashboard = objectMapper.readTree(dashboardResponse).get("data");
        assertEquals(objectMapper.readTree(tectonicsResponse).get("data"), dashboard.get("eraTectonics"));
        assertEquals(regions, dashboard.get("vernacularRegions"));
    }

    @Test
    void testChronicleMonuments() throws Exception {
        byte[] response = mockMvc.perform(get("/api/chronicle/monuments"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.code").value(200))
                .andExpect(jsonPath("$.data.length()").value(15))
                .andExpect(jsonPath("$.data[*].eraCode", contains(
                        "qinhan", "qinhan", "qinhan", "tang", "tang", "tang", "song", "song", "song",
                        "mingqing", "mingqing", "mingqing", "modern", "modern", "modern")))
                .andExpect(jsonPath("$.data[*].sortOrder", contains(1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 5)))
                .andExpect(jsonPath("$.data[*].subOrder", contains(1, 2, 3, 1, 2, 3, 1, 2, 3, 1, 2, 3, 1, 2, 3)))
                .andExpect(jsonPath("$.data[0].bbox", contains(5.6, 2.77, 5.2)))
                .andExpect(jsonPath("$.data[0].hotspots[0].id").value("han_roof"))
                .andReturn().getResponse().getContentAsByteArray();

        JsonNode expected = objectMapper.readTree(response);
        for (JsonNode monument : expected.get("data")) {
            String code = monument.path("monumentCode").asText("");
            assertFalse(code.isBlank(), monument.path("eraCode").asText());
            assertFalse(monument.path("buildingType").asText("").isBlank(), code);
            assertTrue(monument.path("glbUrl").asText().startsWith("/models/monument_"), code);
            JsonNode hotspots = monument.path("hotspots");
            assertTrue(hotspots.isArray(), code);
            assertEquals(4, hotspots.size(), code);
        }

        for (String era : List.of("ALL", " aLl ", " ")) {
            byte[] allErasResponse = mockMvc.perform(get("/api/chronicle/monuments").param("era", era))
                    .andExpect(status().isOk())
                    .andReturn().getResponse().getContentAsByteArray();
            assertEquals(expected, objectMapper.readTree(allErasResponse), "era=[" + era + "]");
        }
    }

    @Test
    void testChronicleMonumentsFilteredByEra() throws Exception {
        for (String era : List.of("song", " SoNg ")) {
            mockMvc.perform(get("/api/chronicle/monuments").param("era", era))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.code").value(200))
                    .andExpect(jsonPath("$.data.length()").value(3))
                    .andExpect(jsonPath("$.data[*].eraCode", contains("song", "song", "song")))
                    .andExpect(jsonPath("$.data[*].monumentCode",
                            contains("song_tengwang", "song_yingxian_pagoda", "song_jinci_hall")))
                    .andExpect(jsonPath("$.data[*].subOrder", contains(1, 2, 3)));
        }
    }

    @Test
    void testChinaAtlasLandmarks() throws Exception {
        for (String scope : List.of("CHINA", " cHiNa ")) {
            byte[] response = mockMvc.perform(get("/api/atlas/landmarks").param("scope", scope))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.code").value(200))
                    .andExpect(jsonPath("$.data.length()").value(15))
                    .andExpect(jsonPath("$.data[*].sortOrder", contains(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15)))
                    .andExpect(jsonPath("$.data[0].landmarkCode").value("cn_gan_central"))
                    .andExpect(jsonPath("$.data[0].isJiangxi").value(true))
                    .andExpect(jsonPath("$.data[1].landmarkCode").value("cn_gan_hakka"))
                    .andExpect(jsonPath("$.data[1].isJiangxi").value(true))
                    .andExpect(jsonPath("$.data[?(@.landmarkCode == 'cn_jingdezhen_kiln')].isJiangxi", contains(true)))
                    .andExpect(jsonPath("$.data[?(@.landmarkCode == 'cn_lingnan_wokhouse')].winterNoonSolarDeg", contains(43.43)))
                    .andExpect(jsonPath("$.data[?(@.landmarkCode == 'cn_lingnan_wokhouse')].summerNoonSolarDeg", contains(89.69)))
                    .andReturn().getResponse().getContentAsByteArray();

            Set<String> provinces = new HashSet<>();
            for (JsonNode landmark : objectMapper.readTree(response).get("data")) {
                assertEquals("CHINA", landmark.path("scope").asText());
                String province = landmark.path("provinceOrCity").asText("");
                assertFalse(province.isBlank(), landmark.path("landmarkCode").asText());
                provinces.add(province);
            }
            assertEquals(12, provinces.size());
        }
    }

    @Test
    void testJiangxiAtlasLandmarks() throws Exception {
        byte[] response = mockMvc.perform(get("/api/atlas/landmarks").param("scope", "JIANGXI"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.code").value(200))
                .andExpect(jsonPath("$.data.length()").value(12))
                .andExpect(jsonPath("$.data[0].keyMetrics[0].label").isNotEmpty())
                .andExpect(jsonPath("$.data[0].keyMetrics[0].value").isNotEmpty())
                .andReturn().getResponse().getContentAsByteArray();

        Set<String> cities = new HashSet<>();
        for (JsonNode landmark : objectMapper.readTree(response).get("data")) {
            String code = landmark.get("landmarkCode").asText();
            assertEquals("JIANGXI", landmark.path("scope").asText(), code);
            assertTrue(landmark.path("isJiangxi").asBoolean(), code);
            cities.add(landmark.path("provinceOrCity").asText());
            JsonNode metrics = landmark.path("keyMetrics");
            assertTrue(metrics.isArray() && !metrics.isEmpty(), code);
            double winter = landmark.path("winterNoonSolarDeg").asDouble();
            double summer = landmark.path("summerNoonSolarDeg").asDouble();
            assertTrue(0.0 < winter && winter < summer && summer <= 90.0, code);
        }
        assertEquals(Set.of("南昌市", "九江市", "景德镇市", "上饶市", "抚州市", "吉安市",
                "赣州市", "宜春市", "鹰潭市", "萍乡市", "新余市"), cities);
    }

    @Test
    void testAllAtlasLandmarks() throws Exception {
        byte[] defaultResponse = mockMvc.perform(get("/api/atlas/landmarks"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.code").value(200))
                .andExpect(jsonPath("$.data.length()").value(27))
                .andExpect(jsonPath("$.data[?(@.scope == 'CHINA')]", hasSize(15)))
                .andExpect(jsonPath("$.data[?(@.scope == 'JIANGXI')]", hasSize(12)))
                .andExpect(jsonPath("$.data[14].scope").value("CHINA"))
                .andExpect(jsonPath("$.data[15].scope").value("JIANGXI"))
                .andReturn().getResponse().getContentAsByteArray();

        JsonNode expected = objectMapper.readTree(defaultResponse);
        for (String scope : List.of("ALL", " aLl ", " ")) {
            byte[] response = mockMvc.perform(get("/api/atlas/landmarks").param("scope", scope))
                    .andExpect(status().isOk())
                    .andReturn().getResponse().getContentAsByteArray();
            assertEquals(expected, objectMapper.readTree(response), "scope=[" + scope + "]");
        }
    }

    @Test
    void testAtlasRejectsUnsupportedScope() throws Exception {
        mockMvc.perform(get("/api/atlas/landmarks").param("scope", "MARS"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.code").value(400))
                .andExpect(jsonPath("$.message").value("不支持的舆图层级 scope：MARS（可选 CHINA / JIANGXI / ALL）"));
    }

    @ParameterizedTest
    @CsvSource({
            "样式雷的烫样怎么做？, 样式雷图档, 立体烫样层叠剖解制, book_yangshilei_archive",
            "赣派望火墙与冬瓜梁见于什么古籍？, 流坑董氏族谱, 丹霞红石、冬瓜梁与望火天井, join_donggualiang",
            "九井十八厅如何通风？, 虔南厅志, 三合土炮楼与九井十八厅微气候, arch_hakka_weiwu"
    })
    void testJiangxiMentorAskRetrievesRelevantCitation(String question, String book, String section,
                                                       String graphNode) throws Exception {
        mockMvc.perform(post("/api/mentor/ask")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsBytes(new AskRequest(question, null))))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.citations[*].bookTitle", hasItem(containsString(book))))
                .andExpect(jsonPath("$.data.citations[*].sectionTitle", hasItem(containsString(section))))
                .andExpect(jsonPath("$.data.kgGraph.nodes[*].id", hasItem(graphNode)));
    }

    @Test
    void testUnrelatedTeaQuestionDoesNotRecallJiangxiTopics() throws Exception {
        mockMvc.perform(post("/api/mentor/ask")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsBytes(new AskRequest("宋代点茶", null))))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.citations").isNotEmpty())
                .andExpect(jsonPath("$.data.kgGraph.nodes[*].id", hasItem("book_daguan_tea")))
                .andExpect(jsonPath("$.data.citations[*].bookTitle", not(hasItem(containsString("样式雷图档")))))
                .andExpect(jsonPath("$.data.citations[*].bookTitle", not(hasItem(containsString("流坑董氏族谱")))))
                .andExpect(jsonPath("$.data.citations[*].bookTitle", not(hasItem(containsString("虔南厅志")))))
                .andExpect(jsonPath("$.data.kgGraph.nodes[*].id", not(hasItem("school_jiangyou"))))
                .andExpect(jsonPath("$.data.kgGraph.nodes[*].id", not(hasItem("heritage_yangshilei"))))
                .andExpect(jsonPath("$.data.kgGraph.nodes[*].id", not(hasItem("arch_hakka_weiwu"))));
    }

    @Test
    void testAllRestApiEndpointsEndToEnd() throws Exception {
        mockMvc.perform(get("/api/health"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.code").value(200));

        mockMvc.perform(get("/api/chronicle/eras"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.length()").value(5));

        mockMvc.perform(get("/api/artifacts"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.length()").value(66));

        List<ArtifactDto> artifacts = platformService.listArtifacts(null, null, null, 2L);
        assertEquals(14L, artifacts.stream().filter(a -> !a.mortiseParts().isEmpty()).count());
        assertEquals(70L, artifacts.stream().mapToLong(a -> a.mortiseParts().size()).sum());
        assertEquals(5L, artifacts.stream().filter(ArtifactDto::puzzleLocked).count());
        assertEquals(11L, artifacts.stream().filter(ArtifactDto::mountableWall).count());
        for (long id = 5; id <= 8; id++) {
            int items = platformService.getIsland(id).scene().items().size();
            assertTrue(items >= 7 && items <= 10, "Sample island " + id);
        }

        mockMvc.perform(get("/api/insights/dashboard"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.totals.artifacts").value(66))
                .andExpect(jsonPath("$.data.totals.islands").value(16))
                .andExpect(jsonPath("$.data.totals.ragChunks").value(86))
                .andExpect(jsonPath("$.data.totals.kgEdges").value(115))
                .andExpect(jsonPath("$.data.regionalSchools.length()").value(10))
                .andExpect(jsonPath("$.data.paletteRanks").isNotEmpty())
                .andExpect(jsonPath("$.data.topArtifacts").isNotEmpty())
                .andExpect(jsonPath("$.data.kgOverview.nodes.length()").value(86));

        String inspectPayload = """
                {
                  "scene": {
                    "walls": [[-2.2, -2.0], [-2.2, 2.0], [2.1, 2.0], [2.1, -2.0]],
                    "openings": [
                      {"wallIndex": 0, "offset": 0.5, "width": 1.9, "type": "win_icecrack"},
                      {"wallIndex": 2, "offset": 0.5, "width": 0.95, "type": "door_open"}
                    ],
                    "palette": "tianqing",
                    "solarTerm": "春分",
                    "solarHour": 15.5,
                    "items": [
                      {"uid": "it_1", "code": "song_pingtouan", "x": 0.4, "z": 0.0, "rotY": 0}
                    ]
                  }
                }
                """;
        mockMvc.perform(post("/api/mentor/inspect")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(inspectPayload))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.citations").isNotEmpty())
                .andExpect(jsonPath("$.data.patches").isNotEmpty());
    }

    @Test
    void testMalformedSceneAndHttpMethodGuards() throws Exception {
        // F2 regression: wrong HTTP method -> 405, unknown endpoint -> 404
        mockMvc.perform(post("/api/chronicle/tectonics"))
                .andExpect(status().isMethodNotAllowed())
                .andExpect(jsonPath("$.code").value(405));

        mockMvc.perform(get("/api/nonexistent_endpoint"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.code").value(404));

        // F3 regression: malformed walls containing null/1-element vertices & null items must degrade gracefully (200 OK)
        String malformedInspect = """
                {
                  "scene": {
                    "walls": [null, [1.0], [-2.0, -2.0], [2.0, -2.0]],
                    "openings": [null],
                    "items": [null, {"uid": "x1", "code": null, "x": 0, "z": 0, "rotY": 0}]
                  }
                }
                """;
        mockMvc.perform(post("/api/mentor/inspect")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(malformedInspect))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.code").value(200))
                .andExpect(jsonPath("$.data.score").isNumber());
    }
}
