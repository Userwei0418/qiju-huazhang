-- ============================================================================
-- 栖居华章 (Qiju Huazhang) —— 07 百筑百器里程碑 · 十五座五朝传世名筑与江西十一地市满天星扩充包
-- 执笔：Antigravity（严守建筑史考据与古典文学笔触，支持无限次幂等重放）
-- 核心扩容：
--   1. 全站标准 .glb 模型由 82 套跃升至 100 套整（「百筑百器」数字遗产资产库）
--   2. arch_era_monument 扩容至 15 座（五大断代 × 每朝 3 座整栋代表巨构，涵盖宫殿、佛寺、木塔、砖塔、天坛圆殿、城楼、名楼、当代拱馆，共 60 处三维热点）
--   3. arch_atlas_landmark 扩容至 27 座：
--      · CHINA 全国总图 15 座（覆盖华北、三晋、胶东、江南、徽州、江右、闽西、闽南、岭南、巴蜀、大理白族、雪域西藏、丝路敦煌）
--      · JIANGXI 江西专题下钻 12 座（100% 全覆盖江西省全部 11 个设区市！）
--   4. user_island 样板群岛扩容至 16 座
-- ============================================================================

BEGIN;

-- ----------------------------------------------------------------------------
-- 1. 幂等升级 arch_era_monument 主键为 monument_code（支持每朝多座代表名筑）
-- ----------------------------------------------------------------------------
ALTER TABLE arch_era_monument ADD COLUMN IF NOT EXISTS monument_code VARCHAR(48);
ALTER TABLE arch_era_monument ADD COLUMN IF NOT EXISTS building_type VARCHAR(48) NOT NULL DEFAULT '殿堂宫室';
ALTER TABLE arch_era_monument ADD COLUMN IF NOT EXISTS sub_order INT NOT NULL DEFAULT 1;

UPDATE arch_era_monument SET monument_code = 'han_weiyang', building_type = '皇家宫阙', sub_order = 1 WHERE era_code = 'qinhan' AND monument_code IS NULL;
UPDATE arch_era_monument SET monument_code = 'tang_foguang', building_type = '佛寺大殿', sub_order = 1 WHERE era_code = 'tang' AND monument_code IS NULL;
UPDATE arch_era_monument SET monument_code = 'song_tengwang', building_type = '临江名楼', sub_order = 1 WHERE era_code = 'song' AND monument_code IS NULL;
UPDATE arch_era_monument SET monument_code = 'mingqing_taihe', building_type = '皇极宫殿', sub_order = 1 WHERE era_code = 'mingqing' AND monument_code IS NULL;
UPDATE arch_era_monument SET monument_code = 'modern_museum', building_type = '山水场馆', sub_order = 1 WHERE era_code = 'modern' AND monument_code IS NULL;

DO $$
DECLARE
    pk_col TEXT;
    pk_name TEXT;
BEGIN
    SELECT a.attname, c.conname INTO pk_col, pk_name
    FROM pg_constraint c
    JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = ANY(c.conkey)
    WHERE c.conrelid = 'arch_era_monument'::regclass AND c.contype = 'p'
    LIMIT 1;

    IF pk_col = 'era_code' THEN
        EXECUTE format('ALTER TABLE arch_era_monument DROP CONSTRAINT %I', pk_name);
        ALTER TABLE arch_era_monument ALTER COLUMN monument_code SET NOT NULL;
        ALTER TABLE arch_era_monument ADD CONSTRAINT arch_era_monument_pkey PRIMARY KEY (monument_code);
    END IF;
END $$;

-- 补入 10 座全新五朝传世名筑（连同既有 5 座，构成 5 朝 × 3 座 = 15 座整栋名筑矩阵！）
INSERT INTO arch_era_monument (
    monument_code, era_code, era_name, period_span, sort_order, sub_order, building_type,
    monument_name, location_label, scale_spec, glb_url, bbox_json,
    tagline, arch_essence, materials_struct,
    roof_badge, dougong_badge, courtyard_badge, deconstruct_code, hotspots_json
) VALUES
-- ==================== 先秦两汉（第 2、3 座）====================
(
    'han_watchtower_manor', 'qinhan', '先秦两汉 · 高台崇阙', '前 221 — 公元 220', 1, 2, '坞堡望楼',
    '东汉绿釉陶楼复原四合坞堡庄园（三重檐水榭望楼）',
    '河南淮阳 / 河北望都东汉建筑明器考证复原',
    '外筑夯土坞壁 · 前开阙门陂池 · 三层重檐绿釉望楼',
    '/models/monument_han_watchtower_manor.glb',
    '[5.20, 3.65, 5.00]'::jsonb,
    '据东汉随葬绿釉水榭陶楼一比一立体复原，呈现汉代豪强“前池后楼、凭栏射雁”的庄园气象。',
    '汉代木构虽已无地面遗存，但大量出土的东汉绿釉建筑明器为我们封存了两千年前的真实营造细节：外以夯土高垣围成防御“坞堡”，院内引活水成陂塘；主楼高达三至四层，层层施平坐腰檐与一斗二升/三升挑拱，栏角悬挑承露盘与弧形勾栏，印证了汉代多层木构楼阁与低温铅绿釉陶瓦工艺的早熟。',
    '夯土坞堡围垣 · 穿插木构平坐楼阁 · 低温翡翠绿釉筒瓦四阿顶',
    '三重檐四阿绿釉瓦顶',
    '层叠平坐一斗三升挑拱',
    '防御坞垣 + 庄园水榭陂塘',
    'arch_tang_dougong',
    '[
      {"id":"hw_roof","x":0.75,"y":3.35,"z":-0.45,"badge":"① 绿釉陶瓦","title":"东汉翡翠绿釉四阿顶","detail":"两汉已掌握低温铅绿釉琉璃烧造技艺，层叠四阿重檐既显庄园威仪，亦防水护木。"},
      {"id":"hw_balcony","x":0.75,"y":2.18,"z":0.35,"badge":"② 平坐腰檐","title":"三层平坐斗拱回廊","detail":"每层皆以一斗三升托出宽阔平坐回廊与卧棂栏杆，兼具登高警戒、藏书与宴饮观荷之用。"},
      {"id":"hw_pond","x":-0.85,"y":0.32,"z":0.55,"badge":"③ 庄园陂池","title":"坞内蓄水荷塘与理水","detail":"汉代庄园自给自足，院内必辟陂池养鱼植莲，既调节庭院温湿度，亦备战时汲水防火。"},
      {"id":"hw_gate","x":0.0,"y":1.15,"z":1.95,"badge":"④ 坞壁门楼","title":"高垣坞堡重檐门阙","detail":"两汉之际战乱频仍，世族聚族筑堡自卫，高耸夯土垣墙与门楼构成早期防御合院典范。"}
    ]'::jsonb
),
(
    'han_gaoyi_que', 'qinhan', '先秦两汉 · 高台崇阙', '前 221 — 公元 220', 1, 3, '石阙祠堂',
    '东汉四川雅安高颐双石阙与神道享堂（建安十四年遗珍）',
    '四川雅安雨城区 · 公元 209 年汉代仿木石构真迹',
    '神道辟邪石兽 · 重檐子母双石阙 · 五间汉代石祠享堂',
    '/models/monument_han_gaoyi_que.glb',
    '[5.40, 2.35, 5.00]'::jsonb,
    '中国现存最精美完整的汉代地面建筑实物，以坚硬红砂石毫厘毕现地摹刻出汉代木构斗拱与飞檐。',
    '东汉建安十四年（209）益州太守高颐墓前双阙，是研究秦汉木构的无价活化石：工匠以整块丹霞红砂石精雕出栌斗、纵横交互出跳拱、檐椽瓦当乃至车马画像；双阙夹神道而立，前蹲带翼石辟邪，后接汉代五间享堂祠院，将木构易朽之遗憾凝固为永恒石史。',
    '整石精雕仿木红砂岩 · 纵横叠涩出跳石斗拱 · 神道有翼辟邪石兽',
    '石雕仿木介字形四阿顶',
    '汉式纵横交互石雕斗拱',
    '神道石兽 + 子母双阙 + 享堂',
    'arch_tang_dougong',
    '[
      {"id":"gq_que","x":-1.42,"y":1.85,"z":0.95,"badge":"① 石雕木骨","title":"高颐母子双石阙真迹","detail":"母阙高耸、子阙相依，石壁满镌季札挂剑、高祖斩蛇等汉画像浮雕，是两汉地面建筑第一国宝。"},
      {"id":"gq_dougong","x":1.42,"y":1.65,"z":0.85,"badge":"② 汉拱化石","title":"石刻纵横叠跳斗拱层","detail":"阙顶之下忠实刻出汉代转角斗拱与阑额普拍枋关系，补齐了《考工记》至唐代木构间的关键缺环。"},
      {"id":"gq_bixie","x":-0.92,"y":0.52,"z":1.82,"badge":"③ 神道辟邪","title":"东汉有翼石辟邪瑞兽","detail":"神道入口左右蹲踞昂首振翼之石辟邪，线条雄浑矫健，开启中国陵庙神道石像生之先河。"},
      {"id":"gq_shrine","x":0.0,"y":1.35,"z":-1.15,"badge":"④ 汉祠享堂","title":"五间汉制祭祀享堂","detail":"阙后中轴升起宽敞享堂，疏朗梭柱配直坡四阿深檐，展现两汉祠庙端庄肃穆的礼祭空间。"}
    ]'::jsonb
),

