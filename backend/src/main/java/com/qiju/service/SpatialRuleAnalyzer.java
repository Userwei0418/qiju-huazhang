package com.qiju.service;

import com.qiju.model.QijuModels.*;
import org.springframework.stereotype.Service;

import java.util.*;

@Service
public class SpatialRuleAnalyzer {

    private static final Set<String> DESK_OR_BED = Set.of(
            "song_pingtouan", "qiaotou_table", "luohan_bed", "mortise_babu_bed", "tang_box_bed",
            "era_han_low_mat", "han_eating_an", "song_guqin_table", "modern_tea_island", "ai_bronze_table");
    private static final Set<String> WORK_SURFACES = Set.of(
            "song_pingtouan", "qiaotou_table", "song_guqin_table", "modern_tea_island");
    private static final Set<String> CHAIRS = Set.of(
            "ming_quanyi", "mortise_jiaoyi_chair", "tang_crescent_stool", "song_rose_chair",
            "ming_official_hat_chair", "ming_drum_stool", "modern_lounge");
    private static final Set<String> TABLETOP_PROPS = Set.of(
            "celadon_vase", "taihu_bonsai", "han_boshan_censer", "tang_sancai_camel", "tang_bronze_mirror",
            "song_tea_whisk_set", "song_ding_lotus", "lamp_suzhou_silk", "plant_orchid_rock",
            "ai_bluewhite_speaker", "mortise_luban_lock");
    private static final Set<String> WALL_MOUNTS = Set.of(
            "door_gefan_four", "wall_landscape_scroll", "wall_calligraphy_plaque");
    private static final Set<String> PRIVACY_BARRIERS = Set.of(
            "screen_silk", "qing_zitan_throne_screen", "ming_painting_cabinet",
            "mortise_guantou_cabinet", "arch_huizhou_skywell", "arch_ganpai_skywell", "arch_hakka_weiwu");
    private static final Set<String> LAMPS = Set.of(
            "lantern_bamboo", "lamp_palace_hex", "lamp_suzhou_silk", "ai_dunhuang_lamp", "ai_sanxingdui_lamp");
    private static final double WALKWAY_WARNING_GAP = 0.42;
    private static final double WALKWAY_TARGET_GAP = 0.64;
    private static final double MAX_DOOR_SIGHTLINE = 4.5;
    private static final double MAX_WINDOW_DISTANCE = 4.0;
    private static final double MIN_CHAIR_DISTANCE = 0.52;
    private static final double MAX_CHAIR_DISTANCE = 1.05;
    private static final double CHAIR_ASSOCIATION_DISTANCE = 1.55;

    private record AssetFootprint(String name, double halfWidth, double halfDepth) {}

