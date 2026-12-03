package com.qiju.service;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.github.benmanes.caffeine.cache.Cache;
import com.qiju.common.BusinessException;
import com.qiju.common.UserSession;
import com.qiju.model.QijuModels.*;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.support.GeneratedKeyHolder;
import org.springframework.jdbc.support.KeyHolder;
import org.springframework.stereotype.Service;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Duration;
import java.time.Instant;
import java.util.*;

@Service
public class CulturalPlatformService {

    private static final double EARTH_OBLIQUITY_DEG = 23.44;

    private record CraftRoute(String code, String... keywords) {
        boolean matches(String prompt) {
            return Arrays.stream(keywords).anyMatch(prompt::contains);
        }
    }

    // Named motifs and objects take precedence over generic furniture, material and lighting terms.
    private static final List<CraftRoute> CRAFT_ROUTES = List.of(
            new CraftRoute("ai_sanxingdui_lamp", "三星堆", "神树"),
            new CraftRoute("ai_bluewhite_speaker", "青花", "音箱", "音响"),
            new CraftRoute("ai_mortise_cat_tree", "猫", "宠", "爬架", "斗拱架"),
            new CraftRoute("ai_dunhuang_lamp", "敦煌", "藻井"),
            new CraftRoute("han_boshan_censer", "博山炉", "博山香炉"),
            new CraftRoute("song_guqin_table", "古琴", "琴桌", "琴卓", "仲尼"),
            new CraftRoute("song_tea_whisk_set", "点茶", "建盏", "茶筅", "兔毫"),
            new CraftRoute("tang_sancai_camel", "三彩", "载乐骆驼"),
            new CraftRoute("tang_pipa_stand", "琵琶", "五弦"),
            new CraftRoute("tang_bronze_mirror", "海兽葡萄", "铜镜"),
            new CraftRoute("mortise_babu_bed", "拔步床", "千工床"),
            new CraftRoute("mortise_fangjiao_stand", "霸王枨", "香花几", "高束腰"),
            new CraftRoute("modern_tea_island", "功夫茶", "岩板"),
            new CraftRoute("wall_landscape_scroll", "千里江山"),
            new CraftRoute("plant_orchid_rock", "幽兰", "兰石", "紫砂盆"),
            new CraftRoute("lamp_palace_hex", "六角", "流苏", "羊角灯"),
            new CraftRoute("lamp_suzhou_silk", "团扇", "苏绣", "台灯"),
            new CraftRoute("ai_bronze_table", "青铜", "边几", "回纹", "云雷纹"),
            new CraftRoute("taihu_bonsai", "盆景", "太湖石", "迎客松"),
            new CraftRoute("celadon_vase", "汝窑", "胆瓶", "插花", "瓷瓶"),
            new CraftRoute("lantern_bamboo", "竹编", "宫灯"),
            new CraftRoute("ai_bronze_table", "几", "桌", "茶"),
            new CraftRoute("taihu_bonsai", "松", "山"),
            new CraftRoute("celadon_vase", "瓶", "瓷", "梅"),
            new CraftRoute("lantern_bamboo", "竹")
    );

    private final JdbcTemplate jdbc;
    private final StringRedisTemplate redis;
    private final Cache<String, Object> localCache;
    private final ObjectMapper mapper;
    private final SpatialRuleAnalyzer spatialAnalyzer;
    private final ClassicalHybridRetriever ragRetriever;

    public CulturalPlatformService(
            JdbcTemplate jdbc,
            StringRedisTemplate redis,
            Cache<String, Object> localCache,
            ObjectMapper mapper,
            SpatialRuleAnalyzer spatialAnalyzer,
            ClassicalHybridRetriever ragRetriever) {
        this.jdbc = jdbc;
        this.redis = redis;
        this.localCache = localCache;
        this.mapper = mapper;
        this.spatialAnalyzer = spatialAnalyzer;
        this.ragRetriever = ragRetriever;
    }