-- ==================== 魏晋隋唐（第 2、3 座）====================
(
    'tang_daming_hanyuan', 'tang', '魏晋隋唐 · 豪劲大木', '220 — 907', 2, 2, '帝国朝堂',
    '唐长安大明宫含元殿复原群（三折龙尾道与翔鸾栖凤双阁）',
    '陕西西安龙首原 · 唐高宗龙朔三年（663）万国朝贺正殿',
    '十五米龙首原崇台 · 七十米三折龙尾道 · 飞廊翼护翔鸾栖凤双阁',
    '/models/monument_tang_daming_hanyuan.glb',
    '[6.20, 3.10, 5.40]'::jsonb,
    '“九天阊阖开宫殿，万国衣冠拜冕旒”——凭龙首原天然高坡筑三折龙尾道与双翼飞阁，铸就盛唐气象之巅。',
    '含元殿为盛唐长安大明宫第一正殿，傅熹年院士据考古遗址主持科学复原：大殿巧借龙首原高地筑起逾十米大台，台前垂落三条长达七十余米的“三折龙尾道”；主殿面阔十一间重檐庑殿，左右以凌空飞廊连接高耸的“翔鸾阁”与“栖凤阁”，呈U形双阙合抱之势，俯瞰万国使节拾级朝拜，恢弘气魄旷古绝今。',
    '龙首原包砖巨台 · 十一间重檐四阿大木架 · 凌空飞廊与双翼高阁',
    '盛唐重檐四阿庑殿顶 + 鎏金鸱尾',
    '巨型唐制铺作群与飞廊柱网',
    '三折龙尾道 + 翔鸾栖凤双翼阁',
    'arch_tang_dougong',
    '[
      {"id":"hy_main","x":0.0,"y":2.65,"z":-0.95,"badge":"① 万国正殿","title":"十一间重檐庑殿主殿与金鸱尾","detail":"屋面舒展如鹏翼垂天，正脊两端高耸逾三米的鎏金铜质鱼尾形鸱尾，威震四夷。"},
      {"id":"hy_wings","x":-2.28,"y":2.05,"z":0.85,"badge":"② 翔鸾栖凤","title":"双翼高台翔鸾阁与栖凤阁","detail":"主殿东西两侧各出飞廊连接高阁，与主殿共同围合成宏阔朝堂广场，是秦汉双阙向明清午门演变的枢纽。"},
      {"id":"hy_ramp","x":0.0,"y":0.62,"z":1.15,"badge":"③ 龙尾御道","title":"三折盘升“龙尾道”石陛","detail":"白居易诗云“风飘仙乐处处闻”，百官自丹凤门入，须循三折漫长龙尾石道仰望登朝，仪式张力登峰造极。"},
      {"id":"hy_corridor","x":2.22,"y":1.48,"z":-0.12,"badge":"④ 凌空飞廊","title":"高低错落转折飞廊","detail":"斜向与水平飞廊将十余米高差的主殿崇台与两翼楼阁有机咬合，展现盛唐建筑群卓越的立体组合艺术。"}
    ]'::jsonb
),
(
    'tang_dayanta', 'tang', '魏晋隋唐 · 豪劲大木', '220 — 907', 2, 3, '楼阁佛塔',
    '西安大慈恩寺大雁塔（玄奘法师督造七层方形楼阁砖塔）',
    '陕西西安曲江慈恩寺 · 唐永徽三年（652）至长安年间',
    '高敞砖石方台 · 七层逐层收分方形塔身 · 砖雕仿木柱枋叠涩檐',
    '/models/monument_tang_dayanta.glb',
    '[5.20, 4.85, 5.00]'::jsonb,
    '玄奘西行归国贮藏贝叶梵经之所，以刚健笔直的四方锥体廓线与砖砌仿木柱枋，立起盛唐佛塔的不朽丰碑。',
    '大雁塔初由玄奘法师亲自主持营建以尊藏天竺经像，武则天长安年间改建为七层方形楼阁式砖塔（通高 64.5 米）：塔身立于高逾四米的宽广方台之上，每层以青砖砌出清晰的仿木扁柱（隐出柱）、阑额与斗拱，塔檐采用简练有力的层层叠涩挑砖，四面各辟石门楣券龛（内存褚遂良《大唐三藏圣教序》碑），轮廓刚毅端庄，尽显唐人崇尚阳刚几何之美。',
    '青砖磨砖对缝筒体结构 · 砖砌隐出仿木扁柱阑额 · 叠涩挑檐配鎏金宝刹',
    '四角攒尖顶配鎏金相轮宝刹',
    '唐风隐出仿木扁柱与叠涩砖檐',
    '慈恩寺高敞方台 + 圣教序碑龛',
    'arch_tang_dougong',
    '[
      {"id":"dy_spire","x":0.0,"y":4.45,"z":-0.22,"badge":"① 塔顶宝刹","title":"四角攒尖顶与鎏金相轮宝珠","detail":"七层逐级呈棱锥线稳健收分，塔顶冠以覆钵、相轮与宝珠刹尖，直指苍穹。"},
      {"id":"dy_eave","x":0.85,"y":2.45,"z":0.55,"badge":"② 叠涩仿木","title":"青砖隐出扁柱与叠涩挑檐","detail":"不用寸木做外檐，而以青砖逐层向外挑出叠涩檐口、壁面浮雕仿木方形倚柱与阑额，浑朴刚劲。"},
      {"id":"dy_niche","x":0.0,"y":1.65,"z":0.78,"badge":"③ 四面券龛","title":"线刻佛像门楣与四面明窗","detail":"每层四面正中均辟砖券明窗，底层石门楣线刻盛唐殿堂图样，是考证初盛唐木构比例的一手铁证。"},
      {"id":"dy_base","x":0.0,"y":0.52,"z":1.55,"badge":"④ 雁塔题名","title":"慈恩高敞方台与进士题名处","detail":"唐代新科进士及第后必聚慈恩寺登塔留名（“雁塔题名”），使佛塔升华为盛唐文脉的精神地标。"}
    ]'::jsonb
),