    // Y-up catalog bounds projected onto the floor plane, in meters.
    private static final AssetFootprint DEFAULT_FOOTPRINT = new AssetFootprint("", 0.35, 0.35);
    private static final Map<String, AssetFootprint> APPROX_RADII = Map.ofEntries(
            Map.entry("arch_pavilion_section", new AssetFootprint("江南歇山亭榭四层营造剖面", 1.200, 1.200)),
            Map.entry("arch_huizhou_skywell", new AssetFootprint("徽派“四水归堂”马头墙天井五层剖面", 1.400, 1.400)),
            Map.entry("arch_ganpai_skywell", new AssetFootprint("赣派流坑“红石门框·叠涩望火墙”天井堂屋五层剖面", 1.400, 1.430)),
            Map.entry("arch_hakka_weiwu", new AssetFootprint("赣南关西新围“四角炮楼·九井十八厅”方形围屋五层烫样", 1.550, 1.550)),
            Map.entry("arch_siheyuan_chuihua", new AssetFootprint("京派四合院“一殿一卷”垂花门五层剖面", 1.250, 1.100)),
            Map.entry("arch_tang_dougong", new AssetFootprint("佛光寺盛唐“七铺作双抄双下昂”斗拱解剖", 1.050, 1.050)),
            Map.entry("arch_moon_gate_wall", new AssetFootprint("苏式云墙满月洞门借景四层剖面", 1.300, 0.700)),
            Map.entry("song_pingtouan", new AssetFootprint("宋式夹头榫平头画案", 0.860, 0.360)),
            Map.entry("ming_quanyi", new AssetFootprint("明式黄花梨五接圈椅", 0.320, 0.260)),
            Map.entry("mortise_babu_bed", new AssetFootprint("明代江南千工拔步床（屋中之屋）", 1.100, 0.925)),
            Map.entry("mortise_luban_lock", new AssetFootprint("六根鲁班锁（十字暗榫心法标本）", 0.280, 0.280)),
            Map.entry("mortise_jiaoyi_chair", new AssetFootprint("明代黄花梨圆后背折叠交椅", 0.340, 0.290)),
            Map.entry("mortise_guantou_cabinet", new AssetFootprint("明式黄花梨圆角柜（木轴门枢结构）", 0.480, 0.240)),
            Map.entry("mortise_fangjiao_stand", new AssetFootprint("宋式高束腰霸王枨香花几", 0.260, 0.260)),
            Map.entry("win_icecrack", new AssetFootprint("苏式冰裂纹木格漏窗", 0.960, 0.030)),
            Map.entry("win_begonia", new AssetFootprint("江南海棠步步锦花窗", 0.960, 0.030)),
            Map.entry("win_song_lattice", new AssetFootprint("宋式密直棂上支摘窗", 0.960, 0.140)),
            Map.entry("win_wanzi_fret", new AssetFootprint("明清万字不到头吉祥花窗", 0.960, 0.030)),
            Map.entry("win_turtle_hex", new AssetFootprint("锦地龟背六角攒斗漏窗", 0.960, 0.030)),
            Map.entry("win_moon_round", new AssetFootprint("姑苏满月套梅花圆洞窗", 0.960, 0.040)),
            Map.entry("win_guang_manzhou", new AssetFootprint("广作岭南五彩套色满洲窗", 0.960, 0.035)),
            Map.entry("win_tang_pozi", new AssetFootprint("盛唐朱漆三棱破子直棂窗", 0.960, 0.040)),
            Map.entry("door_gefan_four", new AssetFootprint("宋明四抹头绦环板隔扇门", 0.900, 0.040)),
            Map.entry("partition_moon_gate", new AssetFootprint("室内博古满月洞门框景隔断", 1.100, 0.160)),
            Map.entry("era_han_low_mat", new AssetFootprint("秦汉蒲草编织筵席与朱黑漆案", 0.825, 0.575)),
            Map.entry("han_pingji_armrest", new AssetFootprint("战国秦汉三足弧形朱漆凭几", 0.390, 0.140)),
            Map.entry("han_boshan_censer", new AssetFootprint("西汉错金青铜仙山博山炉", 0.130, 0.130)),
            Map.entry("han_lianhe_drum", new AssetFootprint("楚汉漆绘虎座凤架悬鼓摆件", 0.340, 0.160)),
            Map.entry("han_eating_an", new AssetFootprint("汉代蹄足朱漆食案配羽觞耳杯", 0.460, 0.270)),
            Map.entry("tang_box_bed", new AssetFootprint("盛唐朱漆描金壶门箱形床榻", 0.940, 0.530)),
            Map.entry("tang_crescent_stool", new AssetFootprint("唐代螺钿宝相花月牙坐墩", 0.260, 0.200)),
            Map.entry("tang_sancai_camel", new AssetFootprint("唐三彩胡人载乐骆驼博古件", 0.210, 0.110)),
            Map.entry("tang_pipa_stand", new AssetFootprint("盛唐螺钿五弦曲颈琵琶连立架", 0.220, 0.180)),
            Map.entry("tang_bronze_mirror", new AssetFootprint("盛唐海兽葡萄铜镜连宝座镜台", 0.180, 0.120)),
            Map.entry("song_guqin_table", new AssetFootprint("宋制仲尼式断纹古琴配琴砖卓", 0.740, 0.270)),
            Map.entry("song_rose_chair", new AssetFootprint("宋式细圆材横棂玫瑰文椅", 0.290, 0.240)),
            Map.entry("song_tea_whisk_set", new AssetFootprint("宋代兔毫建盏汤瓶茶筅点茶席", 0.240, 0.160)),
            Map.entry("song_incense_stand", new AssetFootprint("宋式五足梅花高香几配哥窑炉", 0.220, 0.220)),
            Map.entry("song_scroll_rack", new AssetFootprint("宋代斑竹画斗与山水手卷缸", 0.190, 0.190)),
            Map.entry("celadon_vase", new AssetFootprint("汝窑天青釉胆瓶斜梅清供", 0.140, 0.110)),
            Map.entry("song_ding_lotus", new AssetFootprint("定窑白釉刻花荷口碗水培睡莲", 0.170, 0.170)),
            Map.entry("qiaotou_table", new AssetFootprint("明式翘头长条供案", 0.780, 0.220)),
            Map.entry("luohan_bed", new AssetFootprint("宋韵三屏风独板罗汉床", 0.960, 0.460)),
            Map.entry("duobaoge_shelf", new AssetFootprint("错落博古多宝格书架", 0.540, 0.160)),
            Map.entry("screen_silk", new AssetFootprint("三扇素绢青绿山水折屏", 0.660, 0.140)),
            Map.entry("ming_official_hat_chair", new AssetFootprint("明式黄花梨四出头官帽椅", 0.310, 0.260)),
            Map.entry("ming_drum_stool", new AssetFootprint("明清紫檀海棠开光坐鼓绣墩", 0.200, 0.200)),
            Map.entry("ming_painting_cabinet", new AssetFootprint("明式万字纹亮格藏书立柜", 0.490, 0.220)),
            Map.entry("qing_zitan_throne_screen", new AssetFootprint("京作紫檀嵌掐丝珐琅三折座屏", 0.840, 0.180)),
            Map.entry("lantern_bamboo", new AssetFootprint("非遗东阳竹编落地宫灯", 0.190, 0.190)),
            Map.entry("lamp_palace_hex", new AssetFootprint("明清朱穗六角流苏羊角高架宫灯", 0.230, 0.230)),
            Map.entry("lamp_suzhou_silk", new AssetFootprint("苏绣团扇竹影护眼案头台灯", 0.150, 0.090)),
            Map.entry("taihu_bonsai", new AssetFootprint("太湖瘦石文人迎客松盆景", 0.260, 0.190)),
            Map.entry("plant_orchid_rock", new AssetFootprint("宜兴紫砂盆幽兰拳石案头清供", 0.180, 0.140)),
            Map.entry("plant_bamboo_trough", new AssetFootprint("室内青石水钵菖蒲与潇湘竹景槽", 0.575, 0.180)),
            Map.entry("wall_landscape_scroll", new AssetFootprint("北宋《千里江山图》青绿横披画卷", 0.780, 0.025)),
            Map.entry("wall_calligraphy_plaque", new AssetFootprint("明代文徵明“室雅何须大”漆金匾联", 0.710, 0.030)),
            Map.entry("modern_lounge", new AssetFootprint("当代极简亚麻休闲单椅", 0.360, 0.350)),
            Map.entry("modern_cloud_sofa", new AssetFootprint("当代“云岫”燕麦棉麻三人主沙发", 1.080, 0.460)),
            Map.entry("modern_tea_island", new AssetFootprint("当代青石岩板配黑胡桃整木功夫茶桌", 0.910, 0.390)),
            Map.entry("modern_floor_rug_ink", new AssetFootprint("水墨远山渐变羊毛编织大圆毯", 1.100, 1.100)),
            Map.entry("ai_dunhuang_lamp", new AssetFootprint("AI文创·敦煌藻井流光落地灯", 0.210, 0.210)),
            Map.entry("ai_bronze_table", new AssetFootprint("AI文创·青铜云雷纹胡桃木边几", 0.260, 0.260)),
            Map.entry("ai_sanxingdui_lamp", new AssetFootprint("AI文创·三星堆青铜神树分形氛围灯", 0.240, 0.240)),
            Map.entry("ai_bluewhite_speaker", new AssetFootprint("AI文创·元青花缠枝莲陶瓷声学音箱", 0.160, 0.160)),
            Map.entry("ai_mortise_cat_tree", new AssetFootprint("AI文创·鲁班斗拱榫卯原木猫爬架", 0.390, 0.340))
    );

