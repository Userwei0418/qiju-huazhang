-- ============================================================================
-- 栖居华章 (Qiju Huazhang) —— 05 断代大木量化标尺 · 九州风土与江右营造专题扩充包
-- 执笔：Antigravity（严守古建史实考据与古典文学质感，支持无限次幂等重放）
-- 涵盖：
--   1. arch_era_tectonic（五大历史断代大木结构量化参数表）
--   2. arch_vernacular_region（江右双绝C位领衔 · 九大传统民居微气候与构造物理表）
--   3. 新增 2 套江西五层可拆解 3D 古建烫样资产（arch_ganpai_skywell / arch_hakka_weiwu -> 全库 66 件器物/建筑 + 1 共用底座 = 67 GLB）
--   4. 新增第 9 座江右主题样板岛 & 2 个江西营造地理星标
--   5. 新增 6 部建筑史与江右典籍、8 父块、16 子块混合检索语料及对应知识图谱实体/边
-- ============================================================================

BEGIN;

-- ----------------------------------------------------------------------------
-- 1. 纵向断代：五大历史时期大木法式与视高耦合量化表 (arch_era_tectonic)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS arch_era_tectonic (
    era_code VARCHAR(32) PRIMARY KEY,
    era_name VARCHAR(64) NOT NULL,
    period_span VARCHAR(64) NOT NULL,
    sort_order INT NOT NULL,
    modular_system VARCHAR(96) NOT NULL,
    representative_monument VARCHAR(128) NOT NULL,
    classic_treatise VARCHAR(96) NOT NULL,
    dougong_height_ratio NUMERIC(5,3) NOT NULL,     -- 铺作高 / 檐柱高 (e.g. 唐 0.500, 宋 0.330, 清 0.160)
    eave_overhang_m NUMERIC(4,2) NOT NULL,          -- 檐出水平悬挑米数 (e.g. 佛光寺 3.96m -> 清官式 1.85m)
    roof_pitch_ratio NUMERIC(4,3) NOT NULL,         -- 总举高 / 前后橑檐跨度 (e.g. 唐 0.210, 宋 0.285, 清 0.375)
    roof_curve_algorithm VARCHAR(64) NOT NULL,      -- STRAIGHT_FOLD | EARLY_JUZHE | SONG_JUZHE | QING_JUJIA | MODERN_TRANSLATION
    roof_curve_weights JSONB NOT NULL,              -- 四步椽高度归一化插值权重 [eave..ridge]
    column_lean_permille NUMERIC(4,1) NOT NULL,     -- 外檐柱侧脚千分比 (‰)
    corner_rise_mm INT NOT NULL,                    -- 角柱生起毫米数
    intercolumnar_sets INT NOT NULL,                -- 每间补间铺作/平身科朵数
    beam_system VARCHAR(96) NOT NULL,               -- 平梁大叉手 / 月梁乳栿 / 瓜柱肥梁 等
    posture_label VARCHAR(64) NOT NULL,
    eye_height_m NUMERIC(4,2) NOT NULL,             -- 室内典型坐姿视高 (m)
    window_sill_m NUMERIC(4,2) NOT NULL,            -- 对应窗槛墙高度 (m)
    window_style VARCHAR(64) NOT NULL,
    tectonic_summary TEXT NOT NULL
);

INSERT INTO arch_era_tectonic (
    era_code, era_name, period_span, sort_order, modular_system, representative_monument, classic_treatise,
    dougong_height_ratio, eave_overhang_m, roof_pitch_ratio, roof_curve_algorithm, roof_curve_weights,
    column_lean_permille, corner_rise_mm, intercolumnar_sets, beam_system,
    posture_label, eye_height_m, window_sill_m, window_style, tectonic_summary
) VALUES
(
    'qinhan', '先秦两汉 · 高台土木', '前 221 — 公元 220', 1,
    '经验礼制比例（《考工记》堂崇三尺/九尺）',
    '汉长安未央宫前殿遗址 · 雅安高颐石阙',
    '《周礼·冬官考工记·匠人》',
    0.280, 2.75, 0.195, 'STRAIGHT_FOLD', '[0.00, 0.24, 0.49, 0.74, 1.00]'::jsonb,
    6.0, 40, 1, '夯土高台承托 · 抬梁穿斗并存 · 一斗二升/三升',
    '席地跽坐（跪坐）', 0.55, 0.28, '低槛卧棂窗 / 疏直棂窗',
    '以夯土崇台为骨、深广直坡四阿顶护壁；柱头初施一斗三升托挑深檐。因古人席地跽坐，视线距地仅约五十五厘米，故窗槛贴近地面，凭几、食案与蒲筵共同构成低矮而开阔的礼制空间。'
),
(
    'tang', '魏晋隋唐 · 豪劲大木', '220 — 907', 2,
    '材分模数雏形（按构件断面定等第）',
    '山西五台山佛光寺东大殿（大中十一年 · 857）',
    '《唐令·营缮令》及敦煌经变建筑图样',
    0.500, 3.96, 0.210, 'EARLY_JUZHE', '[0.00, 0.19, 0.42, 0.69, 1.00]'::jsonb,
    10.0, 110, 1, '金厢斗底槽 · 月梁明栿 · 平梁承人字大叉手（无蜀柱）',
    '盘坐与胡床垂足并行', 0.78, 0.56, '板门配朱漆三棱破子直棂窗',
    '中国木构力学理性的巅峰：佛光寺东大殿柱高约五米，柱头七铺作双抄双下昂竟高达柱身之半（50%），真结构悬挑出近四米深檐；外檐柱侧脚内倾达千分之十、四角生起昂扬，平梁之上仅凭一对人字“大叉手”直抵脊槫，尽显雄浑豪劲之气。'
),
(
    'song', '五代两宋 · 法式醇和', '907 — 1279', 3,
    '八等材分制（1材=15分°，广10分°；1栔=6分°）',
    '太原晋祠圣母殿（1023）· 宋画复原南昌滕王阁',
    '北宋李诫《营造法式》（崇宁二年 · 1103）',
    0.330, 2.95, 0.275, 'SONG_JUZHE', '[0.00, 0.16, 0.37, 0.64, 1.00]'::jsonb,
    8.0, 90, 2, '厅堂混合梁架 · 大胆减柱造/移柱造 · 柔和月梁驼峰',
    '垂足高坐全面定型', 1.15, 0.84, '可拆卸四抹格子门 · 上支摘窗',
    '李诫《营造法式》确立“以材为祖”的严密模数体系；屋顶依“自上而下”举折之制（按 1/10、1/20、1/40 逐缝折屋）生成轻灵反宇凹曲，既利排雨又不夺檐下天光。随高桌高椅定型，人眼视高升至一米一五，支摘窗与敞厅隔扇应运而生。'
),
(
    'mingqing', '元明清 · 官式斗口与江右烫样', '1271 — 1911', 4,
    '十一等斗口制（头等斗口六寸）· 永修样式雷烫样百一比例尺',
    '北京故宫太和殿 · 江西流坑宗祠 · 苏州网师园殿春簃',
    '清工部《工程做法则例》（1734）·《样式雷图档》·《园冶》',
    0.160, 1.85, 0.375, 'QING_JUJIA', '[0.00, 0.14, 0.33, 0.60, 1.00]'::jsonb,
    0.0, 0, 5, '官式瓜柱叠梁肥梁胖柱 · 民间苏派扁作/赣派桐油冬瓜梁',
    '端严垂足高坐与园林雅集', 1.15, 0.88, '冰裂纹/海棠漏窗 · 广作五彩满洲窗',
    '官式大木转向“自下而上”五举、七举、九举累加，屋面高耸威严，斗拱缩至柱高六分之一而密列成装饰檐带，侧脚生起消隐；与此同时，江西永修“样式雷”世家以寸木宣纸创制可层层揭顶之立体“烫样”，江南与江右民居则在天井、漏窗与硬木榫卯中臻于化境。'
),
(
    'modern', '近现代与当代 · 江右新居转译', '1920s — 至今', 5,
    '现代 300mm 建筑模数 × 传统材分比例数字化重构',
    '梁思成营造学社测绘 · 贝聿铭苏州博物馆 · 当代东方微缩雅居',
    '梁思成《中国建筑史》· 陈从周《说园》·《栖居华章》数字图谱',
    0.220, 2.20, 0.245, 'MODERN_TRANSLATION', '[0.00, 0.21, 0.44, 0.70, 1.00]'::jsonb,
    2.0, 20, 2, '现代剪力墙自由平面 + 室内钢木轩顶/隔景洞门重构',
    '当代人体工学舒展低坐', 1.02, 0.65, '双层断桥隔热内嵌苏式/赣派花窗格心',
    '剥离混凝土盒子千篇一律的苍白：在当代 80–140㎡ 城市居室中，承袭江西“样式雷”立体剖解思维，以半透博古月洞、内退阳台竹石微天井与花窗日影，将千年“堂—斋—轩—院”的呼吸节律重新织入日常烟火。'
)
ON CONFLICT (era_code) DO UPDATE SET
    era_name = EXCLUDED.era_name,
    period_span = EXCLUDED.period_span,
    sort_order = EXCLUDED.sort_order,
    modular_system = EXCLUDED.modular_system,
    representative_monument = EXCLUDED.representative_monument,
    classic_treatise = EXCLUDED.classic_treatise,
    dougong_height_ratio = EXCLUDED.dougong_height_ratio,
    eave_overhang_m = EXCLUDED.eave_overhang_m,
    roof_pitch_ratio = EXCLUDED.roof_pitch_ratio,
    roof_curve_algorithm = EXCLUDED.roof_curve_algorithm,
    roof_curve_weights = EXCLUDED.roof_curve_weights,
    column_lean_permille = EXCLUDED.column_lean_permille,
    corner_rise_mm = EXCLUDED.corner_rise_mm,
    intercolumnar_sets = EXCLUDED.intercolumnar_sets,
    beam_system = EXCLUDED.beam_system,
    posture_label = EXCLUDED.posture_label,
    eye_height_m = EXCLUDED.eye_height_m,
    window_sill_m = EXCLUDED.window_sill_m,
    window_style = EXCLUDED.window_style,
    tectonic_summary = EXCLUDED.tectonic_summary;