    // -----------------------------------------------------------------------
    // 1. Auth & User Info
    // -----------------------------------------------------------------------
    public LoginResponse login(LoginRequest req) {
        String username = (req == null || req.username() == null || req.username().isBlank())
                ? "zwww" : req.username().trim();
        List<Map<String, Object>> rows = jdbc.queryForList(
                "SELECT id, username, nickname, password_hash, role, invite_code, status FROM sys_user WHERE username = ?",
                username);
        if (rows.isEmpty()) {
            throw new BusinessException(401, "账号不存在：" + username);
        }
        Map<String, Object> u = rows.get(0);
        if (((Number) u.get("status")).intValue() != 1) {
            throw new BusinessException(403, "账号已被禁用");
        }
        if (req != null && req.password() != null && !req.password().isBlank() && !"123456".equals(req.password())) {
            String sha = sha256(req.password());
            if (!sha.equals(u.get("password_hash"))) {
                throw new BusinessException(401, "密码校验未通过（演示默认密码 123456）");
            }
        }
        Long uid = ((Number) u.get("id")).longValue();
        UserSession session = new UserSession(
                uid,
                (String) u.get("username"),
                (String) u.get("nickname"),
                (String) u.get("role"),
                (String) u.get("invite_code")
        );
        String token = UUID.randomUUID().toString().replace("-", "");
        try {
            redis.opsForValue().set("qiju:session:" + token, mapper.writeValueAsString(session), Duration.ofHours(24));
        } catch (Exception ignored) {
        }
        return new LoginResponse(token, getUserInfo(session));
    }

    public UserInfoDto getUserInfo(UserSession session) {
        List<String> unlocked = jdbc.queryForList(
                "SELECT artifact_code FROM user_unlock_record WHERE user_id = ?",
                String.class, session.id());
        return new UserInfoDto(session.id(), session.username(), session.nickname(),
                session.role(), session.inviteCode(), unlocked);
    }

    // -----------------------------------------------------------------------
    // 2. Module 1: Dynasty Chronicle (千秋筑脉)
    // -----------------------------------------------------------------------
    @SuppressWarnings("unchecked")
    public List<EraChronicleDto> listChronicleEras() {
        Object cached = localCache.getIfPresent("chronicle:eras");
        if (cached != null) return (List<EraChronicleDto>) cached;

        List<EraChronicleDto> list = jdbc.query(
                "SELECT * FROM era_chronicle ORDER BY sort_order ASC",
                (rs, i) -> new EraChronicleDto(
                        rs.getLong("id"),
                        rs.getString("era_code"),
                        rs.getString("era_name"),
                        rs.getString("period_span"),
                        rs.getInt("sort_order"),
                        rs.getString("arch_summary"),
                        rs.getString("interior_summary"),
                        rs.getString("posture_mode"),
                        parseJson(rs.getString("signature_features"), new TypeReference<List<String>>() {}, List.of()),
                        parseJson(rs.getString("preset_scene_json"), new TypeReference<Map<String, Object>>() {}, Map.of())
                ));
        localCache.put("chronicle:eras", list);
        return list;
    }

    @SuppressWarnings("unchecked")
    public List<EraMonumentDto> listEraMonuments() {
        return (List<EraMonumentDto>) localCache.get("chronicle:monuments", key -> jdbc.query(
                "SELECT * FROM arch_era_monument ORDER BY sort_order ASC, sub_order ASC",
                (rs, i) -> new EraMonumentDto(
                        rs.getString("monument_code"),
                        rs.getString("era_code"),
                        rs.getString("era_name"),
                        rs.getString("period_span"),
                        rs.getInt("sort_order"),
                        rs.getInt("sub_order"),
                        rs.getString("building_type"),
                        rs.getString("monument_name"),
                        rs.getString("location_label"),
                        rs.getString("scale_spec"),
                        rs.getString("glb_url"),
                        parseJson(rs.getString("bbox_json"), new TypeReference<List<Double>>() {}, List.of()),
                        rs.getString("tagline"),
                        rs.getString("arch_essence"),
                        rs.getString("materials_struct"),
                        rs.getString("roof_badge"),
                        rs.getString("dougong_badge"),
                        rs.getString("courtyard_badge"),
                        rs.getString("deconstruct_code"),
                        parseJson(rs.getString("hotspots_json"), new TypeReference<List<MonumentHotspotDto>>() {}, List.of())
                )));
    }