    public record SpatialAnalysisResult(
            double areaSqm,
            double[] centroid,
            double[] bounds, // [minX, maxX, minZ, maxZ]
            int score,
            String sceneSummary,
            List<DefectDto> defects,
            List<ScenePatchDto> patches,
            List<String> seedEntityKeys,
            String ragKeywordQuery,
            double[] queryEmbedding
    ) {}

    private static final List<List<Double>> DEFAULT_WALLS = List.of(
            List.of(-2.2, -2.0), List.of(-2.2, 2.0), List.of(2.1, 2.0), List.of(2.1, -2.0));

    private List<List<Double>> sanitizeWalls(List<List<Double>> rawWalls) {
        if (rawWalls == null) return DEFAULT_WALLS;
        List<List<Double>> valid = rawWalls.stream()
                .filter(p -> p != null && p.size() >= 2 && p.get(0) != null && p.get(1) != null
                        && Double.isFinite(p.get(0)) && Double.isFinite(p.get(1)))
                .toList();
        return valid.size() >= 3 ? valid : DEFAULT_WALLS;
    }

    public SpatialAnalysisResult analyze(IslandSceneJson scene, String userQuestion) {
        List<List<Double>> walls = sanitizeWalls(scene != null ? scene.walls() : null);
        List<OpeningSpec> openings = (scene != null && scene.openings() != null)
                ? scene.openings().stream().filter(Objects::nonNull).toList() : List.of();
        List<PlacedItem> items = (scene != null && scene.items() != null)
                ? scene.items().stream().filter(it -> it != null && it.code() != null).toList() : List.of();
        String palette = (scene != null && scene.palette() != null) ? scene.palette() : "tianqing";
        String solarTerm = (scene != null && scene.solarTerm() != null) ? scene.solarTerm() : "春分";
        double solarHour = (scene != null && scene.solarHour() != null) ? scene.solarHour() : 15.5;

        double areaSqm = computePolygonArea(walls);
        double[] bounds = computeBounds(walls);
        double[] centroid = new double[]{(bounds[0] + bounds[1]) * 0.5, (bounds[2] + bounds[3]) * 0.5};

        List<DefectDto> defects = new ArrayList<>();
        List<ScenePatchDto> patches = new ArrayList<>();
        Set<String> seedEntities = new LinkedHashSet<>();
        StringBuilder kwBuilder = new StringBuilder();
        double[] vec = new double[12];

        List<WallOpening> doors = new ArrayList<>();
        List<WallOpening> windows = new ArrayList<>();
        double inwardSign = Math.signum(signedDoubleArea(walls));
        for (OpeningSpec opening : openings) {
            if (opening.type() == null) continue;
            WallOpening measured = measureOpening(walls, opening, inwardSign);
            if (opening.type().startsWith("door")) {
                doors.add(measured);
            } else if (isWindow(opening.type())) {
                windows.add(measured);
            }
        }

        if (!windows.isEmpty()) {
            seedEntities.add("prin_jiejing");
            vec[1] += 0.65;
            vec[8] += 0.45;
            kwBuilder.append("借景 漏窗 斜阳 ");
            for (WallOpening window : windows) {
                if ("win_icecrack".equals(window.type())) seedEntities.add("art_icecrack_win");
                if ("win_guang_manzhou".equals(window.type())) seedEntities.add("win_guang_manzhou");
                kwBuilder.append(friendlyName(window.type())).append(' ');
            }
        } else {
            defects.add(new DefectDto("PLAIN_WINDOW", "INFO", "轩窗未设园林漏窗格心",
                    "当前墙面未嵌入传统花窗，少了《园冶》“轩窗巧借四时竹影”的光影韵律。"));
            vec[1] += 0.85;
            kwBuilder.append("园冶 借景 漏窗 花窗 ");
        }

        List<PlacedItem> desksAndBeds = items.stream().filter(it -> DESK_OR_BED.contains(it.code())).toList();
        List<PlacedItem> chairs = items.stream().filter(it -> CHAIRS.contains(it.code())).toList();
        List<Footprint> barriers = items.stream().filter(it -> PRIVACY_BARRIERS.contains(it.code()))
                .map(this::footprint).toList();
        if (!desksAndBeds.isEmpty()) {
            seedEntities.add("art_song_table");
            vec[2] += 0.60;
        }
        if (!chairs.isEmpty()) {
            seedEntities.add("art_ming_chair");
            vec[3] += 0.55;
        }

        for (PlacedItem target : desksAndBeds) {
            Footprint layout = footprint(target);
            Point center = layout.center();
            for (WallOpening door : doors) {
                Point direction = center.minus(door.center());
                double dist = direction.length();
                boolean inSightline = direction.dot(door.inward()) > 0 && dist < MAX_DOOR_SIGHTLINE
                        && Math.abs(direction.dot(door.tangent())) <= door.halfWidth() + layout.extent(door.tangent());
                if (!inSightline || barriers.stream().anyMatch(screen -> screen.segmentEntry(door.center(), center) < 1)) {
                    continue;
                }
                defects.add(new DefectDto("DOOR_CLASH_DESK", "WARN", "入户视线直冲几案或卧榻",
                        String.format("门洞正对【%s】，距中心约 %.2fm，中间可设素屏形成视线缓冲。",
                                friendlyName(target.code()), dist)));
                seedEntities.add("defect_door_clash");
                seedEntities.add("prin_zhangjing");
                seedEntities.add("art_folding_screen");
                vec[0] += 0.95;
                kwBuilder.append("长物志 室庐 门冲 折屏 障景 ");

                Point proposed = door.center().plus(direction.times(0.36));
                PlacedItem existingScreen = items.stream().filter(it -> "screen_silk".equals(it.code()))
                        .findFirst().orElse(null);
                double rotation = Math.toDegrees(Math.atan2(door.inward().x(), door.inward().z()));
                patches.add(new ScenePatchDto("UPSERT_ITEM",
                        existingScreen == null ? "mentor_screen_1" : existingScreen.uid(), "screen_silk",
                        "于门洞与【" + friendlyName(target.code()) + "】之间布设素绢折屏",
                        round2(clamp(proposed.x(), bounds[0] + 0.55, bounds[1] - 0.55)),
                        round2(clamp(proposed.z(), bounds[2] + 0.55, bounds[3] - 0.55)), round2(rotation)));
                break;
            }
        }

        for (PlacedItem desk : desksAndBeds) {
            if (!WORK_SURFACES.contains(desk.code())) continue;
            Point center = pointOf(desk);
            PlacedItem chair = chairs.stream()
                    .filter(it -> pointOf(it).minus(center).length() <= CHAIR_ASSOCIATION_DISTANCE)
                    .min(Comparator.comparingDouble(it -> pointOf(it).minus(center).length())).orElse(null);
            if (chair != null) {
                double distance = pointOf(chair).minus(center).length();
                double angleDiff = Math.abs(normalizeDeg(chair.rotY() - desk.rotY()));
                if (distance > MAX_CHAIR_DISTANCE || distance < MIN_CHAIR_DISTANCE || angleDiff > 16.0) {
                    defects.add(new DefectDto("CHAIR_LIGHT_MISALIGN", "WARN", "坐具与几案的间距或朝向偏斜",
                            String.format("【%s】距【%s】%.2fm、偏角 %.0f°，宜沿案面回正并留出起坐余量。",
                                    friendlyName(chair.code()), friendlyName(desk.code()), distance, angleDiff)));
                    seedEntities.add("defect_backlight");
                    vec[2] += 0.70;
                    vec[3] += 0.65;
                    kwBuilder.append("长物志 几榻 书案 采光 临窗 坐具 ");
                    double chairOffset = Math.max(0.76, footprint(desk).shape().halfDepth()
                            + footprint(chair).shape().halfDepth() + 0.12);
                    Point proposed = center.minus(facing(desk.rotY()).times(chairOffset));
                    patches.add(new ScenePatchDto("UPSERT_ITEM", chair.uid(), chair.code(),
                            "将【" + friendlyName(chair.code()) + "】移至案后并回正",
                            round2(clamp(proposed.x(), bounds[0] + 0.45, bounds[1] - 0.45)),
                            round2(clamp(proposed.z(), bounds[2] + 0.45, bounds[3] - 0.45)), desk.rotY()));
                }
            }

            Point seat = chair == null ? center : pointOf(chair);
            Point facing = facing(chair == null ? desk.rotY() : chair.rotY());
            List<Point> nearbyLight = windows.stream().map(op -> op.center().minus(seat))
                    .filter(delta -> delta.length() <= MAX_WINDOW_DISTANCE).toList();
            if (!nearbyLight.isEmpty()
                    && nearbyLight.stream().allMatch(delta -> facing.dot(delta) < -0.65 * delta.length())) {
                defects.add(new DefectDto("BACKLIGHT_DESK", "WARN", "几案背窗受光",
                        "【" + friendlyName(desk.code()) + "】近处花窗都在坐者背后，建议转为侧窗受光。"));
                seedEntities.add("defect_backlight");
                vec[2] += 0.70;
                vec[8] += 0.40;
                kwBuilder.append("临窗 书案 背窗 逆光 ");
            }
        }

        List<Footprint> floorItems = items.stream().filter(it -> isFloorObstacle(it.code()))
                .map(this::footprint).toList();
        for (int i = 0; i < floorItems.size(); i++) {
            for (int j = i + 1; j < floorItems.size(); j++) {
                Footprint first = floorItems.get(i);
                Footprint second = floorItems.get(j);
                PlacedItem a = first.item();
                PlacedItem b = second.item();
                double netGap = first.clearance(second);
                if (netGap >= WALKWAY_WARNING_GAP || (netGap > 0 && isNaturalPair(a.code(), b.code()))) continue;

                defects.add(new DefectDto("NARROW_WALKWAY", "WARN", "局部通行净宽不足（违背“贵疏不贵密”）",
                        String.format("【%s】与【%s】相距 %.2fm，宜留出约 0.60m 通行净宽。",
                                friendlyName(a.code()), friendlyName(b.code()), netGap)));
                seedEntities.add("defect_narrow_path");
                seedEntities.add("prin_shulang");
                vec[6] += 0.90;
                kwBuilder.append("长物志 位置 过道 留白 间距 动线 ");

                Point separation = second.center().minus(first.center());
                Point direction = separation.length() > 1e-3
                        ? separation.times(1 / separation.length()) : new Point(1, 0);
                double needed = WALKWAY_TARGET_GAP + first.extent(direction) + second.extent(direction);
                Point proposed = first.center().plus(direction.times(needed));
                double marginX = second.extent(new Point(1, 0)) + 0.08;
                double marginZ = second.extent(new Point(0, 1)) + 0.08;
                patches.add(new ScenePatchDto(
                        "UPSERT_ITEM", b.uid(), b.code(), "外移【" + friendlyName(b.code()) + "】拓宽室内动线",
                        round2(clamp(proposed.x(), bounds[0] + marginX, bounds[1] - marginX)),
                        round2(clamp(proposed.z(), bounds[2] + marginZ, bounds[3] - marginZ)), b.rotY()));
                break;
            }
        }

        // Rule 4: Night Reading Warm Lantern Check
        boolean isNight = solarHour >= 18.5 || solarHour <= 6.2;
        boolean hasLamp = items.stream().anyMatch(it -> LAMPS.contains(it.code()));
        if (isNight && !hasLamp) {
            defects.add(new DefectDto(
                    "NIGHT_LANTERN_NEEDED",
                    "INFO",
                    "戌亥夜读缺少暖色宫灯补光",
                    "当前处于夜间时辰，仅凭窗外月色幽暗伤目，宜添置一盏非遗竹编落地宫灯温暖书斋。"
            ));
            vec[10] += 0.75;
            patches.add(new ScenePatchDto(
                    "UPSERT_ITEM", "mentor_lantern_1", "lantern_bamboo",
                    "于书斋隅角添置【非遗东阳竹编落地宫灯】营造 2700K 夜读暖光",
                    round2(bounds[0] + 0.55), round2(bounds[2] + 0.55), 0.0
            ));
        }

        seedEntities.add("pal_tianqing");
        vec[5] += 0.45;
        vec[11] += 0.50;

        if (userQuestion != null && !userQuestion.isBlank()) {
            kwBuilder.append(" ").append(userQuestion);
            applyQuestionTopicBoost(userQuestion, vec, seedEntities);
        }

        int score = Math.max(62, Math.min(98, 96 - defects.size() * 7));
        String winLabel = windows.isEmpty() ? "普通现代窗洞" : windows.stream()
                .map(op -> friendlyName(op.type())).distinct().reduce((a, b) -> a + " / " + b).orElseThrow();
        String summary = String.format("实测面积 %.1f㎡ · %s · 节气【%s %.1f时】 · 色谱【%s】 · 陈设 %d 件",
                areaSqm, winLabel, solarTerm, solarHour, palette, items.size());

        return new SpatialAnalysisResult(
                round2(areaSqm), centroid, bounds, score, summary,
                defects, patches, new ArrayList<>(seedEntities),
                kwBuilder.toString().trim(), normalizeVec(vec)
        );
    }