-- ----------------------------------------------------------------------------
-- 2. 横向地域：江右双绝C位领衔 · 九大传统民居微气候与构造物理表 (arch_vernacular_region)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS arch_vernacular_region (
    region_code VARCHAR(32) PRIMARY KEY,
    name VARCHAR(64) NOT NULL,
    subtitle VARCHAR(96) NOT NULL,
    province VARCHAR(32) NOT NULL,
    latitude NUMERIC(5,2) NOT NULL,                 -- 北纬 °N（用于后端精确解算冬夏正午真太阳高度角）
    longitude NUMERIC(6,2) NOT NULL,                -- 东经 °E
    annual_rainfall_mm INT NOT NULL,                -- 年均降水量 (mm)
    summer_winter_delta_c NUMERIC(4,1) NOT NULL,    -- 冬夏月均温差 (℃)
    courtyard_dh_ratio NUMERIC(4,2) NOT NULL,       -- 院落/天井进深与檐高比 D/H
    roof_slope_deg NUMERIC(4,1) NOT NULL,           -- 屋面平均倾角 (°)
    wall_thickness_cm INT NOT NULL,                 -- 外围护墙典型厚度 (cm)
    thermal_inertia_index NUMERIC(4,2) NOT NULL,    -- 热惰性指标 D (无量纲 1.0~8.5)
    eave_overhang_m NUMERIC(4,2) NOT NULL,          -- 典型挑檐米数
    structure_type VARCHAR(96) NOT NULL,
    wall_material VARCHAR(96) NOT NULL,
    physics_mode VARCHAR(40) NOT NULL,              -- STACK_SKYWELL | NINE_WELLS_MATRIX | SOLAR_COURTYARD | THERMAL_VAULT | WATER_PAVILION | VENTURI_ALLEY | EARTHEN_RING | CHUANDOU_POROUS
    is_jiangxi_featured BOOLEAN NOT NULL DEFAULT FALSE,
    sort_order INT NOT NULL,
    accent_hex VARCHAR(16) NOT NULL,
    linked_artifact_code VARCHAR(64),
    climate_wisdom TEXT NOT NULL,
    jiangxi_cultural_link TEXT NOT NULL
);