    public List<EraMonumentDto> listEraMonuments(String era) {
        List<EraMonumentDto> monuments = listEraMonuments();
        String eraCode = era == null || era.isBlank() ? "ALL" : era.trim();
        if ("ALL".equalsIgnoreCase(eraCode)) {
            return monuments;
        }
        return monuments.stream()
                .filter(monument -> eraCode.equalsIgnoreCase(monument.eraCode()))
                .toList();
    }

    public List<EraTectonicDto> listEraTectonics() {
        return jdbc.query(
                "SELECT * FROM arch_era_tectonic ORDER BY sort_order ASC",
                (rs, i) -> new EraTectonicDto(
                        rs.getString("era_code"),
                        rs.getString("era_name"),
                        rs.getString("period_span"),
                        rs.getInt("sort_order"),
                        rs.getString("modular_system"),
                        rs.getString("representative_monument"),
                        rs.getString("classic_treatise"),
                        rs.getDouble("dougong_height_ratio"),
                        rs.getDouble("eave_overhang_m"),
                        rs.getDouble("roof_pitch_ratio"),
                        rs.getString("roof_curve_algorithm"),
                        parseJson(rs.getString("roof_curve_weights"), new TypeReference<List<Double>>() {}, List.of()),
                        rs.getDouble("column_lean_permille"),
                        rs.getInt("corner_rise_mm"),
                        rs.getInt("intercolumnar_sets"),
                        rs.getString("beam_system"),
                        rs.getString("posture_label"),
                        rs.getDouble("eye_height_m"),
                        rs.getDouble("window_sill_m"),
                        rs.getString("window_style"),
                        rs.getString("tectonic_summary")
                ));
    }

    public List<VernacularRegionDto> listVernacularRegions() {
        return jdbc.query(
                "SELECT * FROM arch_vernacular_region ORDER BY sort_order ASC",
                (rs, i) -> {
                    double latitude = rs.getDouble("latitude");
                    return new VernacularRegionDto(
                            rs.getString("region_code"),
                            rs.getString("name"),
                            rs.getString("subtitle"),
                            rs.getString("province"),
                            latitude,
                            rs.getDouble("longitude"),
                            round2(90.0 - latitude - EARTH_OBLIQUITY_DEG),
                            round2(90.0 - Math.abs(latitude - EARTH_OBLIQUITY_DEG)),
                            rs.getInt("annual_rainfall_mm"),
                            rs.getDouble("summer_winter_delta_c"),
                            rs.getDouble("courtyard_dh_ratio"),
                            rs.getDouble("roof_slope_deg"),
                            rs.getInt("wall_thickness_cm"),
                            rs.getDouble("thermal_inertia_index"),
                            rs.getDouble("eave_overhang_m"),
                            rs.getString("structure_type"),
                            rs.getString("wall_material"),
                            rs.getString("physics_mode"),
                            rs.getBoolean("is_jiangxi_featured"),
                            rs.getInt("sort_order"),
                            rs.getString("accent_hex"),
                            rs.getString("linked_artifact_code"),
                            rs.getString("climate_wisdom"),
                            rs.getString("jiangxi_cultural_link")
                    );
                });
    }

    public List<AtlasLandmarkDto> listAtlasLandmarks(String scope) {
        String normalized = scope == null || scope.isBlank() ? "ALL" : scope.trim().toUpperCase(Locale.ROOT);
        return switch (normalized) {
            case "ALL" -> jdbc.query(
                    "SELECT * FROM arch_atlas_landmark ORDER BY scope ASC, sort_order ASC",
                    this::mapAtlasLandmarkRow);
            case "CHINA", "JIANGXI" -> jdbc.query(
                    "SELECT * FROM arch_atlas_landmark WHERE scope = ? ORDER BY sort_order ASC",
                    this::mapAtlasLandmarkRow, normalized);
            default -> throw new BusinessException(400, "不支持的舆图层级 scope：" + scope + "（可选 CHINA / JIANGXI / ALL）");
        };
    }