    public double[] encodeQuestionVector(String question) {
        double[] vec = new double[]{0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1};
        Set<String> dummy = new HashSet<>();
        if (question != null) {
            applyQuestionTopicBoost(question, vec, dummy);
        }
        return normalizeVec(vec);
    }

    public Set<String> extractQuestionEntities(String question) {
        Set<String> entities = new LinkedHashSet<>();
        double[] dummy = new double[12];
        if (question != null) {
            applyQuestionTopicBoost(question, dummy, entities);
        }
        if (entities.isEmpty()) {
            entities.add("book_zhangwuzhi");
            entities.add("join_jiatousun");
        }
        return entities;
    }

    private void applyQuestionTopicBoost(String q, double[] vec, Set<String> entities) {
        if (containsAny(q, "门", "冲", "屏风", "折屏", "玄关", "障景")) {
            vec[0] += 1.2; entities.add("prin_zhangjing"); entities.add("art_folding_screen");
        }
        if (containsAny(q, "窗", "冰裂", "海棠", "借景", "园冶", "花窗", "支摘")) {
            vec[1] += 1.2; entities.add("prin_jiejing"); entities.add("art_icecrack_win"); entities.add("book_yuanye");
        }
        if (containsAny(q, "案", "桌", "平头案", "书房", "书斋", "采光", "逆光")) {
            vec[2] += 1.1; entities.add("art_song_table");
        }
        if (containsAny(q, "椅", "圈椅", "罗汉床", "天圆地方", "靠背")) {
            vec[3] += 1.2; entities.add("art_ming_chair"); entities.add("prin_tianyuandifang");
        }
        if (containsAny(q, "多宝格", "博古", "花瓶", "汝窑", "胆瓶", "盆景")) {
            vec[4] += 1.0;
        }
        if (containsAny(q, "色", "天青", "秋香", "暮山", "松烟", "配色")) {
            vec[5] += 1.2; entities.add("pal_tianqing");
        }
        if (containsAny(q, "过道", "拥挤", "间距", "动线", "留白", "疏")) {
            vec[6] += 1.1; entities.add("prin_shulang");
        }
        if (containsAny(q, "榫", "卯", "夹头榫", "楔钉榫", "步步高", "侧脚", "斗拱", "营造法式")) {
            vec[7] += 1.5; entities.add("join_jiatousun"); entities.add("join_xiedingsun"); entities.add("join_bubugao"); entities.add("book_yingzaofashi");
        }
        if (containsAny(q, "节气", "春分", "冬至", "日晷", "太阳", "光影")) {
            vec[8] += 1.0;
        }
        if (containsAny(q, "拔步床", "千工")) entities.add("mortise_babu_bed");
        if (containsAny(q, "佛光寺", "七铺作", "下昂")) entities.add("arch_tang_dougong");
        if (containsAny(q, "四水归堂", "马头墙", "天井")) entities.add("arch_huizhou_skywell");
        if (containsAny(q, "垂花门", "垂莲柱")) entities.add("arch_siheyuan_chuihua");
        if (containsAny(q, "满洲窗", "套色玻璃")) entities.add("win_guang_manzhou");
        if (containsAny(q, "月洞门", "砖券")) entities.add("arch_moon_gate_wall");
        if (containsAny(q, "霸王枨", "高束腰")) entities.add("mortise_fangjiao_stand");
        if (containsAny(q, "圆角柜", "木门轴", "门枢")) entities.add("mortise_guantou_cabinet");
        if (containsAny(q, "点茶", "建盏", "茶筅", "大观茶论")) {
            entities.add("prin_song_diancha");
            vec[4] += 1.0;
        }
        if (containsAny(q, "江西", "赣派", "流坑", "红石", "望火墙", "冬瓜梁")) {
            entities.add("school_jiangyou");
            entities.add("arch_ganpai_skywell");
            entities.add("join_donggualiang");
            vec[7] += 1.1;
            vec[8] += 0.9;
        }
        if (containsAny(q, "样式雷", "烫样", "永修")) {
            entities.add("heritage_yangshilei");
            entities.add("book_yangshilei_archive");
            vec[7] += 1.3;
        }
        if (containsAny(q, "围屋", "关西新围", "九井十八厅", "三合土")) {
            entities.add("arch_hakka_weiwu");
            entities.add("school_jiangyou");
            vec[8] += 1.1;
        }
        if (containsAny(q, "滕王阁")) entities.add("arch_tengwangge");
        if (containsAny(q, "白鹿洞", "书院")) {
            entities.add("arch_bailudong");
            vec[1] += 0.9;
            vec[2] += 0.9;
        }
        if (containsAny(q, "举折", "举架", "斗口", "工程做法")) {
            entities.add("prin_juzhe_jujia");
            entities.add("book_gongcheng_zeli");
            vec[7] += 1.4;
        }
    }