INSERT INTO arch_vernacular_region (
    region_code, name, subtitle, province, latitude, longitude,
    annual_rainfall_mm, summer_winter_delta_c, courtyard_dh_ratio, roof_slope_deg,
    wall_thickness_cm, thermal_inertia_index, eave_overhang_m,
    structure_type, wall_material, physics_mode, is_jiangxi_featured, sort_order,
    accent_hex, linked_artifact_code, climate_wisdom, jiangxi_cultural_link
) VALUES
(
    'gan_central',
    '赣派 · 江右红石天井堂屋',
    '抚州流坑 / 南昌安义 / 吉安渼陂 · 样式雷桑梓母体',
    '江西（赣中赣北）', 27.95, 115.89,
    1720, 23.8, 0.42, 29.5,
    36, 3.85, 1.35,
    '穿斗夹抬梁 · 梭柱配桐油硕大冬瓜梁',
    '素面水磨青砖高耸望火墙 + 丹霞红砂石包角门框',
    'STACK_SKYWELL', TRUE, 1,
    '#C85A48', 'arch_ganpai_skywell',
    '针对江西盆地“夏酷暑逾 40℃、春梅雨倾盆”痛点：以高耸素面青砖望火墙遮蔽西晒并阻断火势，极窄深天井（D/H≈0.42）下部阴凉蓄水、顶部日照升温，触发强烈垂直热压“拔风烟囱效应”，配合红砂石“龙虎暗沟”瞬时排净暴雨并蒸发吸热。',
    '江右建筑集理学礼序与实用物理于大成：门框柱础取自赣抚丹霞红石，梁架施圆浑桐油冬瓜梁；更孕育出执掌清代皇家营造两百年的江西永修“样式雷”世家，其可层层拆解的“立体烫样”正是本平台三维解构之鼻祖。'
),
(
    'gan_hakka',
    '赣南 · 九井十八厅方形围屋',
    '赣州龙南关西新围 / 燕翼围 · 东方古罗马砖石城堡',
    '江西（赣南虔州）', 24.91, 114.79,
    1620, 19.5, 0.52, 27.0,
    135, 6.90, 1.45,
    '外圈三合土青砖四角炮楼 + 内圈双层穿斗走马廊 + 中轴宗祠抬梁',
    '糯米红糖蛋清三合土夯墙外包青砖、麻石花岗岩勒脚',
    'NINE_WELLS_MATRIX', TRUE, 2,
    '#D4AE6A', 'arch_hakka_weiwu',
    '区别于闽西圆形土楼，赣南围屋以外厚达 1.35 米的防御高墙与四角炮楼御敌隔热，内部独创 3×3 棋盘式“九井十八厅”——九口采光水井随太阳方位变化产生微气压差，在百间深宅内部形成纵横交错的全天候穿堂风网与自流消防暗渠。',
    '关西新围集“家、祠、堡”于一体：中轴设下厅、叙伦堂、享堂三进宗祠，两侧十八厅对称铺展，将中原士族礼制与赣南山地防御、湿热微气候调节推向极致。'
),
(
    'su_garden',
    '苏派 · 江南水乡与文人园林',
    '苏州香山帮 · 拙政园 / 网师园敞厅借景',
    '江苏 / 浙江', 31.30, 120.62,
    1150, 24.2, 1.75, 26.5,
    24, 2.60, 1.55,
    '香山帮扁作抬梁 + 穿斗空透轩馆',
    '青砖空斗粉白墙（中空空气层隔热防潮）',
    'WATER_PAVILION', FALSE, 3,
    '#8FAEA8', 'arch_pavilion_section',
    '梅雨湿闷而河网密布：夏季卸下四面落地长窗化为穿堂敞厅，东南季风掠过理水池面蒸发吸热后贯通全堂；“嫩戗发戗”高翘翼角既排泄江南绵雨，又将柔和天光反射入深远梁架。',
    '与赣北景德镇、婺源水路相通，苏式冰裂纹、海棠纹漏窗“巧于因借”之法则，直接启发当代小户型以隔断洞门拓展视觉景深。'
),
(
    'hui_skywell',
    '徽派 · 皖南粉墙马头墙民居',
    '古徽州宏村 / 西递 · 四水归堂聚族山居',
    '安徽（皖南）', 29.99, 117.98,
    1660, 23.5, 0.45, 30.0,
    34, 3.60, 1.25,
    '穿斗木构楼居 + 堂屋冬瓜梁雀替',
    '白灰粉刷空斗封火墙（五岳朝天阶梯马头墙）',
    'STACK_SKYWELL', FALSE, 4,
    '#DCD5C7', 'arch_huizhou_skywell',
    '皖南群山峡谷地狭人稠：高墙闭窗隔绝山谷暑热，深窄天井拔风排湿，四面屋檐雨水汇入堂前石池“四水归堂”，兼具防火蓄水与微气候恒湿之效。',
    '徽饶古道连接皖南与江西婺源、浮梁，徽派粉墙黛瓦与赣派素砖红石互为姊妹，同属东南天井水院谱系双璧。'
),
(
    'jing_siheyuan',
    '京派 · 华北官式规整四合院',
    '北京皇城内城 · 坎宅巽门与一殿一卷垂花门',
    '北京 / 华北', 39.90, 116.40,
    580, 30.6, 2.85, 28.0,
    49, 5.40, 1.40,
    '官式抬梁大木架 + 硬山厚灰瓦顶',
    '三七至五零厚砌磨砖对缝青砖墙（北墙不开窗）',
    'SOLAR_COURTYARD', FALSE, 5,
    '#B2352B', 'arch_siheyuan_chuihua',
    '高纬度严寒多西北风沙：宽阔庭院（D/H≈2.85）精确确保冬至正午 26.6° 低角度阳光越过南房正脊照亮北房满堂；夏至 73.5° 烈日则被前出廊檐口严密遮挡；五十厘米厚砖墙高效蓄热保温。',
    '清代京城皇家宫苑与王府规制，正是由籍贯江西永修的“样式雷”家族八代掌案主持设计与烫样呈览。'
),
(
    'jin_vault',
    '晋派 · 黄土高原砖券窑院',
    '晋中平遥乔家 / 王家大院 · 窑顶筑屋单坡聚水',
    '山西 / 陕北', 37.20, 112.18,
    425, 29.2, 0.95, 22.0,
    180, 8.20, 0.95,
    '砖石筒拱窑洞承重 + 二层木构明楼叠合',
    '1.5–2.5 米厚黄土覆层外包青砖高耸堡墙',
    'THERMAL_VAULT', FALSE, 6,
    '#C69755', NULL,
    '温带大陆性气候昼夜与冬夏温差悬殊：巨厚黄土与砖石拱券拥有极高热惰性（D>8.0），将盛夏正午热浪延迟 8–10 小时衰减，实现零能耗“冬暖夏凉”；厢房单坡瓦顶悉数向院内排水以惜甘霖。',
    '晋商大院与江右商帮会馆（万寿宫）南北呼应，展现北方重蓄热御寒、南方重拔风排湿的鲜明物理对照。'
),
(
    'lingnan_alley',
    '岭南 · 广府梳式冷巷镬耳屋',
    '广州西关大屋 / 佛山祖庙 · 趟栊门配五彩满洲窗',
    '广东（珠三角）', 23.13, 113.26,
    1820, 15.2, 0.62, 25.0,
    28, 3.10, 1.30,
    '硬山搁檩铁梨硬木架 + 麻石防涝高勒脚',
    '青砖石脚墙 / 蚝壳墙 + 弧形官帽镬耳封火山墙',
    'VENTURI_ALLEY', FALSE, 7,
    '#5E9E8B', 'win_guang_manzhou',
    '北回归线长夏无冬、台风骤雨频仍：纵深狭窄遮阴“冷巷”触发流体力学伯努利狭管效应，海风入巷流速倍增、静压骤降，强力抽走两侧厅堂暑气（实测降温 3–5℃）；五彩套色满洲窗柔和过滤亚热带刺眼眩光。',
    '大庾岭梅关古道自古贯通江西赣州与广东南雄，广作满洲琉璃与赣南客家营造在南岭走廊深度交融。'
),
(
    'min_tulou',
    '闽客 · 生土夯筑防御圆形土楼',
    '福建永定振成楼 / 承启楼 · 向心环院聚族巨堡',
    '福建（闽西闽南）', 24.72, 116.98,
    1710, 18.4, 1.15, 27.5,
    165, 7.60, 2.05,
    '外环巨厚生土承重墙 + 内环四层穿斗木构通廊',
    '1.6 米红壤杉木枝条夯土墙 + 鹅卵石大放脚',
    'EARTHEN_RING', FALSE, 8,
    '#B87A4B', NULL,
    '闽西群山多雨多雾：外环一二层不开窗储粮御敌、三四层住人避开地表湿瘴；逾两米深挑大圆屋檐护住生土墙免受台风暴雨冲刷，圆形向心中庭形成温和环流微气候。',
    '闽西圆楼与赣南方形“九井十八厅”围屋同源异构，共同构成客家民系迁徙史上的土木双星。'
),
(
    'chuan_chuandou',
    '川西黔桂 · 穿斗竹泥与干栏吊脚楼',
    '成都川西林盘 / 黔东南苗侗山地吊脚楼',
    '四川 / 贵州', 30.65, 104.06,
    1320, 20.1, 1.50, 31.0,
    12, 1.45, 1.85,
    '纯穿斗式密柱贯通穿枋木构 + 山地底层干栏架空',
    '竹篾编织夹泥抹白薄墙（轻质呼吸墙）',
    'CHUANDOU_POROUS', FALSE, 9,
    '#7D9B76', NULL,
    '盆地静风高湿多秋雨、山地频发地震：密柱穿枋形成高冗余柔性木构网，地震时榫卯摩擦耗能“墙倒屋不塌”；竹编夹泥薄墙几乎不蓄热，入夜迅速散热透气；干栏架空彻底隔绝林间湿气与虫蛇。',
    '湖广填四川与江西填湖广历史渊源深厚，川西穿斗木作与江右穿斗构造一脉相承而因盆地气候更趋轻盈通透。'
)
ON CONFLICT (region_code) DO UPDATE SET
    name = EXCLUDED.name,
    subtitle = EXCLUDED.subtitle,
    province = EXCLUDED.province,
    latitude = EXCLUDED.latitude,
    longitude = EXCLUDED.longitude,
    annual_rainfall_mm = EXCLUDED.annual_rainfall_mm,
    summer_winter_delta_c = EXCLUDED.summer_winter_delta_c,
    courtyard_dh_ratio = EXCLUDED.courtyard_dh_ratio,
    roof_slope_deg = EXCLUDED.roof_slope_deg,
    wall_thickness_cm = EXCLUDED.wall_thickness_cm,
    thermal_inertia_index = EXCLUDED.thermal_inertia_index,
    eave_overhang_m = EXCLUDED.eave_overhang_m,
    structure_type = EXCLUDED.structure_type,
    wall_material = EXCLUDED.wall_material,
    physics_mode = EXCLUDED.physics_mode,
    is_jiangxi_featured = EXCLUDED.is_jiangxi_featured,
    sort_order = EXCLUDED.sort_order,
    accent_hex = EXCLUDED.accent_hex,
    linked_artifact_code = EXCLUDED.linked_artifact_code,
    climate_wisdom = EXCLUDED.climate_wisdom,
    jiangxi_cultural_link = EXCLUDED.jiangxi_cultural_link;