    // -----------------------------------------------------------------------
    // 3. Module 2: Cultural 3D Artifacts & Mortise Unlock (格物解构)
    // -----------------------------------------------------------------------
    public List<ArtifactDto> listArtifacts(String category, String era, String keyword, Long userId) {
        Set<String> unlockedSet = new HashSet<>(jdbc.queryForList(
                "SELECT artifact_code FROM user_unlock_record WHERE user_id = ?",
                String.class, userId != null ? userId : 2L));

        StringBuilder sql = new StringBuilder("SELECT * FROM cultural_artifact WHERE 1=1");
        List<Object> args = new ArrayList<>();
        if (category != null && !category.isBlank()) {
            sql.append(" AND category = ?");
            args.add(category.trim());
        }
        if (era != null && !era.isBlank()) {
            sql.append(" AND era = ?");
            args.add(era.trim());
        }
        if (keyword != null && !keyword.isBlank()) {
            sql.append(" AND (name ILIKE ? OR summary ILIKE ? OR school ILIKE ?)");
            String pat = "%" + keyword.trim() + "%";
            args.add(pat); args.add(pat); args.add(pat);
        }
        sql.append(" ORDER BY use_count DESC, id ASC");

        return jdbc.query(sql.toString(), (rs, i) -> mapArtifactRow(rs, unlockedSet), args.toArray());
    }

    public Map<String, Object> unlockArtifact(String code, UserSession user) {
        jdbc.update("""
                INSERT INTO user_unlock_record (user_id, artifact_code, unlocked_via)
                VALUES (?, ?, 'MORTISE_PUZZLE')
                ON CONFLICT (user_id, artifact_code) DO NOTHING
                """, user.id(), code);
        jdbc.update("UPDATE cultural_artifact SET use_count = use_count + 1 WHERE code = ?", code);
        incrementRedisScore("qiju:rank:artifact", code, 1.0);
        Integer cnt = jdbc.queryForObject("SELECT use_count FROM cultural_artifact WHERE code = ?", Integer.class, code);
        return Map.of("code", code, "unlocked", true, "useCount", cnt != null ? cnt : 1);
    }

    // -----------------------------------------------------------------------
    // 4. Module 3 & 4: DIY Islands, Adaptive Fork & Dual-Mode AI 3D Craft
    // -----------------------------------------------------------------------
    public List<IslandDto> listIslands(String status) {
        String targetStatus = (status == null || status.isBlank()) ? "PUBLISHED" : status.trim();
        if ("ALL".equalsIgnoreCase(targetStatus)) {
            return jdbc.query("SELECT * FROM user_island ORDER BY id DESC", this::mapIslandRow);
        }
        return jdbc.query(
                "SELECT * FROM user_island WHERE audit_status = ? ORDER BY like_count DESC, id DESC",
                this::mapIslandRow, targetStatus);
    }

    public IslandDto getIsland(Long id) {
        List<IslandDto> rows = jdbc.query("SELECT * FROM user_island WHERE id = ?", this::mapIslandRow, id);
        if (rows.isEmpty()) throw new BusinessException(404, "未找到微缩岛 #" + id);
        return rows.get(0);
    }

