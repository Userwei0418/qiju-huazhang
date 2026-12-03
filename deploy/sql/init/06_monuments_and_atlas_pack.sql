-- ============================================================================
-- 栖居华章 (Qiju Huazhang) —— 06 千秋整栋名筑与九州·江西营造舆图扩充包
-- 执笔：Antigravity（严守建筑史实考据与古典文学笔触，支持无限次幂等重放）
-- 核心升级：
--   1. 彻底告别“4×4m 单一小屋”局限，建立整栋代表性古建与完整民居院落数据库
--   2. arch_era_monument（纵向时间视角 · 千秋筑脉：汉未央宫阙 → 唐佛光寺 → 宋滕王阁 → 清紫禁城大殿 → 当代东方山水馆）
--   3. arch_atlas_landmark（横向地域视角 · 九州营境：全国九大整栋传统院落 + 江西省 11 地市下钻六大地标）
-- ============================================================================

BEGIN;

-- ----------------------------------------------------------------------------
-- 1. 纵向断代：五大历史时期整栋代表性名筑 3D 档案表 (arch_era_monument)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS arch_era_monument (
    era_code VARCHAR(32) PRIMARY KEY,
    era_name VARCHAR(64) NOT NULL,
    period_span VARCHAR(64) NOT NULL,
    sort_order INT NOT NULL,
    monument_name VARCHAR(128) NOT NULL,
    location_label VARCHAR(96) NOT NULL,
    scale_spec VARCHAR(96) NOT NULL,
    glb_url VARCHAR(160) NOT NULL,
    bbox_json JSONB NOT NULL,                       -- [width, height, depth] (Three.js normalized meters)
    tagline VARCHAR(160) NOT NULL,                  -- 一句话看懂该朝代建筑灵魂
    arch_essence TEXT NOT NULL,                     -- 建筑形制与空间气度深度解读
    materials_struct VARCHAR(160) NOT NULL,         -- 材料与核心结构体系
    roof_badge VARCHAR(64) NOT NULL,                -- 屋顶法式标签
    dougong_badge VARCHAR(64) NOT NULL,             -- 斗拱/铺作标签
    courtyard_badge VARCHAR(64) NOT NULL,           -- 台基/院落标签
    deconstruct_code VARCHAR(64),                   -- 联动 /deconstruct 可拆解构件编码
    hotspots_json JSONB NOT NULL                    -- [{id, x, y, z, badge, title, detail}]
);