-- ----------------------------------------------------------------------------
-- 3. 新增 2 套江西传世古建五层可拆解 3D 烫样资产（cultural_artifact 64 -> 66 件）
-- ----------------------------------------------------------------------------
INSERT INTO cultural_artifact (
    code, name, category, era, school, glb_url, bbox_json,
    mountable_wall, puzzle_locked, summary, craft_detail, tts_monologue,
    mortise_parts_json, tags, use_count
) VALUES
(
    'arch_ganpai_skywell',
    '赣派流坑“红石门框·叠涩望火墙”天井堂屋五层剖面',
    'ARCH_SECTION',
    '明清',
    '江右赣派',
    '/models/arch_ganpai_skywell.glb',
    '[2.80, 3.18, 2.86]'::jsonb,
    FALSE,
    FALSE,
    '取法江西抚州乐安“千古第一村”流坑与南昌安义古村形制：以丹霞红砂石雕筑八字凹肚门框与龙虎暗沟明塘，外立素面青砖高翘叠涩望火墙，内架桐油本色浑圆冬瓜梁，尽显江右理学世家敦厚苍劲之风骨。',
    '五层立体烫样剖解：① 丹霞红石阶基与“四水归堂”龙虎暗沟蓄水明塘；② 江右梭柱穿斗柱网、八字凹肚红砂石大门框与太师壁隔扇；③ 赣派标志性桐油硕大“冬瓜梁”与二层走马美人靠暗楼；④ 素面水磨青砖配红石包角之三叠翘角望火墙；⑤ 四向内倾小青瓦滴水屋面。',
    '我是来自江西抚河畔流坑古村的赣派天井堂屋。匠人未给我涂抹江南脂粉，而是让素面水磨青砖与铁红温润的丹霞红砂石坦诚相见。盛夏酷暑时，我窄深的天井化作拔风烟囱抽走堂内湿热；暴雨倾盆时，四面檐水顺滴水椽汇入红石明塘，循龙虎暗沟静静流淌。三百年前，从江西永修走出的样式雷世家，正是带着故乡这般精密的木石章法，以寸木宣纸造出惊艳紫禁城的立体烫样。',
    '[
      {"id":"YZ_Gan_01_RedstonePool","name":"① 丹霞红石阶基与龙虎暗沟天井池","order":1,"delta":[0,-0.32,0],"badge":"江右基盘 · 红石理水","desc":"采赣中丹霞红砂岩雕琢抱鼓石、覆盆柱础与天井明塘栏石；池底暗通“左青龙右白虎”排水石渠，暴雨不涝而晴日蓄水调湿。"},
      {"id":"YZ_Gan_02_HallColumns","name":"② 梭柱穿斗柱网与凹肚红石大门楼","order":2,"delta":[0,-0.05,0],"badge":"理学门庭 · 凹肚门罩","desc":"正面内凹成“八字凹肚门楼”避雨纳气，红砂石整石门框嵌描金家风匾；堂内立收分梭柱与太师壁隔扇，严谨中见疏朗。"},
      {"id":"YZ_Gan_03_MelonBeams","name":"③ 桐油硕大冬瓜梁与走马美人靠暗楼","order":3,"delta":[0,0.26,0],"badge":"江右大木 · 冬瓜浑梁","desc":"赣派大木不尚繁丽彩画，唯取上等杉木斫出饱满微拱之“冬瓜梁”，仅髹清亮桐油显露木纹本色，二层环设走马暗楼俯瞰天井。"},
      {"id":"YZ_Gan_04_WanghuoWall","name":"④ 素面青砖红石包角翘角望火墙","order":4,"delta":[0,0.58,0],"badge":"封火天际 · 鹊尾高翘","desc":"山墙不抹白灰，直露青黛水磨砖肌理并以红砂石交错包角；顶部叠涩三层高昂鹊尾“望火尖”，隔断毗连村落火势并导引穿堂山风。"},
      {"id":"YZ_Gan_05_InwardRoof","name":"⑤ 四水归堂内倾小青瓦滴水屋面","order":5,"delta":[0,0.90,0],"badge":"天人合一 · 四水归堂","desc":"四坡小青瓦悉数向中央天井内倾，檐口探出齐整杉木滴水椽，令四方天光云影与甘霖共聚一堂。"}
    ]'::jsonb,
    '["江西特色","赣派民居","丹霞红石","样式雷源流","五层可拆解"]'::jsonb,
    356
),
(
    'arch_hakka_weiwu',
    '赣南关西新围“四角炮楼·九井十八厅”方形围屋五层烫样',
    'ARCH_SECTION',
    '明清',
    '江右客家',
    '/models/arch_hakka_weiwu.glb',
    '[3.10, 2.88, 3.10]'::jsonb,
    FALSE,
    FALSE,
    '原型取自江西赣州龙南“东方古罗马城堡”关西新围：外筑红糖糯米三合土巨墙与四角高耸炮楼，内藏 3×3 棋盘式“九井十八厅”百间院落与三进宗祠，是客家建筑集家、祠、堡与微气候科学于一体的巅峰巨制。',
    '五层立体烫样剖解：① 花岗岩勒脚与 3×3 棋盘“九井”采光理水石池；② 糯米红糖三合土防御外堡墙、三重铁皮红石大门与四角射击孔炮楼；③ 内圈双层穿斗环通“走马楼”回廊；④ 核心中轴三进宗祠（下厅—叙伦堂—享堂）与十八厅梁架；⑤ 外环防御青瓦坡顶与四角攒尖炮楼顶。',
    '我是屹立于江西赣南群山间的方形客家围屋关西新围。世人多识闽西圆土楼，却少见我这般外方内整、气吞山河的“九井十八厅”巨堡。先民以黄泥、石灰调和糯米红糖夯筑起逾米厚的铁壁，于四角高筑炮楼守望相助；步入围内，九口红石天井如棋局星罗，将天光与清风送入十八座厅堂与百间房舍，中轴叙伦堂香火绵延百年，护佑着客行千里的家国情怀。',
    '[
      {"id":"YZ_Wei_01_NineWellsBase","name":"① 花岗岩防潮基台与棋盘“九井”水系","order":1,"delta":[0,-0.32,0],"badge":"九宫水院 · 暗渠贯通","desc":"麻石大放脚隔绝山地潮气，3×3 棋盘排布九口红石镶边天井，井井地下暗渠相通，兼顾全围采光、拔风降温与战时消防蓄水。"},
      {"id":"YZ_Wei_02_CornerBastions","name":"② 三合土青砖外堡墙与四角瞭望炮楼","order":2,"delta":[0,-0.04,0],"badge":"铁壁铜墙 · 四角炮楼","desc":"以黄泥、石灰掺糯米浆红糖夯筑厚重外墙，正面设红石三重铁皮千斤闸门，四角凸出高耸炮楼并开斜向射击狭孔，固若金汤。"},
      {"id":"YZ_Wei_03_InnerGalleries","name":"③ 内圈双层穿斗环通“走马楼”回廊","order":3,"delta":[0,0.25,0],"badge":"百间环廊 · 晴雨无阻","desc":"沿围墙内侧架设双层穿斗木构“走马通廊”，串联百余间族人居室，梅雨酷暑皆可循廊通行全围而不濡衣履。"},
      {"id":"YZ_Wei_04_CentralHalls","name":"④ 中轴三进“叙伦堂”宗祠与十八厅木构","order":4,"delta":[0,0.56,0],"badge":"家祠合一 · 十八厅序","desc":"围屋正中严守中原宗法轴线，依次递进下厅、中厅“叙伦堂”与上厅享堂，左右横纵对称铺开十八座公共厅堂，尊卑井然。"},
      {"id":"YZ_Wei_05_FortressRoof","name":"⑤ 方形环合青瓦大屋面与四角攒尖顶","order":5,"delta":[0,0.88,0],"badge":"城垣冠冕 · 九井漏天","desc":"外圈环合青瓦坡顶与四角炮楼攒尖重檐遥相呼应，中央精准留出九道漏天采光井口，成就刚柔并济的江右建筑奇迹。"}
    ]'::jsonb,
    '["江西特色","赣南围屋","九井十八厅","关西新围","五层可拆解"]'::jsonb,
    328
)
ON CONFLICT (code) DO UPDATE SET
    name = EXCLUDED.name,
    category = EXCLUDED.category,
    era = EXCLUDED.era,
    school = EXCLUDED.school,
    glb_url = EXCLUDED.glb_url,
    bbox_json = EXCLUDED.bbox_json,
    mountable_wall = EXCLUDED.mountable_wall,
    puzzle_locked = EXCLUDED.puzzle_locked,
    summary = EXCLUDED.summary,
    craft_detail = EXCLUDED.craft_detail,
    tts_monologue = EXCLUDED.tts_monologue,
    mortise_parts_json = EXCLUDED.mortise_parts_json,
    tags = EXCLUDED.tags,
    use_count = EXCLUDED.use_count;