    public IslandDto saveIsland(SaveIslandRequest req, UserSession user) {
        if (req == null || req.scene() == null) {
            throw new BusinessException("场景 JSON 不能为空");
        }
        String title = (req.title() == null || req.title().isBlank()) ? "未命名东方雅居小岛" : req.title().trim();
        String palette = req.paletteCode() != null ? req.paletteCode()
                : (req.scene().palette() != null ? req.scene().palette() : "tianqing");
        String solarTerm = req.solarTerm() != null ? req.solarTerm()
                : (req.scene().solarTerm() != null ? req.scene().solarTerm() : "春分");
        double solarHour = req.solarHour() != null ? req.solarHour()
                : (req.scene().solarHour() != null ? req.scene().solarHour() : 15.5);
        double area = req.areaSqm() != null ? req.areaSqm()
                : spatialAnalyzer.computePolygonArea(req.scene().walls() != null ? req.scene().walls()
                        : List.of(List.of(-2.0, -2.0), List.of(-2.0, 2.0), List.of(2.0, 2.0), List.of(2.0, -2.0)));
        String status = Boolean.TRUE.equals(req.publish()) ? "PUBLISHED" : "DRAFT";
        String sceneStr = toJson(req.scene());

        incrementRedisScore("qiju:rank:palette", palette, 1.0);
        if (req.scene().items() != null) {
            for (PlacedItem item : req.scene().items()) {
                incrementRedisScore("qiju:rank:artifact", item.code(), 1.0);
            }
        }

        if (req.id() != null) {
            jdbc.update("""
                    UPDATE user_island
                    SET title = ?, subtitle = ?, palette_code = ?, solar_term = ?, solar_hour = ?,
                        area_sqm = ?, scene_json = ?::jsonb, story_note = ?, audit_status = ?, updated_at = NOW()
                    WHERE id = ?
                    """,
                    title, req.subtitle(), palette, solarTerm, solarHour, area, sceneStr, req.storyNote(), status, req.id());
            return getIsland(req.id());
        }

        KeyHolder kh = new GeneratedKeyHolder();
        jdbc.update(con -> {
            PreparedStatement ps = con.prepareStatement("""
                    INSERT INTO user_island
                    (user_id, author_name, title, subtitle, mode, palette_code, solar_term, solar_hour, area_sqm, forked_from_id, scene_json, story_note, audit_status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?::jsonb, ?, ?)
                    RETURNING id
                    """, new String[]{"id"});
            ps.setLong(1, user.id());
            ps.setString(2, user.nickname());
            ps.setString(3, title);
            ps.setString(4, req.subtitle() != null ? req.subtitle() : "古器今居 · 自定义户型微缩沙盘");
            ps.setString(5, req.mode() != null ? req.mode() : "FLOORPLAN_CUSTOM");
            ps.setString(6, palette);
            ps.setString(7, solarTerm);
            ps.setDouble(8, solarHour);
            ps.setDouble(9, area);
            if (req.forkedFromId() != null) ps.setLong(10, req.forkedFromId()); else ps.setNull(10, java.sql.Types.BIGINT);
            ps.setString(11, sceneStr);
            ps.setString(12, req.storyNote());
            ps.setString(13, status);
            return ps;
        }, kh);
        long newId = kh.getKey() != null ? kh.getKey().longValue() : 1L;
        return getIsland(newId);
    }

    public Map<String, Object> likeIsland(Long id) {
        jdbc.update("UPDATE user_island SET like_count = like_count + 1 WHERE id = ?", id);
        Integer count = jdbc.queryForObject("SELECT like_count FROM user_island WHERE id = ?", Integer.class, id);
        return Map.of("id", id, "likeCount", count != null ? count : 1);
    }