INSERT INTO arch_era_monument (
    era_code, era_name, period_span, sort_order,
    monument_name, location_label, scale_spec, glb_url, bbox_json,
    tagline, arch_essence, materials_struct,
    roof_badge, dougong_badge, courtyard_badge, deconstruct_code, hotspots_json
) VALUES
(
    'qinhan',
    '先秦两汉 · 高台崇阙',
    '前 221 — 公元 220',
    1,
    '汉长安未央宫前殿复原群（高台双阙四阿大殿）',
    '陕西西安 · 汉长安城龙首原遗址复原',
    '三级版筑夯土崇台 · 前列子母双阙 · 五间四阿顶正殿',
    '/models/monument_han_weiyang.glb',
    '[5.60, 2.77, 5.20]'::jsonb,
    '以山岳般的版筑夯土高台托起四阿深檐，前列子母双阙明礼定制，尽显大汉雄浑古拙之气。',
    '两汉大型宫室尚处于“土木并重”的高台建筑时代：匠人循《周礼·考工记》“堂崇九尺”之制，就龙首原高地层层版筑夯土崇台，以防潮御敌、俯瞰九州；台顶木构施直坡四阿瓦顶、正脊两端饰鸱尾雏形，柱头初现“一斗三升”托挑深远屋檐以遮护下部夯土台壁；宫前左右分立子母双阙，构成“阙门—御陛—崇台—正殿”的恢弘礼制序列。',
    '版筑黄土崇台 · 朱红圆木梭柱 · 一斗三升铺作 · 青灰筒板瓦直坡四阿顶',
    '直坡四阿顶（约 19.5% 缓坡）',
    '一斗二升 / 一斗三升雏形',
    '三级夯土高台 + 宫前子母双阙',
    'arch_tang_dougong',
    '[
      {"id":"han_roof","x":0.0,"y":2.55,"z":0.0,"badge":"屋顶形制","title":"直坡四阿顶与正脊鸱尾","detail":"汉代尚未形成成熟反宇曲线，屋面呈刚劲直折四坡（四阿顶），深远出檐专为保护下部夯土台基免受雨水冲刷。"},
      {"id":"han_dougong","x":1.25,"y":1.82,"z":0.95,"badge":"斗拱起源","title":"柱头一斗三升铺作","detail":"在檐柱顶端安大栌斗，横施一拱承三升托起挑檐檩，标志中国木构由纯柱梁迈向斗拱悬挑的关键跃迁。"},
      {"id":"han_terrace","x":0.0,"y":0.92,"z":1.35,"badge":"台基核心","title":"三级版筑夯土崇台","detail":"汉人尚高台，《史记》载未央前殿“北阙高数十丈”，以层层收分的夯土巨台塑造山岳般崇高礼制气场。"},
      {"id":"han_que","x":-2.05,"y":1.35,"z":1.85,"badge":"礼制门阙","title":"子母双阙礼仪导引","detail":"“阙，缺也”，双阙夹道而立、中留御道缺口，既作登高望远之楼，更是天子与诸侯等级森严的礼制标尺。"}
    ]'::jsonb
),
(
    'tang',
    '魏晋隋唐 · 豪劲大木',
    '220 — 907',
    2,
    '山西五台山佛光寺东大殿（唐大中十一年遗构）',
    '山西五台县豆村 · 公元 857 年木构真迹',
    '面阔七间进深四间 · 金厢斗底槽 · 单檐四阿庑殿顶',
    '/models/monument_tang_foguang.glb',
    '[5.80, 2.71, 4.50]'::jsonb,
    '柱头斗拱高达柱身一半，四米深檐如大鹏展翅，全殿无一根多余装饰，尽显盛唐力与美的巅峰。',
    '1937 年梁思成、林徽因据殿前唐大中十一年（857）石经幢与梁下题记确认的唐代木构孤例：全殿面阔七间，采用内外两圈柱网的“金厢斗底槽”；柱头施宏伟的七铺作双抄双下昂，铺作高度竟达檐柱之半（50%），以纯粹结构力学悬挑出近四米深檐；外檐柱侧脚内倾千分之十、四角柱生起昂扬，内部平梁之上仅凭一对人字“大叉手”直抵脊槫而绝不用蜀柱，雄健舒展、毫无繁琐矫饰。',
    '金厢斗底槽巨木架 · 七铺作双抄双下昂 · 平梁人字大叉手 · 朱漆破子直棂窗',
    '舒缓四阿庑殿顶（举高约 1/5）',
    '七铺作双抄双下昂（占柱高 50%）',
    '低平宽广石台基 + 唐代纪年经幢',
    'arch_tang_dougong',
    '[
      {"id":"tang_roof","x":0.0,"y":2.55,"z":0.0,"badge":"屋顶与叉手","title":"舒缓四阿顶与平梁大叉手","detail":"唐殿举高仅约前后跨度五分之一，轮廓舒展平远；揭开屋顶可见平梁上仅用两根斜撑“大叉手”构成三角桁架承托脊槫，力学纯粹至极。"},
      {"id":"tang_dougong","x":1.45,"y":1.55,"z":1.25,"badge":"大木灵魂","title":"七铺作双抄双下昂 · 四米深檐","detail":"斗拱绝非装饰，而是真正承重悬挑的巨型木托臂：铺作高约 2.5 米（占柱高一半），将屋檐推出近 4 米，遮风避雨而气吞万里。"},
      {"id":"tang_column","x":0.55,"y":1.05,"z":1.02,"badge":"抗震智慧","title":"外柱侧脚生起与破子直棂窗","detail":"全部外檐柱向殿心微倾 10‰（侧脚），自中心向四角柱逐间加高（生起），使木构在自重下向心咬合；前檐嵌朱红三棱破子直棂窗。"},
      {"id":"tang_pillar","x":-1.55,"y":0.85,"z":1.72,"badge":"断代铁证","title":"唐大中十一年石经幢","detail":"殿前阶下矗立唐宣宗大中十一年（857）八角石经幢，与殿内梁栿墨书女弟子宁公遇题记互证，打破“中国无唐代木构”之断言。"}
    ]'::jsonb
),
(
    'song',
    '五代两宋 · 法式醇和',
    '907 — 1279',
    3,
    '宋画复原南昌滕王阁（十字歇山重檐平坐名楼）',
    '江西南昌赣江东岸 · 据宋元界画与《营造法式》复原',
    '高耸城垣朱砂底座 · 明三暗七平坐勾栏 · 十字歇山抱厦顶',
    '/models/monument_song_tengwang.glb',
    '[5.50, 4.18, 5.50]'::jsonb,
    '依北宋《营造法式》材分模数与举折之制筑就十字歇山飞阁，于赣水之滨演绎宋式建筑的轻灵隽永。',
    '两宋大木由唐之豪劲转向醇和精巧：崇宁二年（1103）李诫编修《营造法式》，确立“以材为祖”的八等材分模数体系。宋式滕王阁高踞赣江章江门城垣崇台之上，以永定柱与平坐暗层层叠挑出绕楼回廊，主顶采用极尽繁复优雅的“十字歇山顶”配三面抱厦；屋面依“自上而下”举折算法逐缝折屋，形成柔美凹曲的“反宇”翼角，既利江南疾雨飞泻，又将潋滟江光引入重檐画栋之间。',
    '八等材分制厅堂木架 · 永定柱平坐暗层 · 十字歇山青绿琉璃剪边灰瓦顶',
    '宋式举折十字歇山顶（举高约 27.5%）',
    '材分制铺作（敛至柱高 33%，每间两朵补间）',
    '临江朱砂城垣崇台 + 赣水踏跺水埠',
    'arch_pavilion_section',
    '[
      {"id":"song_roof","x":0.0,"y":3.85,"z":0.35,"badge":"举折反宇","title":"十字歇山顶与飞鹤翼角","detail":"两座歇山顶十字正交并出抱厦，依《营造法式》1/10、1/20、1/40 自上而下折屋，屋面凹曲优美、四角轻翘如江鸥振翅。"},
      {"id":"song_balcony","x":0.0,"y":2.28,"z":1.25,"badge":"楼阁构造","title":"平坐暗层与寻杖勾栏","detail":"宋代大型楼阁善设“暗层”，于暗层内布置斜撑结构加固抗风，外挑华美平坐回廊与鹅颈靠背勾栏，登临可揽千里赣江烟波。"},
      {"id":"song_frame","x":0.95,"y":1.65,"z":0.95,"badge":"模数工业化","title":"八等材分制与厅堂减柱造","detail":"全楼构件断面严守“材十份、栔六份”标准模数，铺作缩至柱高三分之一并增设补间铺作，殿内大胆减柱以容雅集宴饮。"},
      {"id":"song_platform","x":0.0,"y":0.68,"z":1.55,"badge":"江右地标","title":"章江门城垣高台与临江水埠","detail":"“襟三江而带五湖”，以厚重城垣高台抵御赣江汛期洪峰，台城与轻盈木楼刚柔相济，铸就江南三大名楼之首。"}
    ]'::jsonb
),
(
    'mingqing',
    '元明清 · 官式斗口与样式雷',
    '1271 — 1911',
    4,
    '北京紫禁城三台重檐庑殿大殿（样式雷烫样官式巅峰）',
    '北京中轴线 · 清工部《工程做法则例》与江西永修样式雷图档',
    '三层汉白玉须弥座 · 十一间重檐庑殿黄琉璃顶 · 斗口制大木',
    '/models/monument_mingqing_palace.glb',
    '[6.00, 3.53, 5.40]'::jsonb,
    '三层汉白玉崇台拱卫金碧重檐庑殿，江西永修“样式雷”世家以寸木烫样统摄明清皇家礼制威仪。',
    '明清官式建筑走向高度定型与皇权威严：清雍正十二年《工程做法则例》确立十一等“斗口制”，屋顶改为“自下而上”五举、七举、九举累加的举架法，屋面高耸陡峻（举高逾 37%）；斗拱缩小至柱高六分之一，每间攒列五至八朵平身科，化作横贯檐下的青绿金彩装饰带；殿内以瓜柱叠梁（肥梁胖柱）取代唐宋叉手。鲜为人知的是，清代紫禁城、圆明园、天坛逾两百年皇家营造总设计师，皆出自江西九江永修的“样式雷”家族，其可层层揭顶验看隼卯的立体“烫样”，正是本平台三维解构之历史原型。',
    '官式十一等斗口制叠梁架 · 重檐黄琉璃瓦庑殿顶 · 三层汉白玉须弥座台基',
    '官式举架重檐庑殿金顶（陡峻 37.5%）',
    '斗口制密列平身科（缩至柱高 16%）',
    '三层汉白玉须弥座 + 丹陛御道',
    'arch_siheyuan_chuihua',
    '[
      {"id":"mq_roof","x":0.0,"y":3.35,"z":0.0,"badge":"皇家极制","title":"重檐庑殿黄琉璃顶与九举曲线","detail":"重檐庑殿顶为古建最高等级，采用自下而上五举、七举、九举累加法，屋脊高耸庄重，满覆皇家专用明黄琉璃瓦与仙人走兽。"},
      {"id":"mq_dougong","x":1.35,"y":1.98,"z":1.05,"badge":"斗口演变","title":"密列平身科青绿彩画檐带","detail":"至清代，斗拱高度仅占檐柱约 16%，出檐缩短至 1.85 米以内，每间密布多攒斗拱，力学悬挑职能让位于繁复华美的等级秩序。"},
      {"id":"mq_yangshilei","x":0.0,"y":1.45,"z":0.92,"badge":"江右匠魂","title":"瓜柱叠梁与江西“样式雷”烫样","detail":"揭开重檐可见内部粗壮“肥梁胖柱”瓜柱叠梁架；江西永修雷氏八代掌管清廷样式房，必先以楠木宣纸制成百一比例揭顶烫样呈御览。"},
      {"id":"mq_terrace","x":0.0,"y":0.52,"z":1.85,"badge":"中轴礼序","title":"三层汉白玉须弥座与丹陛","detail":"高达八米的洁白汉白玉三台须弥座层层退收，中设雕龙御路丹陛，每层望柱下设螭首，暴雨时现“千龙吐水”奇观。"}
    ]'::jsonb
),
(
    'modern',
    '近现代与当代 · 东方地域转译',
    '1920s — 至今',
    5,
    '当代东方地域主义山水美术馆（粉墙折板钢木水院）',
    '江南与江右当代新中式公共及人居范式（致敬梁思成、贝聿铭、王澍）',
    '几何粉墙黛边折板采光顶 · 钢木悬挑轩廊 · 片石镜面水院',
    '/models/monument_modern_museum.glb',
    '[5.80, 2.45, 5.20]'::jsonb,
    '褪去繁复雕饰，以钢木折板坡顶、素白粉墙与片石水院，让千年东方空间意境在现代材料中重生。',
    '自 1930 年代梁思成、刘敦桢创立中国营造学社用现代测绘科学破译古建密码，至当代贝聿铭苏州博物馆、王澍象山校园及江西景德镇御窑与古村活化，中国建筑完成了从“复古大屋顶”向“现代地域主义精神转译”的蜕变：抛弃假古董式的混凝土斗拱，改以钢木复合桁架实现无柱通透大跨度，以几何切割的黛边折板天窗过滤天光，借一池静水、数叠片石与一扇月洞门，将“步移景异、天人合一”的千年栖居哲学无缝注入当代公共场馆与日常居室。',
    '现代钢木复合悬挑桁架 · 素白清水混凝土粉墙 · 黛色金属折板采光顶 · 超白玻璃格心幕墙',
    '几何折板采光坡顶（现代转译 24.5%）',
    '钢木复合悬挑节点（免斗拱真结构）',
    '镜面理水水院 + 片石月洞景墙',
    'arch_moon_gate_wall',
    '[
      {"id":"mod_roof","x":-0.35,"y":2.25,"z":-0.15,"badge":"形制转译","title":"粉墙黛边几何折板采光顶","detail":"脱胎于江南与赣皖传统坡顶轮廓，将其提炼为利落的现代几何折面，屋脊嵌入遮阳条形天窗，令室内终日沐浴柔和漫射天光。"},
      {"id":"mod_frame","x":1.15,"y":1.35,"z":0.65,"badge":"现代结构","title":"钢木复合悬挑轩廊梁架","detail":"以深灰型钢与温润花旗松胶合木组合成现代张弦桁架，用真实材料力学呼应唐宋大木的诚实精神，释放自由流动的室内平面。"},
      {"id":"mod_water","x":1.55,"y":0.95,"z":1.15,"badge":"园冶新解","title":"片石水院与月洞框景","detail":"“以壁为纸，以石为绘”，月洞景墙框取一池碧水与青松倒影，正是当代小户型居室借鉴微缩中式景深的绝佳范本。"},
      {"id":"mod_curtain","x":-0.55,"y":1.05,"z":0.85,"badge":"节能界面","title":"双层Low-E玻璃内嵌传统格心","detail":"将冰裂纹与直棂比例转译为断桥遮阳格栅，既满足现代建筑严苛保温气密标准，又保留了随节气游走的光影诗意。"}
    ]'::jsonb
)
ON CONFLICT (era_code) DO UPDATE SET
    era_name = EXCLUDED.era_name,
    period_span = EXCLUDED.period_span,
    sort_order = EXCLUDED.sort_order,
    monument_name = EXCLUDED.monument_name,
    location_label = EXCLUDED.location_label,
    scale_spec = EXCLUDED.scale_spec,
    glb_url = EXCLUDED.glb_url,
    bbox_json = EXCLUDED.bbox_json,
    tagline = EXCLUDED.tagline,
    arch_essence = EXCLUDED.arch_essence,
    materials_struct = EXCLUDED.materials_struct,
    roof_badge = EXCLUDED.roof_badge,
    dougong_badge = EXCLUDED.dougong_badge,
    courtyard_badge = EXCLUDED.courtyard_badge,
    deconstruct_code = EXCLUDED.deconstruct_code,
    hotspots_json = EXCLUDED.hotspots_json;