    private boolean containsAny(String text, String... keys) {
        for (String k : keys) {
            if (text.contains(k)) return true;
        }
        return false;
    }

    private boolean isNaturalPair(String a, String b) {
        return (WORK_SURFACES.contains(a) && CHAIRS.contains(b)) || (WORK_SURFACES.contains(b) && CHAIRS.contains(a))
                || ("luohan_bed".equals(a) && "ai_bronze_table".equals(b))
                || ("ai_bronze_table".equals(a) && "luohan_bed".equals(b))
                || ("modern_cloud_sofa".equals(a) && "modern_tea_island".equals(b))
                || ("modern_tea_island".equals(a) && "modern_cloud_sofa".equals(b));
    }

    private boolean isFloorObstacle(String code) {
        return !isWindow(code) && !WALL_MOUNTS.contains(code) && !TABLETOP_PROPS.contains(code)
                && !"modern_floor_rug_ink".equals(code);
    }

    private boolean isWindow(String code) {
        return code.startsWith("win_");
    }

    public double computePolygonArea(List<List<Double>> walls) {
        return Math.max(4.0, Math.abs(signedDoubleArea(walls)) * 0.5);
    }

    private double signedDoubleArea(List<List<Double>> walls) {
        double sum = 0.0;
        for (int i = 0; i < walls.size(); i++) {
            List<Double> a = walls.get(i);
            List<Double> b = walls.get((i + 1) % walls.size());
            sum += a.get(0) * b.get(1) - b.get(0) * a.get(1);
        }
        return sum;
    }