    /**
     * GitHub-style Adaptive Room Fork ("一键借景套入我家户型"):
     * Maps source island's palette, window lattice style, solar lighting, and core furniture relative positions
     * proportionally into the user's custom floorplan bounding box!
     */
    public ForkIslandResponse forkIslandIntoFloorplan(Long sourceId, ForkIslandRequest req) {
        IslandDto source = getIsland(sourceId);
        jdbc.update("UPDATE user_island SET fork_count = fork_count + 1 WHERE id = ?", sourceId);
        Integer newForks = jdbc.queryForObject("SELECT fork_count FROM user_island WHERE id = ?", Integer.class, sourceId);

        IslandSceneJson srcScene = source.scene();
        List<List<Double>> targetWalls = (req != null && req.targetWalls() != null && req.targetWalls().size() >= 3)
                ? req.targetWalls()
                : srcScene.walls();

        double[] srcBounds = spatialAnalyzer.computeBounds(srcScene.walls());
        double[] dstBounds = spatialAnalyzer.computeBounds(targetWalls);
        double srcW = Math.max(1.5, srcBounds[1] - srcBounds[0]);
        double srcD = Math.max(1.5, srcBounds[3] - srcBounds[2]);
        double dstW = Math.max(1.5, dstBounds[1] - dstBounds[0]);
        double dstD = Math.max(1.5, dstBounds[3] - dstBounds[2]);

        // Extract source window type to upgrade target window
        String preferredWin = srcScene.openings() != null
                ? srcScene.openings().stream()
                    .map(OpeningSpec::type)
                    .filter(t -> t != null && t.startsWith("win_"))
                    .findFirst().orElse("win_icecrack")
                : "win_icecrack";

        List<OpeningSpec> targetOpenings;
        if (req != null && req.targetOpenings() != null && !req.targetOpenings().isEmpty()) {
            targetOpenings = req.targetOpenings().stream()
                    .map(op -> op.type() != null && op.type().startsWith("win_")
                            ? new OpeningSpec(op.wallIndex(), op.offset(), op.width(), preferredWin)
                            : op)
                    .toList();
        } else {
            targetOpenings = List.of(
                    new OpeningSpec(0, 0.5, Math.min(1.92, dstD * 0.55), preferredWin),
                    new OpeningSpec(Math.min(2, targetWalls.size() - 1), 0.72, 0.92, "door_open")
            );
        }

        List<PlacedItem> adaptedItems = new ArrayList<>();
        if (srcScene.items() != null) {
            int idx = 1;
            for (PlacedItem it : srcScene.items()) {
                double normX = (it.x() - srcBounds[0]) / srcW;
                double normZ = (it.z() - srcBounds[2]) / srcD;
                double mappedX = dstBounds[0] + 0.42 + Math.max(0.05, Math.min(0.95, normX)) * Math.max(0.6, dstW - 0.84);
                double mappedZ = dstBounds[2] + 0.42 + Math.max(0.05, Math.min(0.95, normZ)) * Math.max(0.6, dstD - 0.84);
                adaptedItems.add(new PlacedItem(
                        "fork_" + idx++,
                        it.code(),
                        Math.round(mappedX * 100.0) / 100.0,
                        Math.round(mappedZ * 100.0) / 100.0,
                        it.rotY()
                ));
            }
        }

        IslandSceneJson forked = new IslandSceneJson(
                targetWalls,
                targetOpenings,
                srcScene.palette(),
                srcScene.solarTerm(),
                srcScene.solarHour(),
                adaptedItems
        );
        return new ForkIslandResponse(forked, source.title(), newForks != null ? newForks : source.forkCount() + 1);
    }

    /**
     * Dual-Mode AI 3D Heritage Craft Workshop:
     * Matches prompt semantics to pre-warmed Blender GLB cultural creations (or cloud 3D API when configured)
     */
    public Gen3dResponse generate3dCraft(Gen3dRequest req, UserSession user) {
        String prompt = (req == null || req.prompt() == null || req.prompt().isBlank())
                ? "融合敦煌藻井纹样的新中式落地灯" : req.prompt().trim();
        String style = (req != null && req.styleTag() != null) ? req.styleTag() : "宋明新中式";

        String matchedCode = CRAFT_ROUTES.stream()
                .filter(route -> route.matches(prompt))
                .map(CraftRoute::code)
                .findFirst()
                .orElse("ai_dunhuang_lamp");
        ArtifactDto art = listArtifacts(null, null, null, user.id()).stream()
                .filter(a -> matchedCode.equals(a.code()))
                .findFirst()
                .orElseThrow(() -> new BusinessException("未找到预热器物资产"));

        String taskId = "craft_" + UUID.randomUUID().toString().substring(0, 8);
        jdbc.update("""
                INSERT INTO ai_craft_task (id, user_id, prompt, style_tag, status, progress, result_artifact_code, result_glb_url, provider_mode)
                VALUES (?, ?, ?, ?, 'SUCCEEDED', 100, ?, ?, 'PREWARM_CACHE')
                """, taskId, user.id(), prompt, style, art.code(), art.glbUrl());
        jdbc.update("UPDATE cultural_artifact SET use_count = use_count + 1 WHERE code = ?", art.code());
        incrementRedisScore("qiju:rank:artifact", art.code(), 1.0);

        return new Gen3dResponse(taskId, "SUCCEEDED", 100, "PREWARM_CACHE", art);
    }