-- ----------------------------------------------------------------------------
-- 4. 新增第 9 座江右主题社区样板岛 & 2 个江西非遗地理产区星标
-- ----------------------------------------------------------------------------
INSERT INTO user_island (
    id, user_id, author_name, title, subtitle, mode, palette_code, solar_term, solar_hour, area_sqm,
    forked_from_id, scene_json, story_note, audit_status, like_count, fork_count
) VALUES (
    9, 2, '江右筑客·庐陵生',
    '23㎡ 庐陵竹影红石书院斋（致敬永修样式雷）',
    '取意白鹿洞书院讲学清风与流坑天井竹影，于现代书房安放千年江右文脉',
    'FLOORPLAN_CUSTOM', 'songyan', '谷雨', 15.80, 23.0,
    NULL,
    '{
      "walls": [[-2.5, -2.3], [-2.5, 2.3], [2.5, 2.3], [2.5, -2.3]],
      "openings": [
        {"wallIndex": 0, "offset": 0.50, "width": 1.92, "type": "win_song_lattice"},
        {"wallIndex": 2, "offset": 0.72, "width": 0.95, "type": "door_open"}
      ],
      "palette": "songyan",
      "solarTerm": "谷雨",
      "solarHour": 15.8,
      "items": [
        {"uid": "jx_1", "code": "song_pingtouan", "x": -0.45, "z": -0.15, "rotY": 0},
        {"uid": "jx_2", "code": "ming_official_hat_chair", "x": -0.45, "z": -0.96, "rotY": 0},
        {"uid": "jx_3", "code": "mortise_luban_lock", "x": -0.15, "z": -0.12, "rotY": 24},
        {"uid": "jx_4", "code": "song_tea_whisk_set", "x": -0.78, "z": -0.14, "rotY": -10},
        {"uid": "jx_5", "code": "ming_painting_cabinet", "x": -1.75, "z": 1.55, "rotY": 0},
        {"uid": "jx_6", "code": "song_guqin_table", "x": 1.15, "z": 1.10, "rotY": -28},
        {"uid": "jx_7", "code": "screen_silk", "x": 1.48, "z": -0.62, "rotY": -35},
        {"uid": "jx_8", "code": "plant_bamboo_trough", "x": -1.92, "z": -1.45, "rotY": 90},
        {"uid": "jx_9", "code": "wall_landscape_scroll", "x": -0.35, "z": 2.22, "rotY": 0},
        {"uid": "jx_10", "code": "lantern_bamboo", "x": 1.85, "z": 1.68, "rotY": 0}
      ]
    }'::jsonb,
    '故乡在赣江之畔，素爱流坑古村青砖红石的沉静与白鹿洞书院枕流听竹的清朗。遂以松烟丹砂设色，西壁嵌宋式支摘直棂窗引谷雨斜阳，案头置鲁班暗榫与建盏茶席，门前设素屏障景，以此方寸书斋遥敬永修样式雷先贤。',
    'PUBLISHED', 389, 112
)
ON CONFLICT (id) DO UPDATE SET
    title = EXCLUDED.title,
    subtitle = EXCLUDED.subtitle,
    palette_code = EXCLUDED.palette_code,
    solar_term = EXCLUDED.solar_term,
    solar_hour = EXCLUDED.solar_hour,
    area_sqm = EXCLUDED.area_sqm,
    scene_json = EXCLUDED.scene_json,
    story_note = EXCLUDED.story_note,
    like_count = EXCLUDED.like_count,
    fork_count = EXCLUDED.fork_count;

SELECT setval(pg_get_serial_sequence('user_island', 'id'), GREATEST((SELECT max(id) FROM user_island), 9));

INSERT INTO regional_school_stat (
    id, region_name, province, lng, lat, school_name, heritage_count, representative_craft, feature_desc
) VALUES
(
    9, '抚州流坑 · 永修', '江西', 115.8900, 27.9500,
    '江右赣派营造与永修样式雷烫样', 298,
    '丹霞红石门框 · 桐油冬瓜梁 · 清宫立体烫样',
    '素面水磨青砖高耸望火墙配赣抚铁红砂石包角，孕育执掌清代皇家古建两百年的永修雷氏“样式雷”立体烫样绝技。'
),
(
    10, '赣州龙南 · 虔南区', '江西', 114.7900, 24.9100,
    '赣南九井十八厅客家围屋', 226,
    '糯米三合土夯墙 · 四角炮楼 · 九井十八厅',
    '以关西新围、燕翼围为代表，外筑三合土青砖炮楼防御巨堡，内藏棋盘式九井采光拔风与中轴三进宗祠。'
)
ON CONFLICT (id) DO UPDATE SET
    region_name = EXCLUDED.region_name,
    province = EXCLUDED.province,
    lng = EXCLUDED.lng,
    lat = EXCLUDED.lat,
    school_name = EXCLUDED.school_name,
    heritage_count = EXCLUDED.heritage_count,
    representative_craft = EXCLUDED.representative_craft,
    feature_desc = EXCLUDED.feature_desc;