    public double[] computeBounds(List<List<Double>> walls) {
        double minX = Double.POSITIVE_INFINITY, maxX = Double.NEGATIVE_INFINITY;
        double minZ = Double.POSITIVE_INFINITY, maxZ = Double.NEGATIVE_INFINITY;
        for (List<Double> p : walls) {
            minX = Math.min(minX, p.get(0));
            maxX = Math.max(maxX, p.get(0));
            minZ = Math.min(minZ, p.get(1));
            maxZ = Math.max(maxZ, p.get(1));
        }
        return new double[]{minX, maxX, minZ, maxZ};
    }

    private record Point(double x, double z) {
        Point plus(Point other) { return new Point(x + other.x, z + other.z); }
        Point minus(Point other) { return new Point(x - other.x, z - other.z); }
        Point times(double t) { return new Point(x * t, z * t); }
        double dot(Point other) { return x * other.x + z * other.z; }
        double length() { return Math.hypot(x, z); }
    }

    private record WallOpening(String type, Point center, Point tangent, Point inward, double halfWidth) {}

    private WallOpening measureOpening(List<List<Double>> walls, OpeningSpec opening, double inwardSign) {
        int index = Math.floorMod(opening.wallIndex(), walls.size());
        List<Double> start = walls.get(index);
        List<Double> end = walls.get((index + 1) % walls.size());
        Point a = new Point(start.get(0), start.get(1));
        Point span = new Point(end.get(0), end.get(1)).minus(a);
        double length = span.length();
        Point tangent = length > 1e-6 ? span.times(1 / length) : new Point(0, 0);
        double width = clamp(opening.width(), 0, length);
        Point center = a.plus(span.times(0.5))
                .plus(tangent.times((clamp(opening.offset(), 0.18, 0.82) - 0.5) * (length - width * 0.65)));
        Point inward = new Point(-tangent.z(), tangent.x()).times(inwardSign);
        return new WallOpening(opening.type(), center, tangent, inward, width * 0.5);
    }