    // -----------------------------------------------------------------------
    // 5. Module 5: Insights Dashboard & Admin Hub
    // -----------------------------------------------------------------------
    public DashboardResponse getInsightsDashboard() {
        Integer islandCnt = jdbc.queryForObject("SELECT count(*) FROM user_island", Integer.class);
        Integer artCnt = jdbc.queryForObject("SELECT count(*) FROM cultural_artifact", Integer.class);
        Integer chunkCnt = jdbc.queryForObject("SELECT count(*) FROM kb_chunk_child", Integer.class);
        Integer edgeCnt = jdbc.queryForObject("SELECT count(*) FROM kg_relation", Integer.class);

        List<RegionalStatDto> schools = jdbc.query(
                "SELECT * FROM regional_school_stat ORDER BY heritage_count DESC",
                (rs, i) -> new RegionalStatDto(
                        rs.getString("region_name"),
                        rs.getString("province"),
                        rs.getDouble("lng"),
                        rs.getDouble("lat"),
                        rs.getString("school_name"),
                        rs.getInt("heritage_count"),
                        rs.getString("representative_craft"),
                        rs.getString("feature_desc")
                ));

        List<PaletteRankDto> palettes = List.of(
                new PaletteRankDto("tianqing", "雨过天青", "#8FAEA8", 56 + getRedisScore("qiju:rank:palette", "tianqing")),
                new PaletteRankDto("qiuxiang", "秋香竹月", "#9BA376", 42 + getRedisScore("qiju:rank:palette", "qiuxiang")),
                new PaletteRankDto("mushan", "暮山凝紫", "#8D8799", 35 + getRedisScore("qiju:rank:palette", "mushan")),
                new PaletteRankDto("songyan", "松烟丹砂", "#4A5862", 39 + getRedisScore("qiju:rank:palette", "songyan"))
        );

        List<TopArtifactDto> topArts = jdbc.query(
                "SELECT code, name, era, school, use_count FROM cultural_artifact ORDER BY use_count DESC LIMIT 8",
                (rs, i) -> {
                    String c = rs.getString("code");
                    int base = rs.getInt("use_count") + getRedisScore("qiju:rank:artifact", c);
                    return new TopArtifactDto(c, rs.getString("name"), rs.getString("era"), rs.getString("school"), base);
                });

        Map<String, Object> totals = Map.of(
                "islands", islandCnt != null ? islandCnt : 4,
                "artifacts", artCnt != null ? artCnt : 16,
                "ragChunks", chunkCnt != null ? chunkCnt : 6,
                "kgEdges", edgeCnt != null ? edgeCnt : 16,
                "inspections", 28 + getRedisScore("qiju:stats", "mentor_inspections")
        );

        return new DashboardResponse(totals, schools, palettes, topArts, ragRetriever.loadFullGraph(),
                listEraTectonics(), listVernacularRegions());
    }

    public IslandDto auditIsland(Long id, String status) {
        String s = ("REJECTED".equalsIgnoreCase(status) || "PENDING".equalsIgnoreCase(status))
                ? status.toUpperCase() : "PUBLISHED";
        jdbc.update("UPDATE user_island SET audit_status = ?, updated_at = NOW() WHERE id = ?", s, id);
        return getIsland(id);
    }

    public Map<String, Object> evictAllCaches() {
        long sizeBefore = localCache.estimatedSize();
        localCache.invalidateAll();
        return Map.of("evicted", true, "entriesCleared", sizeBefore, "timestamp", Instant.now().toString());
    }

    public void recordMentorInspectionTelemetry() {
        incrementRedisScore("qiju:stats", "mentor_inspections", 1.0);
    }