-- ----------------------------------------------------------------------------
-- 2. 横向地域：九州风土民居与江西省 11 地市下钻整栋建筑舆图表 (arch_atlas_landmark)
--    scope = 'CHINA'   -> 全国地图层级的 9 座整栋代表性地域院落（江西双星高亮领衔）
--    scope = 'JIANGXI' -> 点击“下钻江西省”后展现的赣鄱 6 大地市整栋地标建筑
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS arch_atlas_landmark (
    landmark_code VARCHAR(48) PRIMARY KEY,
    scope VARCHAR(16) NOT NULL,                     -- 'CHINA' | 'JIANGXI'
    sort_order INT NOT NULL,
    name VARCHAR(96) NOT NULL,
    school_badge VARCHAR(48) NOT NULL,
    province_or_city VARCHAR(32) NOT NULL,          -- 严格对齐 china.json (省名) 或 jiangxi.json (地市名)
    location_detail VARCHAR(96) NOT NULL,
    climate_zone VARCHAR(64) NOT NULL,
    lat NUMERIC(6,2) NOT NULL,
    lng NUMERIC(6,2) NOT NULL,
    is_jiangxi BOOLEAN NOT NULL DEFAULT FALSE,
    accent_hex VARCHAR(16) NOT NULL,
    glb_url VARCHAR(160) NOT NULL,
    physics_mode VARCHAR(40) NOT NULL,              -- STACK_SKYWELL | NINE_WELLS_MATRIX | SOLAR_COURTYARD | THERMAL_VAULT | WATER_PAVILION | VENTURI_ALLEY | EARTHEN_RING | CHUANDOU_POROUS
    pain_point VARCHAR(160) NOT NULL,               -- 一眼看懂：当地自然气候/地理痛点
    architectural_solution TEXT NOT NULL,           -- 一眼看懂：古人如何用整栋建筑构造破局
    cultural_story TEXT NOT NULL,                   -- 人文渊源与江西/区域联动叙事
    key_metrics_json JSONB NOT NULL,                -- [{label, value}] 三项核心物理指标卡片
    deconstruct_code VARCHAR(64)                    -- 联动 /deconstruct 拆解编码
);