    private Point pointOf(PlacedItem item) {
        return new Point(item.x(), item.z());
    }

    private Point facing(double angle) {
        double rad = Math.toRadians(angle);
        return new Point(Math.sin(rad), Math.cos(rad));
    }

    private Footprint footprint(PlacedItem item) {
        Point front = facing(item.rotY());
        return new Footprint(item, pointOf(item), new Point(front.z(), -front.x()), front,
                APPROX_RADII.getOrDefault(item.code(), DEFAULT_FOOTPRINT));
    }

    private record Footprint(PlacedItem item, Point center, Point side, Point front, AssetFootprint shape) {
        double extent(Point direction) {
            return shape.halfWidth() * Math.abs(side.dot(direction)) + shape.halfDepth() * Math.abs(front.dot(direction));
        }

        Point[] corners() {
            Point width = side.times(shape.halfWidth());
            Point depth = front.times(shape.halfDepth());
            return new Point[]{center.plus(width).plus(depth), center.minus(width).plus(depth),
                    center.minus(width).minus(depth), center.plus(width).minus(depth)};
        }

        double distanceTo(Point point) {
            Point delta = point.minus(center);
            return Math.hypot(Math.max(0, Math.abs(delta.dot(side)) - shape.halfWidth()),
                    Math.max(0, Math.abs(delta.dot(front)) - shape.halfDepth()));
        }