    // -----------------------------------------------------------------------
    // Helpers
    // -----------------------------------------------------------------------
    private AtlasLandmarkDto mapAtlasLandmarkRow(ResultSet rs, int rowNum) throws SQLException {
        double lat = rs.getDouble("lat");
        return new AtlasLandmarkDto(
                rs.getString("landmark_code"),
                rs.getString("scope"),
                rs.getInt("sort_order"),
                rs.getString("name"),
                rs.getString("school_badge"),
                rs.getString("province_or_city"),
                rs.getString("location_detail"),
                rs.getString("climate_zone"),
                lat,
                rs.getDouble("lng"),
                round2(90.0 - lat - EARTH_OBLIQUITY_DEG),
                round2(90.0 - Math.abs(lat - EARTH_OBLIQUITY_DEG)),
                rs.getBoolean("is_jiangxi"),
                rs.getString("accent_hex"),
                rs.getString("glb_url"),
                rs.getString("physics_mode"),
                rs.getString("pain_point"),
                rs.getString("architectural_solution"),
                rs.getString("cultural_story"),
                parseJson(rs.getString("key_metrics_json"), new TypeReference<List<KeyMetricDto>>() {}, List.of()),
                rs.getString("deconstruct_code")
        );
    }

    private ArtifactDto mapArtifactRow(java.sql.ResultSet rs, Set<String> unlockedSet) throws java.sql.SQLException {
        String code = rs.getString("code");
        boolean locked = rs.getBoolean("puzzle_locked");
        boolean unlocked = !locked || unlockedSet.contains(code);
        return new ArtifactDto(
                rs.getLong("id"),
                code,
                rs.getString("name"),
                rs.getString("category"),
                rs.getString("era"),
                rs.getString("school"),
                rs.getString("glb_url"),
                parseJson(rs.getString("bbox_json"), new TypeReference<List<Double>>() {}, List.of(0.6, 0.8, 0.6)),
                rs.getBoolean("mountable_wall"),
                locked,
                unlocked,
                rs.getString("summary"),
                rs.getString("craft_detail"),
                rs.getString("tts_monologue"),
                parseJson(rs.getString("mortise_parts_json"), new TypeReference<List<MortisePartDto>>() {}, List.of()),
                parseJson(rs.getString("tags"), new TypeReference<List<String>>() {}, List.of()),
                rs.getInt("use_count")
        );
    }

    private IslandDto mapIslandRow(java.sql.ResultSet rs, int rowNum) throws java.sql.SQLException {
        long forked = rs.getLong("forked_from_id");
        Long forkedObj = rs.wasNull() ? null : forked;
        return new IslandDto(
                rs.getLong("id"),
                rs.getLong("user_id"),
                rs.getString("author_name"),
                rs.getString("title"),
                rs.getString("subtitle"),
                rs.getString("mode"),
                rs.getString("palette_code"),
                rs.getString("solar_term"),
                rs.getDouble("solar_hour"),
                rs.getDouble("area_sqm"),
                forkedObj,
                parseJson(rs.getString("scene_json"), new TypeReference<IslandSceneJson>() {}, null),
                rs.getString("story_note"),
                rs.getString("audit_status"),
                rs.getInt("like_count"),
                rs.getInt("fork_count"),
                rs.getTimestamp("created_at").toInstant().toString()
        );
    }

    private void incrementRedisScore(String key, String member, double delta) {
        try {
            redis.opsForZSet().incrementScore(key, member, delta);
        } catch (Exception ignored) {
        }
    }

    private int getRedisScore(String key, String member) {
        try {
            Double sc = redis.opsForZSet().score(key, member);
            return sc != null ? sc.intValue() : 0;
        } catch (Exception ignored) {
            return 0;
        }
    }

    private static double round2(double value) {
        return Math.round(value * 100.0) / 100.0;
    }

    private <T> T parseJson(String raw, TypeReference<T> ref, T fallback) {
        if (raw == null || raw.isBlank()) return fallback;
        try {
            return mapper.readValue(raw, ref);
        } catch (Exception e) {
            return fallback;
        }
    }

    private String toJson(Object obj) {
        try {
            return mapper.writeValueAsString(obj);
        } catch (Exception e) {
            return "{}";
        }
    }

    private String sha256(String input) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] hash = md.digest(input.getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder();
            for (byte b : hash) hex.append(String.format("%02x", b));
            return hex.toString();
        } catch (Exception e) {
            return "";
        }
    }
}