INSERT INTO arch_atlas_landmark (
    landmark_code, scope, sort_order, name, school_badge, province_or_city, location_detail,
    climate_zone, lat, lng, is_jiangxi, accent_hex, glb_url, physics_mode,
    pain_point, architectural_solution, cultural_story, key_metrics_json, deconstruct_code
) VALUES
-- ==================== A. 全国层级 (scope = 'CHINA', 9 座整栋代表院落) ====================
(
    'cn_gan_central', 'CHINA', 1,
    '赣派 · 流坑红石望火墙三进大宅',
    '★ 江右赣派C位', '江西省', '抚州乐安流坑古村 / 南昌安义千年古村群',
    '夏热冬冷 · 江右盆地酷暑梅雨区', 27.95, 115.89, TRUE, '#C85A48',
    '/models/vernacular_ganpai_compound.glb', 'STACK_SKYWELL',
    '盛夏盆地酷暑逾 40℃ 闷热少风，春夏梅雨倾盆易涝，聚族连片木屋极易火烧连营。',
    '外筑素面水磨青砖高耸阶梯“望火墙”阻断火势与西晒；大门四角镶砌赣抚丹霞红砂石防潮耐蚀；内部三进串联极窄深天井（宽深比仅 0.42），底蓄凉水、顶受日晒，形成天然“热压拔风烟囱”，将穿堂凉风源源抽入敞厅，暴雨则经红石龙虎暗沟瞬时排净。',
    '赣派民居不施粉黛而显素砖红石之骨气，堂内悬圆润桐油“冬瓜梁”。这片江右水土不仅孕育了朱陆理学书院，更走出了执掌清代皇家宫苑两百年的永修“样式雷”建筑世家。',
    '[{"label":"天井高宽拔风比","value":"D/H = 0.42"},{"label":"外围青砖空斗墙","value":"36 cm 隔热层"},{"label":"年均梅雨降水量","value":"1720 mm"}]'::jsonb,
    'arch_ganpai_skywell'
),
(
    'cn_gan_hakka', 'CHINA', 2,
    '赣南 · 关西新围九井十八厅方堡',
    '★ 赣南客家C位', '江西省', '赣州龙南关西镇 · 东方古罗马砖石城堡',
    '亚热带山地 · 赣南湿热聚族防御区', 24.91, 114.79, TRUE, '#D4AE6A',
    '/models/vernacular_hakka_weiwu_full.glb', 'NINE_WELLS_MATRIX',
    '南岭群山匪患频仍需全族固守，而百间密闭深宅在亚热带湿热气候下极易闷腐缺光。',
    '外围筑起厚达 1.35 米的糯米三合土包青砖高墙，四角耸立枪眼炮楼；围内摒弃单一院落，独创 3×3 棋盘式“九井十八厅”——九口采光水井受太阳角度变化形成微气压梯度，令纵横巷道终日清风流转，地下暗渠贯通九井，兼具自流排洪与战时汲水之功。',
    '与闽西圆形土楼迥异，赣南客家围屋严守“家、祠、堡合一”的方形中轴礼制：中轴三进设下厅、叙伦堂、享堂，两侧十八厅对称铺展，堪称中国民间防御与微气候工程的奇迹。',
    '[{"label":"三合土外堡墙厚","value":"135 cm 防御隔热"},{"label":"棋盘通风天井阵","value":"3×3 九井十八厅"},{"label":"围屋热惰性指标","value":"D = 6.90"}]'::jsonb,
    'arch_hakka_weiwu'
),
(
    'cn_jing_siheyuan', 'CHINA', 3,
    '京派 · 北京皇城三进规整四合院',
    '京派官式民居', '北京市', '北京东四 / 什刹海历史街区',
    '寒冷干燥 · 华北冬季严寒风沙区', 39.90, 116.40, FALSE, '#B2352B',
    '/models/vernacular_beijing_siheyuan.glb', 'SOLAR_COURTYARD',
    '北纬 40° 严冬漫长、西北寒风凛冽多沙尘，急需最大化截获冬日阳光并严密蓄热御寒。',
    '采用宽阔舒朗的阳光庭院（院深与房高比 D/H ≈ 2.85），精确确保冬至正午 26.6° 低角度阳光越过南倒座房照暖北正房满堂，夏至 73.5° 烈日则被前出廊檐口挡在窗外；外墙厚砌近半米磨砖对缝青砖且北墙绝不开窗，东南巽位辟一殿一卷垂花门与影壁障风纳吉。',
    '京师王府与官式四合院的营建规制，与清廷工部样式房一脉相承；江西永修“样式雷”留存的诸多京城宅第烫样，至今仍是研究北方合院尺度之圭臬。',
    '[{"label":"冬至正午太阳角","value":"26.6° 满堂纳阳"},{"label":"庭院进深檐高比","value":"D/H = 2.85"},{"label":"北向御寒青砖墙","value":"49 cm 蓄热墙"}]'::jsonb,
    'arch_siheyuan_chuihua'
),
(
    'cn_jin_yaodong', 'CHINA', 4,
    '晋派 · 平遥砖券窑洞叠楼大院',
    '晋商黄土堡院', '山西省', '晋中平遥 / 灵石王家与乔家大院',
    '寒冷干旱 · 黄土高原昼夜大温差区', 37.20, 112.18, FALSE, '#C69755',
    '/models/vernacular_shanxi_yaodong.glb', 'THERMAL_VAULT',
    '黄土高原年降水不足 450mm、木材奇缺，且冬夏与昼夜温差逾 30℃，风沙劲疾。',
    '因地制宜以砖石砌筑三孔厚重筒拱“靠崖/独立式窑洞”，覆以近两米厚黄土保温层，其超高热惰性（D > 8.0）将盛夏酷热波延迟 8–10 小时衰减，实现零能耗“冬暖夏凉”；窑顶叠筑木构明楼远眺御敌，左右厢房全用“单坡硬山顶”向内院汇水，谓之“肥水不流外人田”。',
    '晋商大院的厚重拱券与江右商帮万寿宫的轻巧穿斗南北辉映，生动诠释了中国工匠在缺木少雨之地“化土石为华堂”的营造智慧。',
    '[{"label":"覆土砖拱墙顶厚","value":"180 cm 蓄热体"},{"label":"围护热惰性指标","value":"D = 8.20 极高"},{"label":"年均稀缺降水量","value":"425 mm 内聚水"}]'::jsonb,
    'arch_siheyuan_chuihua'
),
(
    'cn_su_waterhouse', 'CHINA', 5,
    '苏派 · 苏州临水曲桥敞厅轩馆',
    '苏派香山帮园林', '江苏省', '苏州平江路 / 拙政园与网师园水院',
    '温和湿润 · 太湖水网梅雨溽暑区', 31.30, 120.62, FALSE, '#8FAEA8',
    '/models/vernacular_suzhou_waterhouse.glb', 'WATER_PAVILION',
    '江南河网密布、地基潮软，梅雨季湿度逾 85% 闷热粘滞，宅基地狭促而渴求山水之趣。',
    '香山帮匠人以扁作抬梁与空透穿斗架起四面可拆卸长窗的“临水敞厅”，盛夏卸窗通透，东南风掠过前池碧水蒸发降温后穿堂而过；翼角采用“嫩戗发戗”高高挑起，既引天光入深檐，又令绵绵梅雨顺势远抛；围墙辟冰裂、海棠漏窗与曲桥相映，化咫尺水院为万里烟波。',
    '计成《园冶》“巧于因借，精在体宜”在此化为实体；苏派花窗与框景手法沿长江水路西传九江、景德镇，更直接启发本平台当代小户型居室的借景设计。',
    '[{"label":"水面蒸发穿堂风","value":"四面卸窗敞厅"},{"label":"空斗粉墙防潮层","value":"24 cm 空气夹层"},{"label":"嫩戗发戗挑檐深","value":"1.55 m 导雨采光"}]'::jsonb,
    'arch_pavilion_section'
),
(
    'cn_hui_residence', 'CHINA', 6,
    '徽派 · 宏村粉墙五岳马头墙水院',
    '徽州三雕山居', '安徽省', '皖南黟县宏村 / 西递世界遗产聚落',
    '夏热冬冷 · 皖南群山峡谷多雨区', 29.99, 117.98, FALSE, '#DCD5C7',
    '/models/vernacular_huizhou_residence.glb', 'STACK_SKYWELL',
    '八山一水一分田，峡谷聚落密度极高、山风受阻，夏季湿热难当且火灾隐患严峻。',
    '四周高筑白灰粉刷空斗封火墙，山墙随屋坡层层跌落成“五岳朝天”马头墙以遏制飞火；白粉墙面反射强烈日照辐射，内设深窄天井构成“四水归堂”——四面坡顶雨水悉数注入堂前明塘蓄水降温，热压拔风时刻抽排底层潮气。',
    '古徽州与江西婺源（旧属徽州，今属江西上饶）、景德镇浮梁山水相连，徽派“粉墙黛瓦马头墙”与赣派“素砖红石望火墙”并称东南天井民居双璧。',
    '[{"label":"四水归堂天井比","value":"D/H = 0.45"},{"label":"五岳朝天封火墙","value":"反射日照+阻火"},{"label":"皖南山区年降水","value":"1660 mm"}]'::jsonb,
    'arch_huizhou_skywell'
),
(
    'cn_min_tulou', 'CHINA', 7,
    '闽客 · 永定振成楼圆形生土巨堡',
    '闽西生土圆楼', '福建省', '龙岩永定湖坑 / 漳州南靖土楼群',
    '夏热冬暖 · 闽西山谷台风暴雨区', 24.72, 116.98, FALSE, '#C98A55',
    '/models/vernacular_fujian_tulou.glb', 'EARTHEN_RING',
    '闽西深山多台风暴雨、地震与外寇侵扰，需在有限山谷平地容纳数百族人安全聚居。',
    '采用力学最抗震抗风的闭合正圆平面：外环以红壤掺杉木枝条（墙骨）夯筑高达四层、厚达 1.65 米的生土承重巨墙，出檐深逾两米护住土壁免受台风暴雨冲刷；内环架设四层穿斗木构通廊围合成向心大圆院，形成均匀无死角的环形风压场与家族公共剧场。',
    '与一山之隔的江西赣南方形“九井十八厅”围屋同源异流：闽西重“外圆向心环院”，赣南重“外方九井棋盘”，共同谱写客家迁徙史上的双子星建筑史诗。',
    '[{"label":"生土夯筑外墙厚","value":"165 cm 掺木骨"},{"label":"防台风巨幅挑檐","value":"2.05 m 护土壁"},{"label":"向心四层穿斗廊","value":"360° 抗震环院"}]'::jsonb,
    'arch_hakka_weiwu'
),
(
    'cn_lingnan_wokhouse', 'CHINA', 8,
    '岭南 · 广州西关冷巷镬耳山墙大屋',
    '广府梳式冷巷', '广东省', '广州荔湾西关 / 佛山禅城历史街区',
    '夏热冬暖 · 珠三角长夏湿热台风区', 23.13, 113.26, FALSE, '#5E9E8B',
    '/models/vernacular_lingnan_wokhouse.glb', 'VENTURI_ALLEY',
    '地处北回归线长夏无冬，长达七个月高温高湿伴随强台风骤雨与刺眼亚热带眩光。',
    '山墙高筑圆弧官帽状“镬耳封火墙”导引高空微风入庭；建筑一侧贯通幽深遮阴的“青云冷巷”，触发流体力学伯努利狭管效应——风入窄巷流速骤增、气压降低，强力抽吸各厅暑气（实测降温 3–5℃）；正门设防盗通风“趟栊门”，窗嵌五彩套色“满洲窗”柔化烈日眩光。',
    '自唐张九龄开凿大庾岭梅关古道，江西赣州与广东珠三角商贸匠艺往来不绝，广作满洲琉璃与铁梨硬木工艺沿赣粤走廊北上，深刻影响了江南与江右近代民居。',
    '[{"label":"青云冷巷狭管风","value":"实测降温 3~5℃"},{"label":"花岗麻石防潮脚","value":"高勒脚御内涝"},{"label":"冬夏温和年温差","value":"仅 15.2℃ 长夏"}]'::jsonb,
    'arch_moon_gate_wall'
),
(
    'cn_chuan_stilthouse', 'CHINA', 9,
    '川黔 · 穿斗青瓦悬挑干栏吊脚楼',
    '巴蜀山地干栏', '四川省', '川西林盘 / 重庆黔东南山地临溪聚落',
    '温和潮湿 · 巴蜀盆周陡坡多雾静风区', 30.65, 104.06, FALSE, '#7BA37E',
    '/models/vernacular_sichuan_stilthouse.glb', 'CHUANDOU_POROUS',
    '崇山峻岭平地寸金，溪谷瘴气蛇虫滋生、常年阴雨潮湿，且地处静风区极难散热排湿。',
    '彻底放弃平地开挖与厚重砖墙，顺应陡坡以纤细轻韧的杉木立柱直接落地，架起底层完全架空的“干栏吊脚楼”——下层通风防洪、隔绝地气蛇虫；上层采用穿枋贯柱的“穿斗式木构”外挑美人靠走马廊，薄竹编夹泥白墙与青瓦大挑檐轻盈透气，地震时柔韧消能而不倒。',
    '两湖两广与江西移民“湖广填四川”与“江西填湖广”的历史浪潮中，穿斗木构技艺在整个长江中上游山地开花结果，成为顺应自然地形的生态典范。',
    '[{"label":"底层架空吊脚高","value":"2.2 m 绝潮防洪"},{"label":"轻量化穿斗竹泥墙","value":"仅 12 cm 透气"},{"label":"山地坡度适应力","value":"零大开挖顺坡筑"}]'::jsonb,
    'arch_pavilion_section'
),