SELECT setval(pg_get_serial_sequence('regional_school_stat', 'id'), GREATEST((SELECT max(id) FROM regional_school_stat), 10));

-- ----------------------------------------------------------------------------
-- 5. 新增建筑史量化法式与江右营造古籍双层语料 (kb_document 23..28, parent 233..240, child 2065..2080)
-- ----------------------------------------------------------------------------
INSERT INTO kb_document (id, book_title, author_dynasty, chapter_name, domain_tag) VALUES
(23, '《营造法式》', '北宋 · 李诫', '卷五 · 大木作制度二 · 举折之制与侧脚生起', '断代大木法式'),
(24, '《清工部工程做法则例》', '清雍正 · 允礼等修', '卷一 · 大木斗口模数与五七九举架法', '断代大木法式'),
(25, '《中国建筑史·佛光寺与滕王阁考》', '近现代 · 梁思成', '唐宋大木演变标尺与宋画南昌滕王阁复原', '建筑史学考据'),
(26, '《样式雷图档·内务府烫样做法》', '清 · 江西永修雷氏世家', '寸木宣纸百一烫样与台基梁架层叠揭顶制', '江右营造绝学'),
(27, '《流坑董氏族谱·建宅营造记》', '明清 · 江右乐安舆志', '丹霞红石凹肚门、望火墙与四水龙虎暗沟', '江右赣派民居'),
(28, '《虔南厅志·赣南围屋与白鹿洞书院规制》', '宋至清 · 江右方志合编', '九井十八厅微气候与白鹿洞书院枕流讲堂', '江右书院与围屋')
ON CONFLICT (id) DO UPDATE SET
    book_title = EXCLUDED.book_title,
    author_dynasty = EXCLUDED.author_dynasty,
    chapter_name = EXCLUDED.chapter_name,
    domain_tag = EXCLUDED.domain_tag;

INSERT INTO kb_chunk_parent (id, doc_id, section_title, classical_text, vernacular_note, spatial_tags) VALUES
(
    233, 23, '卷五·举折之制（自上而下反宇凹曲）',
    '举屋之法，如殿阁楼台，先量前后橑檐方心相去远近，分为三分，自橑檐方背至脊槫背举起一分；厅堂则四分中举起一分。折屋之法，以举高尺丈，每尺折一寸，每架自上递减半折之。',
    '宋代大木屋顶采用“自上而下”的举折算法：先定正脊总举高（殿阁 1/3、厅堂 1/4），再逐缝按 1/10、1/20、1/40 向下微折，生成舒展柔美的反宇凹曲线，既加速排泄雨水，又避免深檐遮挡室内采光。',
    '["举折","营造法式","屋面曲线","采光","宋代建筑"]'::jsonb
),
(
    234, 23, '卷五·立柱侧脚与生起之制',
    '凡立柱，并令柱首微收向内：面阔方向每尺侧脚八厘，进深方向每尺侧脚一分。自当心间向两梢间，柱高逐间生起二寸至四寸，令檐口如翼微扬。',
    '唐宋木构不用铁钉刚性焊死，而是令外圈檐柱柱脚外撒、柱头微向心内倾（侧脚 8‰–10‰），借助屋顶千钧自重将梁柱榫卯越压越紧，地震时摇而不散；四角柱生起则消解了长檐直线的视觉下坠感。',
    '["侧脚","生起","抗震","榫卯力学","营造法式"]'::jsonb
),
(
    235, 24, '卷一·十一等斗口与自下而上举架法',
    '凡大式大木，以平身科坐斗口宽为一斗口，分十一等定全身柱径面阔。步架之举，檐步五举，飞椽三五举，二步七举，脊步九举，由檐及脊层累而峻。',
    '清代官式建筑以“斗口”取代宋“材分”，斗拱退化缩至柱高约六分之一；屋面改用“自下而上”五举（0.5）、七举（0.7）、九举（0.9）累加，屋顶变得高耸陡峻、庄严厚重，与唐宋舒展深檐形成鲜明时代对比。',
    '["斗口","举架","清式大木","工程做法则例","断代对比"]'::jsonb
),
(
    236, 25, '佛光寺七铺作大叉手与宋画南昌滕王阁复原',
    '五台山佛光寺东大殿柱头七铺作双抄双下昂，铺作高几逾柱高之半，檐出近四米，平梁上唯施人字大叉手而无蜀柱；至宋画《滕王阁图》，则见江右名楼十字歇山重檐、平座勾栏、明三暗七之精妙法式。',
    '梁思成先生揭示了唐代豪劲大斗拱（占柱高 50%）向宋代醇和楼阁（占柱高 33%）演进的关键证据；南昌滕王阁更展现了江西古代楼阁大木在十字抱厦、永定柱与临江借景上的登峰造极。',
    '["佛光寺","大叉手","滕王阁","梁思成","江西古建"]'::jsonb
),
(
    237, 26, '江西永修样式雷·立体烫样层叠剖解制',
    '凡呈览殿宇园庭，永修雷氏掌案必依尺幅或寸幅（1:100）裁楠木、高粱秸、宣纸，以微型烙铁熨烫瓦垄飞檐，自台基、柱网、梁枋、斗拱至藻井逐层活榫套合，揭顶即见内里陈设尺寸毫厘不爽。',
    '祖籍江西永修的“样式雷”家族执掌清廷皇家建筑设计两百余年，“一个样式雷，半部中国古建史”。其可层层揭顶查验梁架与家具方位的立体“烫样”，正是中国古代原生的 3D BIM 与《栖居华章》微缩剖解沙盘的精神母体。',
    '["样式雷","烫样","永修","江西文化","三维解构"]'::jsonb
),
(
    238, 27, '赣派流坑民居·丹霞红石、冬瓜梁与望火天井',
    '江右营宅，外砌素色水磨青砖高耸望火墙以绝火患，墙隅及八字凹肚门框皆琢抚吉丹霞红石；堂上架硕大杉木冬瓜梁，髹清桐油而不施丹青；堂前辟狭深天井，凿左青龙右白虎暗渠，四水归堂而暑气自拔。',
    '赣派建筑与徽派粉墙迥异：素面青砖配铁红砂石沉稳苍劲，窄深天井（D/H≈0.42）利用热压拔风烟囱效应解决江西夏季盆地酷热与梅雨潮湿，为现代住宅被动式通风遮阳提供了绝佳范本。',
    '["赣派建筑","流坑","丹霞红石","望火墙","四水归堂","冬瓜梁"]'::jsonb
),
(
    239, 28, '赣南关西新围·三合土炮楼与九井十八厅微气候',
    '虔南山深，客民聚族筑方形大围：外垣以黄土、石灰和糯米红糖浆夯筑逾四尺厚，四隅起高耸炮楼；围内纵横辟九口红石天井、十八座厅堂，中轴立叙伦宗祠，百室回廊相通，风自九井出入而酷暑生凉。',
    '赣南龙南关西新围展示了“防御堡垒与宜居微气候”的惊人统一：1.35 米三合土厚墙隔绝外部酷热，内部 3×3 九井矩阵形成多点联动气压差，令上百间深宅室室通明、穿堂风不绝。',
    '["赣南围屋","关西新围","九井十八厅","三合土","微气候"]'::jsonb
),
(
    240, 28, '庐山白鹿洞书院·枕流漱石与文人治学空间',
    '庐山五老峰下白鹿洞书院，依溪壑松竹营礼圣殿、明伦讲堂与斋舍；窗槛临涧，不筑崇垣以障山色，使学者静坐斋中，耳闻贯道溪潺湲，目接青松翠竹，心境澄明而格物致知。',
    '江西书院甲天下（白鹿洞、鹅湖、白鹭洲），其空间精髓在于“去浮华、亲泉石、正视听”：当代书斋设计亦可借一扇宋式直棂窗、一槽潇湘翠竹与一张平头素案，复现江右书院清朗笃实的读书气场。',
    '["白鹿洞书院","江右书院","书斋陈设","借景","江西文化"]'::jsonb
)
ON CONFLICT (id) DO UPDATE SET
    doc_id = EXCLUDED.doc_id,
    section_title = EXCLUDED.section_title,
    classical_text = EXCLUDED.classical_text,
    vernacular_note = EXCLUDED.vernacular_note,
    spatial_tags = EXCLUDED.spatial_tags;