        // Clip the segment against the two axis intervals of this oriented rectangle.
        double segmentEntry(Point from, Point to) {
            Point origin = from.minus(center);
            Point vector = to.minus(from);
            double[] p = {origin.dot(side), origin.dot(front)};
            double[] d = {vector.dot(side), vector.dot(front)};
            double[] half = {shape.halfWidth(), shape.halfDepth()};
            double near = 0;
            double far = 1;
            for (int axis = 0; axis < half.length; axis++) {
                if (Math.abs(d[axis]) < 1e-9) {
                    if (Math.abs(p[axis]) > half[axis]) return Double.POSITIVE_INFINITY;
                    continue;
                }
                double a = (-half[axis] - p[axis]) / d[axis];
                double b = (half[axis] - p[axis]) / d[axis];
                near = Math.max(near, Math.min(a, b));
                far = Math.min(far, Math.max(a, b));
                if (near > far) return Double.POSITIVE_INFINITY;
            }
            return near;
        }

        double clearance(Footprint other) {
            double gap = Double.POSITIVE_INFINITY;
            Point[] vertices = corners();
            for (int i = 0; i < vertices.length; i++) {
                if (Double.isFinite(other.segmentEntry(vertices[i], vertices[(i + 1) % vertices.length]))) return 0;
                gap = Math.min(gap, other.distanceTo(vertices[i]));
            }
            for (Point corner : other.corners()) {
                gap = Math.min(gap, distanceTo(corner));
            }
            return gap;
        }
    }

    private double[] normalizeVec(double[] v) {
        double norm = 0.0;
        for (double x : v) norm += x * x;
        norm = Math.sqrt(norm);
        if (norm < 1e-9) return v;
        double[] out = new double[v.length];
        for (int i = 0; i < v.length; i++) out[i] = v[i] / norm;
        return out;
    }

    private String friendlyName(String code) {
        AssetFootprint catalogEntry = APPROX_RADII.get(code);
        return catalogEntry == null ? code : catalogEntry.name();
    }

    private double clamp(double value, double low, double high) {
        return low <= high ? Math.max(low, Math.min(high, value)) : (low + high) * 0.5;
    }
    private double round2(double v) { return Math.round(v * 100.0) / 100.0; }
    private double normalizeDeg(double d) {
        double r = d % 360.0;
        if (r > 180.0) r -= 360.0;
        if (r < -180.0) r += 360.0;
        return r;
    }
}