-- ==================== B. 江西省 11 地市下钻层级 (scope = 'JIANGXI', 6 座赣鄱地标) ====================
(
    'jx_nanchang_tengwang', 'JIANGXI', 1,
    '南昌 · 宋画复原滕王阁凌江楼阁',
    '豫章首府 · 江南名楼', '南昌市', '南昌市东湖区赣江与抚河交汇章江门畔',
    '鄱阳湖平原 · 赣抚水口季风区', 28.68, 115.89, TRUE, '#C85A48',
    '/models/monument_song_tengwang.glb', 'WATER_PAVILION',
    '地处赣江入鄱阳湖冲积平原，夏季江风浩荡而汛期洪峰高涨，需兼具城防镇水与登临远眺之功。',
    '下筑十二米朱砂红石包砖城垣崇台直抵江岸以镇洪澜，上起“明三暗七”宋式材分木构飞阁；十字歇山重檐四面出抱厦与平坐回廊，迎纳赣江浩淼水风，将“落霞与孤鹜齐飞，秋水共长天一色”凝固为三维木构杰作。',
    '始建于唐永徽四年（653），历代二十九次重修而不绝；梁思成先生曾据宋人《滕王阁图》亲绘复原草图，奉其为中国古代十字歇山大型楼阁之最高范本。',
    '[{"label":"城垣崇台御洪高","value":"12 m 临江台城"},{"label":"楼阁空间层次","value":"明三暗七平坐"},{"label":"屋顶法式冠冕","value":"宋式十字歇山"}]'::jsonb,
    'arch_pavilion_section'
),
(
    'jx_jiujiang_bailudong', 'JIANGXI', 2,
    '九江 · 庐山白鹿洞书院与永修样式雷桑梓',
    '天下书院之首 · 样式雷故里', '九江市', '九江庐山五老峰下白鹿洞 & 永修县梅棠镇雷氏祖居',
    '匡庐山谷 · 溪涧云雾清凉微气候', 29.52, 116.04, TRUE, '#8FAEA8',
    '/models/vernacular_bailudong_academy.glb', 'WATER_PAVILION',
    '庐山五老峰南麓山岚多雨、林深雾重，书院讲学既需防潮采光，更求涵养心性的山水清音。',
    '书院枕山面溪（贯道溪），五组院落沿溪谷东西一字舒展而非封闭高墙；前立石构棂星门与泮桥引山泉绕阶，礼圣殿与明伦堂采用疏朗穿斗抬梁混合敞轩，引匡庐林间清风穿堂拂卷，松影溪声皆成讲席清景。',
    '九江一府双绝：北有朱熹钦定《白鹿洞书院揭示》之理学圣地，南有永修县雷发达（1619—1693）开创的清代皇家“样式雷”世家——八代掌案执掌故宫、圆明园、天坛设计，其独步世界的立体可拆解“烫样”技艺正发轫于此江右匠乡！',
    '[{"label":"书院格局形制","value":"枕山临溪五进院"},{"label":"皇家营造巨匠","value":"永修八代样式雷"},{"label":"核心数字遗产","value":"百一比例揭顶烫样"}]'::jsonb,
    'arch_moon_gate_wall'
),
(
    'jx_fuzhou_liukeng', 'JIANGXI', 3,
    '抚州 · 流坑千古第一村赣派红石大宅',
    '临川才子乡 · 赣派母体', '抚州市', '抚州乐安牛田镇流坑村（乌江三面环抱）',
    '抚河盆地 · 酷暑梅雨拔风示范区', 27.98, 116.36, TRUE, '#C85A48',
    '/models/vernacular_ganpai_compound.glb', 'STACK_SKYWELL',
    '抚河中游盆地盛夏极端高温，董氏宗族数百栋古宅高密度毗连，防火、排洪与通风缺一不可。',
    '全村规划“七横一纵”梳式街巷直通乌江迎纳江风，内掘龙湖串联全村暗沟排洪；单栋大宅高筑阶梯素砖望火墙，门框柱础皆采临川丹霞红砂石，三进窄天井配合敞口上堂与圆硕桐油冬瓜梁，不靠寸缕电力而堂内清凉如秋。',
    '临川自古文风鼎盛（王安石、曾巩、汤显祖故里），流坑古村现存明清赣派建筑 260 余处，徐霞客曾赞叹“其宏丽为江右冠”，是赣派民居当之无愧的活态博物馆。',
    '[{"label":"梳式理水街巷","value":"七横一纵通乌江"},{"label":"标志地域石材","value":"临川丹霞红砂石"},{"label":"明清古建遗存","value":"260+ 栋活态群落"}]'::jsonb,
    'arch_ganpai_skywell'
),
(
    'jx_ganzhou_guanxi', 'JIANGXI', 4,
    '赣州 · 龙南关西新围九井十八厅城堡',
    '虔州客家 · 方形围屋之王', '赣州市', '赣州市龙南关西镇（全国重点文物保护单位）',
    '赣南丘陵 · 亚热带聚族防御微气候', 25.85, 114.94, TRUE, '#D4AE6A',
    '/models/vernacular_hakka_weiwu_full.glb', 'NINE_WELLS_MATRIX',
    '赣粤湘三省交界山林险阻，百口之家同居一堡，必须在铜墙铁壁之内解决采光、通风、汲水与礼祭。',
    '平面呈严整巨幅正方形（边长近 90 米），外筑 1.35 米厚三合土包砖铁壁与四角高耸炮楼；内部分设东、中、西三路，以 3×3 九口采光天井串联十八座厅堂，形成全天候微气压对流风网，地下排污与消防水渠直通围外溪流。',
    '赣州（古称虔州）既是宋城福寿沟地下水利奇迹所在地，更拥有龙南、全南、定南近 400 座方形客家围屋，被联合国教科文组织专家盛赞为“东方的古罗马城堡”。',
    '[{"label":"方形巨堡边长","value":"约 88×88 m 宏制"},{"label":"通风采光核心","value":"九井十八厅矩阵"},{"label":"赣南现存围屋群","value":"370+ 座世界遗产级"}]'::jsonb,
    'arch_hakka_weiwu'
),
(
    'jx_shangrao_wuyuan', 'JIANGXI', 5,
    '上饶 · 婺源徽饶古道粉墙四水归堂山居',
    '赣东北 · 徽赣交融谱系', '上饶市', '上饶婺源篁岭 / 思溪延村 / 铅山河口古镇',
    '赣皖怀玉山脉 · 峡谷云雾多雨区', 28.44, 117.97, TRUE, '#DCD5C7',
    '/models/vernacular_huizhou_residence.glb', 'STACK_SKYWELL',
    '怀玉与黄山余脉溪谷狭窄、春雨绵延不绝，山地坡度大而晒秋储粮空间极度受限。',
    '融合徽派粉墙马头墙与赣东北穿斗楼居：白墙黛瓦反射山谷烈日，深井“四水归堂”聚水纳财、拔风除湿，屋顶阁楼外挑杉木晒架（篁岭晒秋），门罩砖雕、梁枋木雕与漏窗石雕精妙绝伦。',
    '婺源朱熹故里自古为徽饶古道咽喉，兼具徽州儒商之雅致与江右山居之灵秀，见证了赣皖两省一衣带水的建筑血脉交融。',
    '[{"label":"山居垂直利用","value":"底层堂屋+挑楼晒架"},{"label":"水院微气候","value":"四水归堂明塘蓄冷"},{"label":"赣皖匠艺结晶","value":"砖木石徽赣三雕"}]'::jsonb,
    'arch_huizhou_skywell'
),
(
    'jx_jingdezhen_kiln', 'JIANGXI', 6,
    '景德镇 · 浮梁昌江窑房里弄与红石商宅',
    '千年瓷都 · 窑作营造', '景德镇市', '景德镇御窑厂彭家弄 / 浮梁古县衙与瑶里古镇',
    '昌江河谷 · 窑火散热与梅雨通风区', 29.29, 117.21, TRUE, '#6F98A8',
    '/models/vernacular_ganpai_compound.glb', 'STACK_SKYWELL',
    '千年窑火昼夜逾 1300℃ 炙烤，工坊与匠户民居紧邻昌江码头，亟需高效排解窑区余热并防火防潮。',
    '民居沿昌江垂直方向辟狭长“窑砖里弄”（以废弃匣钵与老窑砖砌墙，多孔隔热且耐火绝佳），院内设赣北高瘦天井加速热压排风，正堂施宽大敞轩便于坯架阴干与瓷商议事。',
    '“匠从八方来，器成天下走”，景德镇将制瓷热工智慧反哺民居营造——匣钵墙与老窑砖的循环再生，更成为王澍与当代建筑师竞相致敬的东方可持续营造样本。',
    '[{"label":"瓷都独创墙材","value":"多孔废匣钵+老窑砖"},{"label":"街巷通风肌理","value":"垂直昌江引风里弄"},{"label":"天井核心职能","value":"拔风散热+阴干瓷坯"}]'::jsonb,
    'arch_ganpai_skywell'
)
ON CONFLICT (landmark_code) DO UPDATE SET
    scope = EXCLUDED.scope,
    sort_order = EXCLUDED.sort_order,
    name = EXCLUDED.name,
    school_badge = EXCLUDED.school_badge,
    province_or_city = EXCLUDED.province_or_city,
    location_detail = EXCLUDED.location_detail,
    climate_zone = EXCLUDED.climate_zone,
    lat = EXCLUDED.lat,
    lng = EXCLUDED.lng,
    is_jiangxi = EXCLUDED.is_jiangxi,
    accent_hex = EXCLUDED.accent_hex,
    glb_url = EXCLUDED.glb_url,
    physics_mode = EXCLUDED.physics_mode,
    pain_point = EXCLUDED.pain_point,
    architectural_solution = EXCLUDED.architectural_solution,
    cultural_story = EXCLUDED.cultural_story,
    key_metrics_json = EXCLUDED.key_metrics_json,
    deconstruct_code = EXCLUDED.deconstruct_code;

COMMIT;