-- ==================== 五代两宋（第 2、3 座）====================
(
    'song_yingxian_pagoda', 'song', '五代两宋 · 法式醇和', '907 — 1279', 3, 2, '纯木高塔',
    '山西应县佛宫寺释迦塔（世界最高最古纯木构八角楼阁塔）',
    '山西朔州应县 · 辽清宁二年（1056，与北宋仁宗同期）',
    '通高 67.31 米 · 明五暗四（九层结构） · 全塔 54 种斗拱博物馆',
    '/models/monument_song_yingxian_pagoda.glb',
    '[5.20, 4.75, 5.20]'::jsonb,
    '不用一颗铁钉、凭数万木构件咬合耸立近七十米，历经千年大震炮击而不倾，被梁思成叹为“鬼斧神工”。',
    '应县木塔建于公元 1056 年，是全世界现存最高、最古老的纯木结构楼阁式建筑：平面呈八角形，外观五层六檐（底层施副阶周匝重檐），实则每两明层之间均设一道坚固的“平坐暗层”，内部暗嵌斜撑木骨构成刚柔并济的双环筒体抗震巨构！全塔共用多达 54 种不同形制的斗拱，被建筑学界尊为当之无愧的“中国古代斗拱第一博物馆”。',
    '内外双槽八角纯木筒体 · 明五暗四夹层斜撑 · 54 种斗拱攒合 · 十米铁刹',
    '八角攒尖顶 + 副阶周匝六重飞檐',
    '全塔 54 种铺作（斗拱博物馆）',
    '下托外方内八角双层须弥石台',
    'arch_pavilion_section',
    '[
      {"id":"yx_spire","x":0.0,"y":4.35,"z":0.0,"badge":"① 铁刹避雷","title":"八角攒尖顶与十米仰月铁刹","detail":"塔顶高耸十余米锻铁宝刹，八条铁链系于八角脊端，兼具镇风配重与天然避雷针之奇效。"},
      {"id":"yx_anchen","x":0.88,"y":2.45,"z":0.88,"badge":"② 明五暗四","title":"平坐暗层与隐蔽斜撑抗震环","detail":"揭开外檐可见每层之间皆藏有一道刚性暗层斜撑桁架，正是木塔屹立 970 年不倒的结构奥秘。"},
      {"id":"yx_dougong","x":0.0,"y":1.65,"z":1.12,"badge":"③ 斗拱宝库","title":"54 种变幻莫测的宋辽铺作","detail":"从七铺作双抄双下昂到柱头攒尖，全塔汇聚 54 种功能各异的斗拱，冠绝天下木构。"},
      {"id":"yx_fujie","x":0.0,"y":0.88,"z":1.52,"badge":"④ 副阶周匝","title":"底层重檐“副阶周匝”与八角石基","detail":"底层外绕一圈回廊重檐以加宽底盘重心，下承上八角下四方巨石须弥台基，稳如泰山。"}
    ]'::jsonb
),
(
    'song_jinci_hall', 'song', '五代两宋 · 法式醇和', '907 — 1279', 3, 3, '祠庙飞梁',
    '太原晋祠圣母殿与鱼沼飞梁（北宋盘龙柱重檐歇山孤例）',
    '山西太原悬瓮山麓 · 北宋天圣年间（1023—1032）',
    '前跨十字石桥鱼沼飞梁 · 副阶周匝前廊深两间 · 八尊北宋木雕盘龙柱',
    '/models/monument_song_jinci_hall.glb',
    '[5.60, 2.85, 5.40]'::jsonb,
    '殿前碧泉架起中国最早十字立交石桥“鱼沼飞梁”，前廊八根怒目盘龙木柱与柔和宋式反宇交相辉映。',
    '晋祠圣母殿是北宋《营造法式》颁行前夕最纯正的宋代殿堂代表作：大殿大胆采用“减柱造”将前廊进深扩至两间，令殿前无比轩敞；前檐八根廊柱各雕一条矫健木质蟠龙，乃中国现存最早的木雕盘龙柱；外檐柱侧脚与角柱生起极为显著，屋顶覆翠绿琉璃剪边灰瓦，翼角柔和反宇；殿前更有北宋“鱼沼飞梁”十字形跨水石桥直通献殿，宛如大鸟展翼凌波。',
    '北宋副阶周匝减柱厅堂木架 · 前檐八尊木雕盘龙柱 · 十字跨水石桥鱼沼飞梁',
    '宋式重檐歇山绿琉璃剪边顶',
    '上昂与下昂并施（北宋醇和铺作）',
    '鱼沼碧泉 + 十字形石构飞梁',
    'arch_pavilion_section',
    '[
      {"id":"jc_roof","x":0.0,"y":2.52,"z":-0.88,"badge":"① 宋韵反宇","title":"绿琉璃剪边重檐歇山反宇顶","detail":"屋面凹曲流畅柔美，檐口随角柱生起划出微笑般的柔和弧线，尽显宋代审美之雅致醇和。"},
      {"id":"jc_dragon","x":0.56,"y":1.18,"z":0.12,"badge":"② 盘龙廊柱","title":"前廊八尊北宋木雕蟠龙柱","detail":"突破《营造法式》常规，八条木雕苍龙盘绕前檐柱身昂首吟啸，历经千年仍鳞爪飞扬。"},
      {"id":"jc_bridge","x":0.0,"y":0.42,"z":1.28,"badge":"③ 鱼沼飞梁","title":"天下孤例十字水桥“鱼沼飞梁”","detail":"方池清泉之中立三十四根八角石柱，承托南北直通、东西展翼的十字石桥，被梁思成誉为古代立交桥鼻祖。"},
      {"id":"jc_tree","x":-2.15,"y":0.95,"z":-0.45,"badge":"④ 周柏晋水","title":"千年周柏与山水祠苑格局","detail":"突破僵硬对称，古柏、难老泉水与宋代殿宇自然相融，开创祠庙园林化之典范。"}
    ]'::jsonb
),