INSERT INTO kb_chunk_child (id, parent_id, chunk_text, keywords, embedding) VALUES
(2065, 233, '《营造法式》举折之制：自上而下先定脊高（殿阁三分举一、厅堂四分举一），再按十分之一、二十分之一逐缝折屋，形成反宇凹曲面利排雨采光。', '营造法式 举折 反宇 凹曲 屋顶 厅堂 采光', ARRAY[0.05,0.38,0.10,0.05,0.05,0.08,0.12,0.78,0.38,0.08,0.04,0.18]::double precision[]),
(2066, 233, '宋代举折与清代举架对比：宋代自上而下柔和凹曲不挡檐下天光；现代顶层坡屋顶或书房轩顶设计可借鉴举折柔和曲率。', '举折 举架 宋代 清代 屋面坡度 轩顶 采光', ARRAY[0.05,0.42,0.18,0.06,0.05,0.10,0.15,0.68,0.35,0.08,0.05,0.38]::double precision[]),
(2067, 234, '立柱侧脚与生起：外檐柱向内微倾（面阔八厘、进深一分），角柱逐间生起升高，依靠屋顶重力锁紧榫卯实现柔性抗震。', '侧脚 生起 营造法式 抗震 檐柱 榫卯', ARRAY[0.04,0.12,0.10,0.08,0.04,0.06,0.14,0.88,0.18,0.06,0.04,0.20]::double precision[]),
(2068, 234, '唐宋建筑视觉与力学安定感：佛光寺与晋祠均具显著侧脚生起，家具腿足“侧脚收分”（如宋画案、明圈椅四腿外敧）正源于大木侧脚之制。', '侧脚 佛光寺 圈椅 平头案 大木下移 家具力学', ARRAY[0.05,0.10,0.32,0.34,0.05,0.06,0.12,0.76,0.10,0.05,0.04,0.28]::double precision[]),
(2069, 235, '清《工程做法则例》十一等斗口制与五举七举九举：自下而上逐架加陡，斗拱缩至柱高六分之一化作装饰带，屋顶高耸威严。', '斗口 举架 五举七举九举 工程做法则例 清代建筑 斗拱比例', ARRAY[0.06,0.15,0.08,0.08,0.06,0.12,0.10,0.86,0.22,0.06,0.04,0.18]::double precision[]),
(2070, 235, '唐宋明清大木演变标尺：斗拱占柱高由盛唐 50% 降至宋 33% 再缩至清 16%，出檐由近 4 米收短至 1.8 米，体现结构理性向程式装饰之转型。', '梁思成 斗拱比例 出檐 唐宋明清 建筑史 演变数据', ARRAY[0.05,0.18,0.10,0.10,0.06,0.10,0.12,0.85,0.25,0.06,0.04,0.22]::double precision[]),
(2071, 236, '五台山佛光寺东大殿与宋画南昌滕王阁：佛光寺七铺作双抄双下昂配人字大叉手；滕王阁十字歇山重檐平座勾栏展现江右名楼法式。', '佛光寺 七铺作 大叉手 南昌 滕王阁 江西古建 梁思成', ARRAY[0.06,0.24,0.08,0.06,0.08,0.12,0.12,0.82,0.20,0.16,0.04,0.22]::double precision[]),
(2072, 236, '从席地跪坐到垂足高坐：秦汉视高 0.55m 配低槛直棂窗，唐代过渡至 0.78m 破子窗，宋明垂足高坐视高 1.15m 催生高案高椅与支摘漏窗。', '跪坐 垂足高坐 视高 窗槛高度 起居演变 破子窗 支摘窗', ARRAY[0.08,0.44,0.38,0.46,0.08,0.08,0.18,0.42,0.22,0.06,0.06,0.36]::double precision[]),
(2073, 237, '江西永修样式雷立体烫样：清代皇家样式房雷氏八代掌案，以楠木宣纸按百一比例造可逐层揭顶之立体烫样，毫厘毕现梁架斗口与内檐陈设。', '江西 永修 样式雷 烫样 世界记忆遗产 立体模型 揭顶', ARRAY[0.08,0.18,0.22,0.16,0.18,0.14,0.18,0.74,0.16,0.12,0.06,0.44]::double precision[]),
(2074, 237, '样式雷精神的当代数字传承：从清宫纸木烫样到 WebGL 三维半剖微缩岛，让普通人在装修前直观揭顶审视采光、动线与榫卯结构。', '样式雷 微缩岛 半剖 DIY 户型 三维可视化 江西传承', ARRAY[0.12,0.26,0.28,0.22,0.12,0.16,0.32,0.52,0.24,0.12,0.08,0.56]::double precision[]),
(2075, 238, '江西赣派流坑民居营造特征：素面水磨青砖高耸望火墙、抚吉丹霞红砂石八字凹肚门框与柱础、桐油本色硕大冬瓜梁、窄天井四水归堂龙虎暗沟。', '江西 赣派建筑 流坑古村 安义 红砂石 红石 望火墙 冬瓜梁 天井', ARRAY[0.14,0.32,0.12,0.10,0.08,0.26,0.22,0.68,0.44,0.24,0.04,0.26]::double precision[]),
(2076, 238, '赣派天井热压拔风微气候智慧：D/H≈0.42 深窄天井下部蓄水阴凉、上部受热升腾，形成天然拔风烟囱抽排江南江右梅雨酷暑湿气。', '赣派 天井 热压拔风 烟囱效应 四水归堂 龙虎暗沟 气候适应', ARRAY[0.08,0.36,0.10,0.08,0.06,0.14,0.24,0.48,0.68,0.28,0.04,0.32]::double precision[]),
(2077, 239, '赣南客家围屋关西新围：糯米红糖三合土巨厚外墙配四角炮楼，内藏 3×3 棋盘式“九井十八厅”与中轴叙伦堂三进宗祠，集家祠堡于一体。', '江西 赣南围屋 关西新围 九井十八厅 三合土 炮楼 客家建筑', ARRAY[0.18,0.24,0.10,0.08,0.08,0.16,0.28,0.66,0.48,0.18,0.04,0.24]::double precision[]),
(2078, 239, '九井十八厅多井联动穿堂风：九口采光水井随日照角度产生局部温压差，令百间方形深宅内部形成纵横交织的自然通风网。', '九井十八厅 穿堂风 微气候 采光井 赣南 关西新围', ARRAY[0.08,0.38,0.10,0.06,0.06,0.10,0.30,0.46,0.66,0.22,0.04,0.30]::double precision[]),
(2079, 240, '江西庐山白鹿洞书院治学空间：依溪壑松竹筑明伦讲堂与书斋，低槛临涧借松风竹影入室，确立中国文人书斋“清朗素朴、格物致知”之典范。', '江西 庐山 白鹿洞书院 鹅湖书院 书斋 借景 竹影 格物', ARRAY[0.08,0.46,0.44,0.22,0.16,0.22,0.24,0.24,0.28,0.46,0.12,0.38]::double precision[]),
(2080, 240, '江右书院美学入驻现代书房：选用松烟丹砂沉静色调、宋式夹头榫画案、支摘直棂窗与青石菖蒲竹槽，在城市次卧重现白鹿洞清雅读书境。', '书房 DIY 江右书院 松烟 支摘窗 平头案 竹槽 当代转译', ARRAY[0.12,0.38,0.48,0.28,0.20,0.34,0.28,0.22,0.24,0.38,0.18,0.52]::double precision[])
ON CONFLICT (id) DO UPDATE SET
    parent_id = EXCLUDED.parent_id,
    chunk_text = EXCLUDED.chunk_text,
    keywords = EXCLUDED.keywords,
    embedding = EXCLUDED.embedding;