-- ==================== 元明清（第 2、3 座）====================
(
    'mingqing_qiniandian', 'mingqing', '元明清 · 官式斗口与样式雷', '1271 — 1911', 4, 2, '皇家祭坛',
    '北京天坛祈年殿（三台汉白玉祈谷坛 · 三重檐蓝琉璃攒尖圆殿）',
    '北京天坛北垣 · 明永乐始建 / 清光绪江西永修样式雷烫样重修',
    '三层圆形汉白玉坛基 · 二十八楠木天象柱网 · 三重青蓝琉璃鎏金宝顶',
    '/models/monument_mingqing_qiniandian.glb',
    '[5.60, 4.05, 5.60]'::jsonb,
    '以二十八根楠木巨柱对应四季、十二月与十二时辰，三重深蓝琉璃圆檐如苍穹垂覆，更是江西“样式雷”传世烫样之冠。',
    '天坛祈年殿是中国礼制宇宙观与木构几何学的绝唱：下承三层洁白汉白玉圆形祈谷坛，全殿无大梁长檩、无一寸铁钉，纯靠内圈四根“龙井柱”（象四季）、中圈十二根金柱（象十二月）、外圈十二根檐柱（象十二时辰，合二十四节气）及层层斗拱托起高 38 米的三重檐圆形攒尖巨顶；满覆象征蓝天的青蓝琉璃瓦。光绪十五年雷击焚毁后，正是凭江西永修“样式雷”家族保存的精细立体烫样得以丝毫不差复原！',
    '二十八柱天象圆形纯木架 · 三重檐青蓝琉璃瓦圆攒尖顶 · 三层汉白玉圆形祈谷坛',
    '三重檐青蓝琉璃攒尖金顶',
    '清官式溜金斗拱层叠托檐',
    '三层汉白玉圆坛（天圆地方）',
    'arch_siheyuan_chuihua',
    '[
      {"id":"qn_top","x":0.0,"y":3.75,"z":0.0,"badge":"① 象天蓝瓦","title":"三重青蓝琉璃圆檐与鎏金宝顶","detail":"自明嘉靖起三层屋檐一统改为象征皇天上帝的深蓝琉璃瓦，冠以硕大鎏金宝顶，轮廓崇高纯净。"},
      {"id":"qn_pillars","x":0.42,"y":1.85,"z":0.42,"badge":"② 天象柱网","title":"4+12+12 二十八宿节气楠木柱","detail":"揭顶可见中心四根通天龙井柱与内外二十四根金柱檐柱，将中国历法二十四节气化为真实承重结构。"},
      {"id":"qn_tangyang","x":1.18,"y":1.82,"z":0.65,"badge":"③ 样式雷魂","title":"永修“样式雷”祈年殿立体烫样","detail":"中国国家博物馆与故宫现存多具清代雷氏家族精制的祈年殿楠木烫样，一榫一卯皆可拆解，助光绪大修完璧重生。"},
      {"id":"qn_altar","x":0.0,"y":0.52,"z":1.95,"badge":"④ 祈谷圆坛","title":"三层汉白玉雕栏圆形祈谷坛","detail":"坛面块数、栏板望柱皆合“九”之阳数极制，洁白石坛衬托深蓝圆殿恍若浮于云端。"}
    ]'::jsonb
),
(
    'mingqing_belltower', 'mingqing', '元明清 · 官式斗口与样式雷', '1271 — 1911', 4, 3, '中轴城楼',
    '明代西安钟楼（四方十字券洞城台 · 重檐三滴水四角攒尖楼阁）',
    '陕西西安四街交汇城心 · 明洪武十七年（1384）官式城楼孤冠',
    '九米青砖四通十字券洞高台 · 重檐三滴水翠绿琉璃剪边金顶',
    '/models/monument_mingqing_belltower.glb',
    '[5.40, 4.20, 5.40]'::jsonb,
    '雄踞古城东西南北四条大街十字轴心，下辟四方券洞通车马，上起“重檐三滴水”描金彩画飞阁，晨钟暮鼓统摄全城。',
    '西安钟楼是中国现存体量最大、形制最完备的明代城市中心钟楼：底座为边长 35.5 米的青砖包砌高台，四面正中贯通高大砖石拱券门洞，令全城四方车马穿台而过；台顶木楼外观三层重檐（“重檐三滴水”），实为两层暗藏结构，四角攒尖顶覆深绿琉璃瓦并冠以真金包裹的“金顶”，檐下旋子彩画与金琐菱花隔扇流光溢彩，西北角高悬唐代景云铜钟摹本。',
    '四向十字砖石筒拱高台 · 明代官式重檐三滴水木楼 · 绿琉璃瓦裹金攒尖宝顶',
    '明式重檐三滴水四角攒尖金顶',
    '明初醇厚斗拱配和玺旋子彩画',
    '四通十字券洞青砖城台',
    'arch_siheyuan_chuihua',
    '[
      {"id":"bt_crown","x":0.0,"y":3.88,"z":0.0,"badge":"① 真金宝顶","title":"四角攒尖绿琉璃顶与包金宝顶","detail":"顶层四坡交汇于内裹桐木、外贴真金箔的鎏金宝顶，与深绿琉璃瓦屋面形成华贵夺目的明代皇家色彩。"},
      {"id":"bt_eaves","x":0.95,"y":2.68,"z":0.95,"badge":"② 三滴水制","title":"“重檐三滴水”层叠飞檐雨帘","detail":"三层屋檐逐级内收，降雨时雨水自上而下三次跌落如珠帘垂挂，故名“三滴水”。"},
      {"id":"bt_bell","x":-1.38,"y":1.58,"z":1.38,"badge":"③ 景云晨钟","title":"台角高悬“天下第一名钟”","detail":"高台西北角悬巨型青铜大钟，古时“晨钟暮鼓”报时定更，声闻数十里。"},
      {"id":"bt_vault","x":0.0,"y":0.62,"z":1.82,"badge":"④ 十字城台","title":"贯通全城四街的十字砖石券洞","detail":"四面券洞正对东南西北四门大街，以一座高楼锁钥整座棋盘格礼制都城的空间几何中心。"}
    ]'::jsonb
),

-- ==================== 近现代与当代（第 2、3 座）====================
(
    'modern_jingdezhen_vault', 'modern', '近现代与当代 · 东方地域转译', '1920s — 至今', 5, 2, '★江右当代地标',
    '江西景德镇御窑博物馆（老窑砖双曲抛物线拱壳群院落）',
    '江西景德镇珠山御窑厂遗址 · 当代中国地域主义建筑世界大奖杰作',
    '八座尺度各异双曲红窑砖拱壳 · 窑渣再生砌体 · 下沉明代御窑遗迹水院',
    '/models/monument_modern_jingdezhen_vault.glb',
    '[5.80, 1.95, 5.20]'::jsonb,
    '汲取景德镇千年柴烧“挛窑”砖拱基因，以回收老窑砖砌筑轻盈双曲拱壳，让当代建筑从江西红土地里自然生长。',
    '由朱锫主持设计的景德镇御窑博物馆，是当代中国建筑摆脱西方玻璃幕墙同质化、回归本土工匠基因的世界级范本：设计以景德镇传统蛋形柴窑（镇窑）的“无模数砖拱（挛窑）”为原型，采集当地拆窑废弃的老红砖与新烧窑砖混合砌筑在混凝土薄壳两侧，生成八座高低错落的双曲抛物线拱筒；拱端敞开将明代御窑遗址、下沉水院与珠山龙珠阁框入画卷，实现了江右窑作智慧的当代涅槃。',
    '新老景德镇再生红窑砖双曲薄壳拱 · 混凝土张弦肋拱 · 覆水御窑考古遗址院落',
    '双曲抛物线再生红窑砖拱壳',
    '现代无柱薄壳张弦拱结构',
    '下沉御窑遗址坑 + 镜面理水水院',
    'arch_ganpai_skywell',
    '[
      {"id":"jd_vault","x":0.35,"y":1.58,"z":0.15,"badge":"① 挛窑拱壳","title":"双曲抛物线红砖拱筒群","detail":"脱胎于景德镇千年柴窑“挛窑”营造法，双向微曲的砖拱拥有极高结构刚度，内部无一根立柱而深邃神圣。"},
      {"id":"jd_brick","x":-0.85,"y":1.22,"z":-0.65,"badge":"② 老砖重生","title":"回收柴窑老窑砖与窑渣肌理","detail":"每一块带着千年窑火釉斑与烟熏痕迹的废旧老窑砖被重新砌入墙拱，封存着半部景德镇制瓷记忆。"},
      {"id":"jd_ruin","x":0.65,"y":0.32,"z":1.35,"badge":"③ 遗址共生","title":"拱下直视明清御窑考古探方","detail":"建筑顺应地下古窑遗址走势轻盈避让，游人步入拱廊即可俯瞰真实的明代御窑残片地层。"},
      {"id":"jd_water","x":-1.15,"y":0.22,"z":0.55,"badge":"④ 拱影映水","title":"半月形镜池倒映双曲砖拱","detail":"拱端半圆开口倒映于浅池静水之中，合成圆满窑膛光环，夏季江风携水汽穿拱而过清凉宜人。"}
    ]'::jsonb
),
(
    'modern_crown_pavilion', 'modern', '近现代与当代 · 东方地域转译', '1920s — 至今', 5, 3, '现代巨构',
    '现代“东方之冠”巨型层叠钢构斗拱国家馆（何镜堂团队代表作）',
    '上海浦东世博轴心 · 当代大国纪念性大跨度斗拱转译经典',
    '四根巨型核心筒立柱抬升 · 56 根钢箱梁层叠九宫出跳 · 城市架空九州清晏台',
    '/models/monument_modern_crown_pavilion.glb',
    '[5.80, 3.55, 5.60]'::jsonb,
    '将传统木构小小一攒“斗拱”放大百倍化作七十米巨型钢桁架层叠悬挑，以现代钢铁工业语汇重塑盛唐般雄浑冠冕。',
    '以何镜堂院士领衔设计的中国馆“东方之冠”，开创了传统大木符号向超大型现代公共钢结构转译的标志性路径：底层以四根混凝土巨型筒柱将主体高高托起，释放出宽广荫凉的架空“九州清晏”市民山水基座；上部由 56 根涂装七种阶梯“故宫红”的大跨度钢箱梁纵横交叠、逐层向外悬挑出跳，把中国独有的“斗拱层叠力学”直接转化为整座建筑的真实承重骨架与遮阳生态屋盖。',
    '四巨柱核心筒支承 · 56 根大跨度箱形钢梁九宫叠挑 · 七色渐变中国红氟碳铝板',
    '层叠悬挑九宫格采光屋顶花园',
    '巨尺度现代钢桁架结构斗拱',
    '底层全架空“九州清晏”山水广场',
    'arch_tang_dougong',
    '[
      {"id":"cp_crown","x":0.0,"y":3.35,"z":0.0,"badge":"① 钢骨斗拱","title":"56 根巨型钢箱梁层叠悬挑冠冕","detail":"不再把斗拱当作檐下装饰挂件，而是将“纵横穿插、逐层出跳”法则放大为整栋场馆的大跨度钢桁架体系。"},
      {"id":"cp_red","x":1.45,"y":2.55,"z":1.45,"badge":"② 七阶华红","title":"由外及内七色退晕“故宫红”","detail":"历经数百次色彩试验，外明内暗搭配七种不同明度的中国红肌理板，令巨型体量在阳光下层次分明而不压抑。"},
      {"id":"cp_shade","x":-1.35,"y":2.05,"z":1.35,"badge":"③ 自遮阳腔","title":"倒金字塔层叠自遮阳节能体系","detail":"上宽下窄的层叠挑檐如盛唐深檐般阻绝盛夏高角度烈日，底层架空广场形成天然拔风冷岛。"},
      {"id":"cp_plaza","x":0.0,"y":0.42,"z":1.85,"badge":"④ 九州清晏","title":"架空巨柱下的东方山水基座","detail":"四柱高抬释放出全天候遮阴避雨的公共庆典台基与理水镜池，呼应古代“高台明堂”礼制空间。"}
    ]'::jsonb
)
ON CONFLICT (monument_code) DO UPDATE SET
    era_code = EXCLUDED.era_code,
    era_name = EXCLUDED.era_name,
    period_span = EXCLUDED.period_span,
    sort_order = EXCLUDED.sort_order,
    sub_order = EXCLUDED.sub_order,
    building_type = EXCLUDED.building_type,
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
-- 2. 横向地域扩容：全国七大分区 15 座整栋民居 + 江西省 11 地市 100% 全覆盖（12 座赣鄱地标）
-- ----------------------------------------------------------------------------
INSERT INTO arch_atlas_landmark (
    landmark_code, scope, sort_order, name, school_badge, province_or_city, location_detail,
    climate_zone, lat, lng, is_jiangxi, accent_hex, glb_url, physics_mode,
    pain_point, architectural_solution, cultural_story, key_metrics_json, deconstruct_code
) VALUES
-- ==================== 新增全国地域代表院落 (CHINA 第 10~15 座) ====================
(
    'cn_minnan_redbrick', 'CHINA', 10,
    '闽南 · 泉州“皇宫起”红砖燕尾脊古厝',
    '闽南海洋红砖厝', '福建省', '泉州鲤城 / 晋江五店市 / 漳州蔡氏古民居',
    '夏热冬暖 · 东南沿海强台风盐雾区', 24.87, 118.67, FALSE, '#C84B36',
    '/models/vernacular_minnan_redbrick.glb', 'VENTURI_ALLEY',
    '面朝台湾海峡强台风与高盐海雾侵蚀频仍，夏秋湿热暴晒，普通白灰粉墙极易剥落霉变。',
    '以高温烧结、致密抗盐碱的胭脂红砖与泉州花岗白石砌筑“出砖入石”镜面厚墙，百年海风吹袭愈发鲜亮；正门内退辟“凹寿”门厅聚风遮阳，三间张配左右“双护龙”形成纵深导风冷巷；正脊两端高高翘起双叉“燕尾脊”并以嵌瓷灰塑压脊抗御十二级台风。',
    '海上丝绸之路起点泉州将中原官式“皇宫起”大厝与海洋红砖美学完美熔铸，其燕尾飞脊跨海东传台湾与南洋华人聚落，成为闽台同根的鲜明建筑图腾。',
    '[{"label":"抗盐雾墙体工艺","value":"红砖镜面+出砖入石"},{"label":"防台风屋脊形制","value":"双叉燕尾脊嵌瓷压顶"},{"label":"门厅纳凉构造","value":"凹寿门廊聚风遮阳"}]'::jsonb,
    'arch_pavilion_section'
),
(
    'cn_yunnan_bai', 'CHINA', 11,
    '滇西 · 大理白族“三坊一照壁”水墨院落',
    '苍洱白族彩绘院', '云南省', '大理喜洲古镇严家大院 / 双廊周城白族村落',
    '高原温和 · 苍山强西风与高紫外线区', 25.84, 100.13, FALSE, '#9AB8C8',
    '/models/vernacular_yunnan_bai.glb', 'SOLAR_COURTYARD',
    '海拔两千米高原紫外线极强，且苍山峡谷终年盛行强劲西风（“下关风”），冬季清晨寒凉。',
    '坐西朝东背靠苍山以厚实后墙挡住凛冽西风；主房与南北两耳坊围成三面楼居（“三坊”），正东面不建高房而立一座雪白高耸的三滴水“一照壁”——每日午后斜阳射向东照壁，洁白石灰墙面如巨型反光板将柔和漫射暖光均匀反射回正房满堂！',
    '白族工匠善治水墨青花壁画、苍山点苍石镶嵌与精巧木雕格子门，将中原合院礼制与高原风向光学推演结合得妙到毫巅。',
    '[{"label":"高原光学黑科技","value":"正东白照壁漫反射补光"},{"label":"御风朝向法则","value":"背苍山挡西风坐西朝东"},{"label":"延伸合院格局","value":"三坊一照壁·四合五天井"}]'::jsonb,
    'arch_moon_gate_wall'
),
(
    'cn_tibet_dzong', 'CHINA', 12,
    '雪域 · 拉萨藏式梯形收分白墙红宫碉房',
    '青藏高原石木宗堡', '西藏自治区', '拉萨河谷八廓街古院 / 江孜山南藏式庄园宗堡',
    '高寒缺氧 · 强日照昼夜悬殊干冷区', 29.65, 91.13, FALSE, '#B83A32',
    '/models/vernacular_tibet_dzong.glb', 'THERMAL_VAULT',
    '海拔 3650 米高寒严冬漫长、昼夜温差近 20℃、木材匮乏，唯独全年日照高达 3000 小时（日光城）。',
    '就地取材以花岗片石砌筑下厚（逾 1 米）上薄、外墙内倾收分的梯形“碉房”承重巨墙，抗震稳固且蓄热极强；南向辟大窗并外涂吸热黑色牛毛框边（“黑框蓄暖”），北墙仅留极小气孔；平屋顶夯打致密“阿嘎土”，女儿墙压一圈绛红“白玛草”既减轻顶层荷载又防冻酥裂。',
    '白石下墙、绛红白玛草腰带与汉藏合璧的鎏金铜瓦歇山金顶在雪域蓝天下壮丽夺目，见证自唐文成公主入藏以来汉藏匠艺的千年共鸣。',
    '[{"label":"梯形石墙底厚","value":"100~140 cm 蓄热抗震"},{"label":"黑框梯形南窗","value":"黑色吸热框截获高原阳光"},{"label":"女儿墙轻质奇材","value":"柽柳枝染红“白玛草”"}]'::jsonb,
    'arch_tang_dougong'
),
(
    'cn_dunhuang_cliff', 'CHINA', 13,
    '丝路 · 敦煌莫高窟依崖多檐木构飞阁',
    '河西丝路石窟崖阁', '甘肃省', '敦煌鸣沙山东麓莫高窟九层楼（第 96 窟北大像）',
    '极旱荒漠 · 戈壁风沙酷暑严寒区', 40.04, 94.80, FALSE, '#C89B62',
    '/models/vernacular_dunhuang_cliff.glb', 'THERMAL_VAULT',
    '年均降水不足 40mm 而蒸发量高达 2400mm，戈壁狂风飞沙走石，砾岩断崖内三十米泥塑大佛亟需遮护。',
    '依傍鸣沙山垂直砾岩断崖凿石插梁，由下至上层层垒起依山附崖的多重朱红木构飞檐楼阁（“崖阁”）：深厚岩体提供恒温恒湿热质量，外部多层挑檐严密阻隔戈壁流沙与刺眼直射光，并通过每层明窗将柔和散射光分级导入幽深石窟佛面。',
    '敦煌壁画中保存了自北魏、隋唐至五代宋初数百座珍贵古建图像，正是当年梁思成按图索骥寻获五台山佛光寺唐代木构的“藏宝图”！',
    '[{"label":"年均荒漠降水量","value":"仅 39 mm 极旱区"},{"label":"崖体热工协同","value":"恒温砾岩窟+外挂多檐木阁"},{"label":"古建史学价值","value":"唐宋建筑壁画活字典"}]'::jsonb,
    'arch_tang_dougong'
),
(
    'cn_shandong_seaweed', 'CHINA', 14,
    '胶东 · 荣成虎皮石墙高脊海草房渔院',
    '胶东半岛海洋生态宅', '山东省', '威海荣成宁津东楮岛 / 烟台长岛百年海草渔村',
    '寒冷季风 · 黄渤海强海风冻融区', 37.16, 122.42, FALSE, '#7E8C82',
    '/models/vernacular_shandong_seaweed.glb', 'THERMAL_VAULT',
    '三面临海冬季西北寒潮裹挟暴雪呼啸，夏季海雾潮湿含盐，普通瓦片极易被狂风掀翻或冻裂。',
    '外墙用乱石错缝砌成厚重防风的“虎皮石墙”；屋顶以 50°–60° 超陡坡木椽作骨，层层苫盖生长于浅海、富含胶质与卤盐的野生大叶海藻（“海草”），厚度逾一米并罩渔网防风——松软多孔的海草层热阻极高且天然阻燃、防虫抗腐，历经百年海风严霜而冬暖夏凉。',
    '与南方干栏竹楼、西北黄土窑洞并称为中国民间“零碳原生态建筑”三大绝唱，尽显先民取之沧海、顺天应时的朴素生态智慧。',
    '[{"label":"海草苫顶厚度","value":"100+ cm 多孔保温层"},{"label":"排雪抗风屋坡","value":"60° 高耸饱满圆脊"},{"label":"天然海洋特性","value":"含卤盐阻燃防虫百年不腐"}]'::jsonb,
    'arch_siheyuan_chuihua'
),
(
    'cn_jingdezhen_kiln', 'CHINA', 15,
    '瓷都 · 景德镇御窑双曲红砖拱与匣钵里弄',
    '★ 江右窑作营造C位', '江西省', '景德镇珠山御窑厂 / 浮梁瑶里与彭家弄窑坊群',
    '夏热冬冷 · 昌江河谷千年窑火散热区', 29.29, 117.21, TRUE, '#B84A35',
    '/models/monument_modern_jingdezhen_vault.glb', 'STACK_SKYWELL',
    '全城数百座柴窑昼夜 1300℃ 高温焙烧，夏季叠加鄱阳湖盆地酷暑，排热、防火与瓷坯恒湿阴干成为生存命脉。',
    '传统匠户独创以淘汰的多孔耐火黏土“匣钵”与老窑砖垒砌隔热防火山墙，辟垂直于昌江的狭长“冷风里弄”抽吸江面凉风；当代御窑博物馆更承袭柴窑“无模数挛窑双曲砖拱”绝技，以再生老窑砖筑起贯通水院的呼吸式拱廊。',
    '从宋真宗赐名景德镇至当代世界建筑大奖，江西瓷都将“火与土”的热工智慧发挥到极致，与抚州赣派、赣南围屋共筑江右营造三足鼎立之势。',
    '[{"label":"瓷都再生墙材","value":"1300℃ 耐火废匣钵+老窑砖"},{"label":"标志拱壳原型","value":"景德镇蛋形柴窑“挛窑”"},{"label":"街巷微气候","value":"垂直昌江引风散热里弄"}]'::jsonb,
    'arch_ganpai_skywell'
),