SELECT setval(pg_get_serial_sequence('kb_document', 'id'), GREATEST((SELECT max(id) FROM kb_document), 28));
SELECT setval(pg_get_serial_sequence('kb_chunk_parent', 'id'), GREATEST((SELECT max(id) FROM kb_chunk_parent), 240));
SELECT setval(pg_get_serial_sequence('kb_chunk_child', 'id'), GREATEST((SELECT max(id) FROM kb_chunk_child), 2080));

-- ----------------------------------------------------------------------------
-- 6. 扩充江右营造与断代建筑学知识图谱实体与关系边 (kg_entity / kg_relation / kg_chunk_entity)
-- ----------------------------------------------------------------------------
INSERT INTO kg_entity (entity_key, name, entity_type, era, description) VALUES
('school_jiangyou', '江右赣派营造', 'SCHOOL', '宋至明清', '以抚州流坑、吉安渼陂、南昌安义为代表的江西传统建筑流派，尚素面青砖望火墙、丹霞红石门框与桐油冬瓜梁。'),
('heritage_yangshilei', '江西永修样式雷与烫样', 'PRINCIPLE', '清代', '祖籍江西永修的雷氏八代皇家总建筑师世家，独创百一比例可层层揭顶之立体纸木“烫样”，入选联合国世界记忆名录。'),
('arch_ganpai_skywell', '赣派红石望火墙天井堂屋', 'ARTIFACT', '明清', '五层可拆解赣派民居标本：丹霞红砂石凹肚门框、龙虎暗沟天井、桐油冬瓜梁与翘角望火墙。'),
('arch_hakka_weiwu', '赣南关西新围九井十八厅', 'ARTIFACT', '清代', '五层可拆解赣南方形客家围屋烫样：糯米三合土四角炮楼、3×3 九井通风水系与中轴三进叙伦堂。'),
('arch_tengwangge', '南昌滕王阁（宋画大木规制）', 'ARTIFACT', '两宋', '江南三大名楼之首，梁思成据宋画复原其十字歇山重檐、平座勾栏、明三暗七之法式典范。'),
('arch_bailudong', '庐山白鹿洞书院', 'PRINCIPLE', '南宋至明清', '天下书院之首，朱熹手定学规，依松竹溪涧营建讲堂斋舍，奠定东方文人书斋借景治学范式。'),
('join_donggualiang', '江右桐油冬瓜梁', 'JOINERY', '明清', '赣派民居标志性圆浑微拱大梁，不施彩漆唯涂清亮桐油以彰杉木自然纹理与浑厚力学感。'),
('prin_juzhe_jujia', '宋举折与清举架之变', 'PRINCIPLE', '宋至清', '宋代自上而下折屋呈柔和反宇凹曲（利采光排雨），清代自下而上五七九举累加呈高耸陡屋面。'),
('book_gongcheng_zeli', '《清工部工程做法则例》', 'BOOK', '清雍正', '清代官式建筑法典，确立十一等斗口模数与自下而上举架之法。'),
('book_yangshilei_archive', '《样式雷图档》', 'BOOK', '清代', '江西永修雷氏世家留存的逾两万件皇室宫苑烫样与画样档案。')
ON CONFLICT (entity_key) DO UPDATE SET
    name = EXCLUDED.name,
    entity_type = EXCLUDED.entity_type,
    era = EXCLUDED.era,
    description = EXCLUDED.description;

INSERT INTO kg_relation (source_key, target_key, relation_type, weight)
SELECT v.src, v.dst, v.rel, v.w
FROM (VALUES
    ('heritage_yangshilei', 'book_yangshilei_archive', '著录于世遗档案', 0.98),
    ('heritage_yangshilei', 'school_jiangyou', '发源于江西桑梓', 0.96),
    ('arch_ganpai_skywell', 'school_jiangyou', '代表民居形制', 0.98),
    ('arch_ganpai_skywell', 'join_donggualiang', '核心大木构件', 0.95),
    ('arch_ganpai_skywell', 'arch_huizhou_skywell', '徽赣天井姊妹谱系', 0.90),
    ('arch_hakka_weiwu', 'school_jiangyou', '虔南防御营造巅峰', 0.96),
    ('arch_hakka_weiwu', 'heritage_yangshilei', '立体烫样层叠剖解', 0.92),
    ('arch_tengwangge', 'book_yingzaofashi', '印证宋代楼阁法式', 0.95),
    ('arch_tengwangge', 'school_jiangyou', '江右名楼冠冕', 0.95),
    ('arch_bailudong', 'school_jiangyou', '江右理学书院鼻祖', 0.96),
    ('arch_bailudong', 'prin_jiejing', '枕流听竹借景入斋', 0.92),
    ('prin_juzhe_jujia', 'book_yingzaofashi', '宋代自上而下举折', 0.97),
    ('prin_juzhe_jujia', 'book_gongcheng_zeli', '清代自下而上举架', 0.97),
    ('arch_tang_dougong', 'prin_juzhe_jujia', '铺作柱高比断代演变', 0.94)
) AS v(src, dst, rel, w)
WHERE NOT EXISTS (
    SELECT 1 FROM kg_relation r
    WHERE r.source_key = v.src AND r.target_key = v.dst AND r.relation_type = v.rel
);

INSERT INTO kg_chunk_entity (parent_id, entity_key) VALUES
(233, 'prin_juzhe_jujia'),
(233, 'book_yingzaofashi'),
(234, 'join_bubugao'),
(234, 'book_yingzaofashi'),
(235, 'prin_juzhe_jujia'),
(235, 'book_gongcheng_zeli'),
(236, 'arch_tang_dougong'),
(236, 'arch_tengwangge'),
(237, 'heritage_yangshilei'),
(237, 'book_yangshilei_archive'),
(238, 'arch_ganpai_skywell'),
(238, 'join_donggualiang'),
(238, 'school_jiangyou'),
(239, 'arch_hakka_weiwu'),
(239, 'school_jiangyou'),
(240, 'arch_bailudong'),
(240, 'prin_jiejing')
ON CONFLICT DO NOTHING;

COMMIT;