-- ==================== 补齐江西省 11 地市满天星（JIANGXI 第 7~12 座，实现 11 市 100% 全覆盖！）====================
(
    'jx_jian_meibei', 'JIANGXI', 7,
    '吉安 · 庐陵渼陂古村永慕堂红石鳌鱼脊宗祠',
    '文章节义之邦 · 庐陵宗祠', '吉安市', '吉安青原区文陂镇渼陂古村 / 白鹭洲书院',
    '吉泰盆地 · 赣江中游酷暑雷雨区', 27.11, 114.99, TRUE, '#C85A48',
    '/models/vernacular_jian_ancestral.glb', 'STACK_SKYWELL',
    '吉泰盆地三面环山夏季酷热聚温，赣江支流富水汛期湍急，千人大族聚居亟需恢弘通风之礼祭核心。',
    '祠前开挖半月形“泮池”蓄洪降温，正门高筑气势如虹的三间四柱牌楼式丹霞红石门楼，屋脊两端昂首高翘“鳌鱼吞脊”避火镇水；堂内立数十根合抱红石梭柱与巨硕杉木抬梁，前后宽深天井贯通穿堂江风，盛夏千人议事而凉爽通透。',
    '“一门三进士，隔河两宰相”——吉安（古庐陵，欧阳修、文天祥、杨万里故里）拥有渼陂、钓源、燕坊等庞大赣派祠堂群，将江右宗族礼乐推向巅峰。',
    '[{"label":"庐陵标志屋脊","value":"高翘鎏金鳌鱼吞脊"},{"label":"理水防灾前庭","value":"半月泮池蓄水降温"},{"label":"古村祠堂密度","value":"渼陂现存 367 栋明清古建"}]'::jsonb,
    'arch_ganpai_skywell'
),
(
    'jx_yingtan_tianshi', 'JIANGXI', 8,
    '鹰潭 · 龙虎山嗣汉天师府丹漆皇家道宫',
    '丹霞仙境 · 江南道教祖庭', '鹰潭市', '鹰潭贵溪上清古镇（面临泸溪河、背倚龙虎丹霞山）',
    '信江丹霞河谷 · 湿润山风微气候', 28.24, 117.03, TRUE, '#B2352B',
    '/models/vernacular_yingtan_tianshi.glb', 'SOLAR_COURTYARD',
    '地处武夷山北麓丹霞溪谷，春夏多雨湿润，作为敕建天师王府须兼顾北方皇家官式威仪与江南防潮通风。',
    '依“前朝后寝、八卦九宫”格局沿泸溪河北岸铺展，高筑朱红宫墙御湿防涝，中庭以花岗白石精铺大型太极八卦丹墀排泄山雨，主殿采用江南罕见的官式抬梁大木配翠绿琉璃剪边歇山顶，院植千年古樟遮阴驱虫、涵养清气。',
    '鹰潭龙虎山为中国道教发源地，天师府自明太祖敕建以来融合京师王府丹楹绿瓦与江右天井回廊，是江西境内极具辨识度的官式宗教府第建筑群。',
    '[{"label":"院落空间哲理","value":"九宫八卦丹墀中轴制"},{"label":"官民融合形制","value":"皇家朱墙绿瓦+江右回廊"},{"label":"生态微气候","value":"背丹霞山·面泸溪水·植古樟"}]'::jsonb,
    'arch_siheyuan_chuihua'
),
(
    'jx_yichun_qiaolou', 'JIANGXI', 9,
    '宜春 · 唐代袁州谯楼（中国现存最古测时天文台城）',
    '唐韩愈遗泽 · 千年测时谯楼', '宜春市', '宜春袁州区鼓楼路（唐元和十四年 · 819 年始建）',
    '赣西丘陵 · 秀江河谷温润季风区', 27.80, 114.39, TRUE, '#C69755',
    '/models/monument_mingqing_belltower.glb', 'SOLAR_COURTYARD',
    '古代州城街巷稠密木屋林立，观测天象授时、铜壶滴漏恒温防冻与全城火警瞭望均依赖高耸稳固的中心台楼。',
    '利用天然红砂岩高阜包砌青砖巨台，下辟拱券门洞贯通南北街市，上建重檐歇山过街木楼；厚重砖石台心设恒温暗室安置“夜天池日天池”四级铜壶滴漏与浑天仪，顶层四面敞窗登高望远，集观象、授时、报更、镇城四职于一身。',
    '唐元和十四年大文豪韩愈任袁州刺史时亲倡修筑，历经宋明重修延续一千二百年，是中国现存最早集测时、候气、司辰于一体的地方科学建筑瑰宝！',
    '[{"label":"始建历史纪年","value":"唐元和十四年（819）"},{"label":"科技建筑定位","value":"中国现存最古地方天文谯楼"},{"label":"核心报时仪器","value":"四级恒温铜壶滴漏与铁鼓"}]'::jsonb,
    'arch_siheyuan_chuihua'
),
(
    'jx_pingxiang_anyuan', 'JIANGXI', 10,
    '萍乡 · 安源张家大屋“十井二十四厅”防御庄园',
    '湘赣门户 · 十井庄园', '萍乡市', '萍乡安源镇张家湾 / 莲花县棋盘山客家赣派交融区',
    '罗霄山脉北段 · 湘赣山地多雨湿润区', 27.62, 113.85, TRUE, '#6F98A8',
    '/models/vernacular_hakka_weiwu_full.glb', 'NINE_WELLS_MATRIX',
    '扼守湘赣两省咽喉崇山峻岭，山雨绵密、林湿雾重，大家族合居既需严密防卫又忌深宅阴湿。',
    '融合赣派高耸封火墙、客家多井矩阵与湘东穿斗木构：外围筑双层青砖防御高墙与转角望楼，内辟十口大小错落的红石采光天井串联二十四座厅堂（“十井二十四厅”），井底暗渠彼此连通直排山溪，确保百间大屋雨停地干、八面来风。',
    '萍乡地处吴楚咽喉，既是近代安源工业遗产重镇，其乡土大屋更生动展现了赣派天井民居向西与湖湘建筑、向南与客家围屋交汇演进的地域过渡谱系。',
    '[{"label":"复合院落矩阵","value":"十井二十四厅棋盘网"},{"label":"湘赣交融特征","value":"赣派封火墙+客家转角望楼"},{"label":"地下排洪工程","value":"十井贯通红石暗渠网"}]'::jsonb,
    'arch_hakka_weiwu'
),
(
    'jx_xinyu_wannian', 'JIANGXI', 11,
    '新余 · 分宜明代十一孔万年石拱桥与介桥祠宅',
    '天工开物著书地 · 明代石拱巨桥', '新余市', '新余分宜县袁河古渡（明嘉靖三十五年 · 1556）& 介桥古村',
    '袁河平原 · 赣西水网洪泛季风区', 27.81, 114.93, TRUE, '#8FAEA8',
    '/models/vernacular_xinyu_bridge_clan.glb', 'WATER_PAVILION',
    '袁河春夏山洪暴涨水流湍急，木浮桥屡建屡毁，两岸村镇商旅亟需可抵御百年洪峰的永久跨江通衢。',
    '采千钧花岗麻石横向并列砌筑十一孔连拱巨桥（全长 384 米），每座桥墩迎水面皆精雕锐利三角形“分水金刚尖”劈开激流巨木，墩上悬挑石兽镇水，桥心曾设凌波桥亭供行人避雨纳凉，与北岸介桥古村严氏明代宗祠隔水相望。',
    '新余分宜正是明代宋应星任教谕并撰写世界科技百科全书《天工开物》之地！万年桥的力学分水尖与古村砖木技艺，恰是《天工开物》江右工匠精神的实体见证。',
    '[{"label":"明代石桥宏制","value":"十一孔花岗石连拱（384m）"},{"label":"抗洪流体构造","value":"迎水菱形分水金刚尖"},{"label":"江右科技文脉","value":"宋应星《天工开物》成书地"}]'::jsonb,
    'arch_pavilion_section'
),
(
    'jx_jiujiang_yangshilei', 'JIANGXI', 12,
    '九江永修 · 清代皇家掌案“样式雷”梅棠祖居烫样馆',
    '★ 世界记忆遗产 · 样式雷桑梓', '九江市', '九江永修县梅棠镇新庄村雷氏宗祠与祖居群',
    '鄱阳湖西岸 · 修河平原水乡区', 29.02, 115.81, TRUE, '#E2B45A',
    '/models/vernacular_ganpai_compound.glb', 'STACK_SKYWELL',
    '修河下游平原水汽氤氲、夏暑蒸腾，工匠世家世代研习大木作与纸木模型，对居室采光防潮与木作精度要求极苛。',
    '采用标准赣北素砖黛瓦三进天井堂屋，天井宽窄合度引入柔和北向天光以利精细绘算图档；堂内梁枋榫卯严丝合缝，一梁一柱皆是雷氏子弟北上京师执掌清廷工部样式房前的启蒙实训场。',
    '自康熙二十二年雷发达（1619—1693）应募入京修缮太和殿起，永修雷氏八代掌管皇家设计两百年，留下两万件《样式雷图档》与可揭顶拆解的“立体烫样”——这正是《栖居华章》三维解构与微缩筑岛的直系文化母体！',
    '[{"label":"世界遗产名录","value":"UNESCO《世界记忆名录》"},{"label":"皇家掌案传承","value":"永修雷氏一门八代两百年"},{"label":"传世核心绝技","value":"1:100 楠木宣纸揭顶烫样"}]'::jsonb,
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

-- ----------------------------------------------------------------------------
-- 3. 万家雅集样板群岛扩容：新增 7 座多元地域与当代户型样板岛（全站达 16 座群岛）
-- ----------------------------------------------------------------------------
INSERT INTO user_island (
    id, user_id, author_name, title, subtitle, mode, palette_code, solar_term, solar_hour, area_sqm,
    scene_json, story_note, audit_status, like_count, fork_count
) VALUES
(
    10, 2, '庐陵筑客·怀远', '108㎡ 庐陵竹影红石书斋', '汲吉安渼陂祠堂浑厚木韵，以平头案配竹编宫灯营构江右静读一隅',
    'FLOORPLAN_CUSTOM', 'songyan', '秋分', 16.2, 22.4,
    '{"walls":[[-2.4,-2.2],[2.4,-2.2],[2.4,2.2],[-2.4,2.2]],"openings":[{"wallIndex":0,"offset":0.5,"width":1.92,"type":"win_song_lattice"},{"wallIndex":3,"offset":0.5,"width":1.8,"type":"door_gefan_four"}],"palette":"songyan","solarTerm":"秋分","solarHour":16.2,"items":[{"uid":"j1","code":"song_pingtouan","x":0.0,"z":-0.8,"rotY":0},{"uid":"j2","code":"ming_official_hat_chair","x":0.0,"z":-1.5,"rotY":0},{"uid":"j3","code":"duobaoge_shelf","x":1.8,"z":-0.2,"rotY":-90},{"uid":"j4","code":"lantern_bamboo","x":-1.7,"z":-1.5,"rotY":20},{"uid":"j5","code":"celadon_vase","x":-0.5,"z":-0.8,"rotY":0}]}'::jsonb,
    '参考吉安庐陵书院“明窗净几”尺度，将画案横置南窗之下侧受秋日斜阳。', 'PUBLISHED', 168, 42
),
(
    11, 2, '昌江瓷匠·听松', '76㎡ 景德青花茶音雅集厅', '青花瓷蓝牙音箱与现代茶岛对话，重现昌江瓷都温润天青烟火',
    'FLOORPLAN_CUSTOM', 'tianqing', '谷雨', 14.8, 19.6,
    '{"walls":[[-2.2,-2.1],[2.2,-2.1],[2.2,2.1],[-2.2,2.1]],"openings":[{"wallIndex":0,"offset":0.5,"width":1.92,"type":"win_icecrack"},{"wallIndex":1,"offset":0.6,"width":0.95,"type":"door_open"}],"palette":"tianqing","solarTerm":"谷雨","solarHour":14.8,"items":[{"uid":"k1","code":"modern_tea_island","x":0.0,"z":0.0,"rotY":0},{"uid":"k2","code":"song_rose_chair","x":-0.6,"z":-0.85,"rotY":8},{"uid":"k3","code":"song_rose_chair","x":0.6,"z":-0.85,"rotY":-8},{"uid":"k4","code":"ai_bluewhite_speaker","x":0.55,"z":0.0,"rotY":-15},{"uid":"k5","code":"song_tea_whisk_set","x":-0.25,"z":0.0,"rotY":0},{"uid":"k6","code":"plant_bamboo_trough","x":-1.65,"z":-1.55,"rotY":0}]}'::jsonb,
    '谷雨煮新茶，天青墙色配景德青花器物，最宜青年小户型会客茶叙。', 'PUBLISHED', 215, 63
),
(
    12, 2, '西关喵主·阿粤', '65㎡ 西关满洲窗萌宠阳光房', '五彩套色满洲窗滤过岭南午后晴光，斗拱猫爬架与云岫沙发同室生趣',
    'FLOORPLAN_CUSTOM', 'qiuxiang', '小满', 15.8, 16.8,
    '{"walls":[[-2.1,-2.0],[2.1,-2.0],[2.1,2.0],[-2.1,2.0]],"openings":[{"wallIndex":0,"offset":0.5,"width":1.92,"type":"win_guang_manzhou"},{"wallIndex":2,"offset":0.5,"width":0.95,"type":"door_open"}],"palette":"qiuxiang","solarTerm":"小满","solarHour":15.8,"items":[{"uid":"m1","code":"modern_cloud_sofa","x":0.0,"z":0.85,"rotY":180},{"uid":"m2","code":"ai_bronze_table","x":0.0,"z":-0.15,"rotY":0},{"uid":"m3","code":"ai_mortise_cat_tree","x":-1.45,"z":-1.25,"rotY":28},{"uid":"m4","code":"modern_floor_rug_ink","x":0.0,"z":0.15,"rotY":0},{"uid":"m5","code":"lamp_suzhou_silk","x":0.0,"z":-0.15,"rotY":0}]}'::jsonb,
    '谁说养猫年轻人不能装中式？无钉斗拱猫爬架与满洲彩色光斑就是答案。', 'PUBLISHED', 294, 91
),
(
    13, 2, '终南琴客·知微', '128㎡ 盛唐破子窗古琴冥想室', '盛唐缃叶暖调配朱漆破子直棂窗，复刻白居易草堂抚琴听雨意境',
    'FLOORPLAN_CUSTOM', 'tang_jin', '白露', 17.2, 24.0,
    '{"walls":[[-2.5,-2.3],[2.5,-2.3],[2.5,2.3],[-2.5,2.3]],"openings":[{"wallIndex":0,"offset":0.5,"width":1.92,"type":"win_tang_pozi"},{"wallIndex":3,"offset":0.5,"width":1.8,"type":"door_gefan_four"}],"palette":"tang_jin","solarTerm":"白露","solarHour":17.2,"items":[{"uid":"t1","code":"tang_box_bed","x":0.0,"z":1.2,"rotY":180},{"uid":"t2","code":"song_guqin_table","x":0.0,"z":-0.65,"rotY":0},{"uid":"t3","code":"tang_crescent_stool","x":0.0,"z":-1.32,"rotY":0},{"uid":"t4","code":"tang_pipa_stand","x":1.75,"z":-1.35,"rotY":-35},{"uid":"t5","code":"tang_sancai_camel","x":-0.48,"z":-0.65,"rotY":18},{"uid":"t6","code":"lamp_palace_hex","x":-1.8,"z":-1.5,"rotY":0}]}'::jsonb,
    '白露微凉，破子直棂窗投下整齐光栅，于古琴案前澄怀观道。', 'PUBLISHED', 176, 48
),
(
    14, 2, '豫章书生·子安', '92㎡ 暮山紫王勃诗意会客厅', '取《滕王阁序》“烟光凝而暮山紫”染墙，月洞隔断造出二重深远',
    'FLOORPLAN_CUSTOM', 'mushan', '霜降', 16.5, 21.2,
    '{"walls":[[-2.3,-2.2],[2.3,-2.2],[2.3,2.2],[-2.3,2.2]],"openings":[{"wallIndex":0,"offset":0.5,"width":1.92,"type":"win_begonia"},{"wallIndex":1,"offset":0.7,"width":0.95,"type":"door_open"}],"palette":"mushan","solarTerm":"霜降","solarHour":16.5,"items":[{"uid":"p1","code":"partition_moon_gate","x":0.0,"z":0.15,"rotY":0},{"uid":"p2","code":"luohan_bed","x":0.0,"z":1.35,"rotY":180},{"uid":"p3","code":"qiaotou_table","x":0.0,"z":-1.45,"rotY":0},{"uid":"p4","code":"ming_quanyi","x":-0.95,"z":-0.65,"rotY":45},{"uid":"p5","code":"ming_quanyi","x":0.95,"z":-0.65,"rotY":-45},{"uid":"p6","code":"taihu_bonsai","x":0.0,"z":-1.45,"rotY":0}]}'::jsonb,
    '一扇博古月洞门将 21㎡ 方形客厅切出前后进深，步移景异。', 'PUBLISHED', 203, 57
),
(
    15, 2, '沙州旅人·莫高', '52㎡ 单身公寓敦煌夜读小筑', '小面积亦不将就：敦煌藻井暖灯映照黄花梨交椅与山水卷轴',
    'FLOORPLAN_CUSTOM', 'qinhan_zhu', '冬至', 19.8, 14.5,
    '{"walls":[[-1.9,-1.9],[1.9,-1.9],[1.9,1.9],[-1.9,1.9]],"openings":[{"wallIndex":0,"offset":0.5,"width":1.92,"type":"win_wanzi_fret"},{"wallIndex":2,"offset":0.5,"width":0.95,"type":"door_open"}],"palette":"qinhan_zhu","solarTerm":"冬至","solarHour":19.8,"items":[{"uid":"d1","code":"mortise_jiaoyi_chair","x":-0.35,"z":-0.25,"rotY":22},{"uid":"d2","code":"mortise_fangjiao_stand","x":0.55,"z":-0.45,"rotY":0},{"uid":"d3","code":"ai_dunhuang_lamp","x":-1.25,"z":-1.25,"rotY":0},{"uid":"d4","code":"han_boshan_censer","x":0.55,"z":-0.45,"rotY":0},{"uid":"d5","code":"wall_landscape_scroll","x":0.0,"z":1.78,"rotY":180}]}'::jsonb,
    '冬至戌时华灯初上，一把折叠交椅配一盏敦煌暖灯，足慰风尘。', 'PUBLISHED', 189, 52
),
(
    16, 2, '婺源木客·徽音', '135㎡ 徽赣四水归堂茶画山房', '龟背锦窗纳四时清光，圆角柜、画柜与拔步木作共筑传世雅宅',
    'FLOORPLAN_CUSTOM', 'tianqing', '春分', 15.2, 25.0,
    '{"walls":[[-2.5,-2.5],[2.5,-2.5],[2.5,2.5],[-2.5,2.5]],"openings":[{"wallIndex":0,"offset":0.5,"width":1.92,"type":"win_turtle_hex"},{"wallIndex":3,"offset":0.5,"width":1.92,"type":"win_moon_round"}],"palette":"tianqing","solarTerm":"春分","solarHour":15.2,"items":[{"uid":"h1","code":"song_pingtouan","x":0.0,"z":-0.3,"rotY":0},{"uid":"h2","code":"ming_quanyi","x":-0.45,"z":-1.1,"rotY":5},{"uid":"h3","code":"ming_quanyi","x":0.45,"z":-1.1,"rotY":-5},{"uid":"h4","code":"mortise_guantou_cabinet","x":-1.85,"z":1.2,"rotY":90},{"uid":"h5","code":"ming_painting_cabinet","x":1.85,"z":1.2,"rotY":-90},{"uid":"h6","code":"screen_silk","x":0.0,"z":1.65,"rotY":180},{"uid":"h7","code":"song_ding_lotus","x":0.35,"z":-0.3,"rotY":0}]}'::jsonb,
    '对称陈设圆角柜与画柜，中悬素绢屏风，严守《长物志》清雅法度。', 'PUBLISHED', 246, 74
)
ON CONFLICT (id) DO UPDATE SET
    author_name = EXCLUDED.author_name,
    title = EXCLUDED.title,
    subtitle = EXCLUDED.subtitle,
    palette_code = EXCLUDED.palette_code,
    solar_term = EXCLUDED.solar_term,
    solar_hour = EXCLUDED.solar_hour,
    area_sqm = EXCLUDED.area_sqm,
    scene_json = EXCLUDED.scene_json,
    story_note = EXCLUDED.story_note,
    audit_status = EXCLUDED.audit_status,
    like_count = EXCLUDED.like_count,
    fork_count = EXCLUDED.fork_count;

SELECT setval(pg_get_serial_sequence('user_island', 'id'), GREATEST((SELECT MAX(id) FROM user_island), 16));

COMMIT;
