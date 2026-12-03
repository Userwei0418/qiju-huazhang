-- ============================================================================
-- 栖居华章 (Qiju Huazhang) —— 初始古籍、知识图谱、历代筑脉与 3D 器物库种子数据
-- ============================================================================

-- 1. Seed Default Users (Password hash for '123456' with salt 'qiju26')
INSERT INTO sys_user (id, username, nickname, password_hash, salt, role, invite_code) VALUES
(1, 'admin', '司南掌院', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'qiju26', 'ADMIN', 'QIJU0001'),
(2, 'zwww', '守灯筑客·Zwww', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'qiju26', 'USER', 'QIJU2026'),
(3, 'suyun', '姑苏听雨人', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'qiju26', 'USER', 'QIJU3018'),
(4, 'bianliang', '汴京点茶生', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'qiju26', 'USER', 'QIJU4092')
ON CONFLICT (username) DO NOTHING;

SELECT setval('sys_user_id_seq', 10, true);

-- 2. Seed Five Dynasties Chronicle (千秋筑脉：外筑×内居双线演进)
INSERT INTO era_chronicle (era_code, era_name, period_span,sort_order, arch_summary, interior_summary, posture_mode, signature_features, preset_scene_json) VALUES
('qinhan', '秦汉 · 高台席居', '公元前221年 — 公元220年', 1,
 '崇尚高台土木、四阿庑殿深出檐，以朱红黑漆为主调，画像砖庭院雄浑古朴。',
 '室内以筵席铺地，跪坐于席；低矮漆木凭几、矮榻、曲屏与青铜博山炉构成重心极低的礼制空间。',
 '席地跪坐（低矮尺度 25–42cm）',
 '["四阿深檐高台", "朱黑大漆彩绘", "三扇漆绘地屏", "凭几与博山香炉"]',
 '{"palette":"songyan","windowType":"win_song_lattice","eraStage":"qinhan","wallHex":"#4A5862","secondaryHex":"#E5DEC9","items":[{"code":"era_han_low_mat","pos":[-0.2,0,0.2],"rotY":0},{"code":"screen_silk","pos":[-0.2,0,-1.15],"rotY":0}]}'::jsonb),

('tang', '盛唐 · 舒朗大木', '公元618年 — 公元907年', 2,
 '斗拱雄大刚健、柱有明显侧脚与生起，直棂版门与破子棂窗疏朗轩敞，气魄宏阔。',
 '由席居向垂足坐过渡期，壶门箱形床榻、月牙胡床与螺钿棋局并存，设色明快雍容。',
 '盘坐与垂足并存（过渡尺度 45–58cm）',
 '["硕大七铺作斗拱", "直棂破子窗", "壶门托泥床榻", "唐风胡床与花毡"]',
 '{"palette":"mushan","windowType":"win_song_lattice","eraStage":"tang","wallHex":"#8D8799","secondaryHex":"#ECE5DA","items":[{"code":"luohan_bed","pos":[-0.25,0,-0.55],"rotY":0},{"code":"lantern_bamboo","pos":[-1.55,0,-1.2],"rotY":0}]}'::jsonb),

('song', '两宋 · 极简雅室', '公元960年 — 公元1279年', 3,
 '《营造法式》确立模数材分制，屋翼柔和举折，支摘窗可上支纳风，白墙青瓦清雅隽永。',
 '高型家具完全成熟！夹头榫平头画案、交椅、博古格错落有致，点茶、焚香、挂画、插花“四般闲事”成就宋氏极简美学巅峰。',
 '垂足高坐成熟（标准工效尺度 78–82cm）',
 '["可支摘密直棂窗", "夹头榫平头画案", "汝窑天青插花", "宋人山水挂轴"]',
 '{"palette":"tianqing","windowType":"win_song_lattice","eraStage":"song","wallHex":"#8FAEA8","secondaryHex":"#EAE5DB","items":[{"code":"song_pingtouan","pos":[-0.35,0,-0.15],"rotY":0},{"code":"duobaoge_shelf","pos":[-1.3,0,-1.78],"rotY":0},{"code":"celadon_vase","pos":[-0.85,0.80,-0.18],"rotY":0}]}'::jsonb),

('mingqing', '明清 · 精工园林', '公元1368年 — 公元1911年', 4,
 '江南苏式造园臻于化境，冰裂纹与海棠漏窗移步换景，徽派四水归堂天井藏风聚气。',
 '明式黄花梨硬木家具登峰造极，五接楔钉榫圈椅、翘头案、素绢折屏严格遵循文震亨《长物志》清雅陈设法度。',
 '高坐礼序与园林借景（传世硬木榫卯巅峰）',
 '["苏式冰裂纹与海棠漏窗", "五接楔钉榫黄花梨圈椅", "《长物志》室庐位置法", "翠竹太湖石咫尺借景"]',
 '{"palette":"qiuxiang","windowType":"win_icecrack","eraStage":"mingqing","wallHex":"#9BA376","secondaryHex":"#EFECE1","items":[{"code":"song_pingtouan","pos":[-0.4,0,-0.12],"rotY":0},{"code":"ming_quanyi","pos":[0.35,0,-0.75],"rotY":-25},{"code":"screen_silk","pos":[1.18,0,-1.1],"rotY":-35}]}'::jsonb),

('modern', '当代 · 古器今居', '21世纪当代青年东方栖居', 5,
 '现代平层商品房与青年书房格局，保留开阔采光面，局部嵌入苏式花窗芯或月洞门框完成空间点睛。',
 '打破“中式即沉闷红木”刻板印象，以明式圈椅、宋式画案与现代极简棉麻休闲椅、非遗竹编灯自由混搭，让古器真正住进当代日常。',
 '古今混搭·轻盈栖居（当代生活全场景适配）',
 '["现代半剖户型+传统漏窗换芯", "古器与现代棉麻沙发同框", "二十四节气花窗日影", "AI非遗文创造物入室"]',
 '{"palette":"tianqing","windowType":"win_icecrack","eraStage":"modern","wallHex":"#8FAEA8","secondaryHex":"#EAE5DB","items":[{"code":"song_pingtouan","pos":[-0.42,0,-0.12],"rotY":0},{"code":"ming_quanyi","pos":[0.36,0,-0.78],"rotY":-28},{"code":"modern_lounge","pos":[1.12,0,0.85],"rotY":142},{"code":"lantern_bamboo","pos":[-1.7,0,-1.42],"rotY":0}]}'::jsonb)
ON CONFLICT (era_code) DO NOTHING;

-- 3. Seed Cultural 3D Artifacts & Mortise Catalog
INSERT INTO cultural_artifact (code, name, category, era, school, glb_url, bbox_json, mountable_wall, puzzle_locked, summary, craft_detail, tts_monologue, mortise_parts_json, tags, use_count) VALUES
('song_pingtouan', '宋式夹头榫平头画案', 'FURNITURE', '两宋', '苏作', '/models/mortise_song_table.glb', '[1.72, 0.80, 0.72]', false, false,
 '源于北宋《营造法式》大木梁柱造，线条洗练平直，案面宽绰，为宋明文人书斋核心主案。',
 '集攒边打槽装板、三道鸠尾走马穿带、开口夹头榫腿足与卷云刀牙板于一体，不用一钉而承重百年。',
 '我是宋式夹头榫平头画案。我的四足顶端开口夹住卷云刀牙板，恰似宋代殿堂梁柱相交；案底暗藏三道鸠尾穿带，任凭江南梅雨寒暑，案面依旧平如止水。',
 '[{"id":"YZ_SongTable_01_TopPanel","name":"攒边打槽楠木案面","order":5,"delta":[0,0.34,0],"desc":"四框45度格肩榫拍合，内留2mm呼吸伸缩缝容纳楠木独板面心。"},{"id":"YZ_SongTable_02_SupportBars","name":"三道鸠尾走马穿带","order":4,"delta":[0,0.15,0],"desc":"梯形燕尾截面暗梁，横向锁死宽幅案面防止翘曲。"},{"id":"YZ_SongTable_03_ApronSpandrels","name":"卷云刀牙板与牙头","order":3,"delta":[0,0.02,0],"desc":"脱胎于《营造法式》绰幕方，嵌入腿足开口槽分流荷载。"},{"id":"YZ_SongTable_04_SplitTopLegs","name":"侧脚开口夹头双榫足","order":1,"delta":[0,-0.18,0],"desc":"顶端开竖槽夹牙头并留长短双榫，下端微向外挓合宋制侧脚。"},{"id":"YZ_SongTable_05_SideStretchers","name":"直榫双横枨与矮老","order":2,"delta":[0,-0.30,0],"desc":"两侧双枨配矮老锁固倾角，正面留空保证宽绰容膝。"}]'::jsonb,
 '["书斋核心", "夹头榫", "宋氏极简"]', 186),

('ming_quanyi', '明式黄花梨五接圈椅', 'FURNITURE', '明清', '苏作', '/models/mortise_ming_chair.glb', '[0.64, 0.96, 0.52]', false, true,
 '上圆下方暗合天圆地方宇宙观，S形独板靠背贴合脊柱曲度，被誉为世界古典椅具巅峰。',
 '椅圈以五段弧木用楔钉榫精密咬合，座下施壶门券口牙子与前低侧中后高的步步高赶枨。',
 '我是明式黄花梨圈椅。五段弧木凭暗藏楔钉连成浑圆椅圈，S形背板贴合先生脊骨，足下步步高赶枨错开四面卯眼，刚柔相济。',
 '[{"id":"YZ_MingChair_01_CrestRing","name":"五接楔钉榫椅圈(天圆)","order":5,"delta":[0,0.32,0],"desc":"五段弧木阶梯搭接并插反向方楔锁死，尽端出头回钩。"},{"id":"YZ_MingChair_02_SBackSplat","name":"S形如意云头靠背板","order":4,"delta":[0,0.16,-0.15],"desc":"三弯S曲线贴合人体腰背，上部雕如意云头开光。"},{"id":"YZ_MingChair_03_PostsAndSpindles","name":"退后鹅脖与联帮棍","order":3,"delta":[0,0.11,0.09],"desc":"鹅脖曲折退后防绊衣，配镰刀把联帮棍构成三角支撑。"},{"id":"YZ_MingChair_04_MiteredSeat","name":"攒边软藤席心座面(地方)","order":2,"delta":[0,-0.02,0],"desc":"格肩榫硬木方框内绷透气棕藤软席，冬温夏凉。"},{"id":"YZ_MingChair_05_ApronAndStretchers","name":"券口牙子与步步高赶枨","order":1,"delta":[0,-0.22,0],"desc":"前低侧中后高错开腿足卯眼高度，兼寓步步高升。"}]'::jsonb,
 '["天圆地方", "楔钉榫", "人体工学"]', 214),

('arch_pavilion_section', '江南歇山亭榭四层营造剖面', 'ARCH_SECTION', '两宋', '苏作', '/models/arch_pavilion_section.glb', '[2.40, 2.85, 2.40]', false, false,
 '微缩浓缩江南园林亭榭“台基—柱网隔扇—铺作斗拱—举折黛瓦屋顶”四层木构营造体系。',
 '直观展示柱础防潮、美人靠吴王靠坐槛、四铺作斗拱出跳承檐与柔和屋面举折曲线。',
 '我是江南歇山小亭。自青石须弥台基而起，立檐柱、设吴王靠、攒斗拱以挑深檐，遮江南烟雨，纳四面清风。',
 '[{"id":"YZ_Pav_04_Roof","name":"黛瓦举折歇山屋顶层","order":4,"delta":[0,0.65,0],"desc":"反宇向阳柔和举折曲线，翼角轻盈起翘如飞鸟展翅。"},{"id":"YZ_Pav_03_Dougong","name":"宋制铺作斗拱梁架层","order":3,"delta":[0,0.32,0],"desc":"栌斗、华拱与耍头层叠出跳，将屋顶荷载弹性传递至柱网。"},{"id":"YZ_Pav_02_Columns","name":"檐柱与吴王靠美人靠层","order":2,"delta":[0,0.0,0],"desc":"四柱微带侧脚，周匝设弧形鹅颈靠背坐槛供游人凭栏听雨。"},{"id":"YZ_Pav_01_Plinth","name":"青石须弥座与覆盆柱础","order":1,"delta":[0,-0.28,0],"desc":"抬高防潮石台基配雕花覆盆础石，隔绝地气湿腐。"}]'::jsonb,
 '["大木作", "斗拱举折", "建筑剖面"]', 95),

('qiaotou_table', '明式翘头长条供案', 'FURNITURE', '明清', '苏作', '/models/qiaotou_table.glb', '[1.56, 0.84, 0.44]', false, false,
 '案面两端起飞檐式灵动翘头，适宜倚墙陈设古琴、奇石或悬轴对景。',
 '通长独板案面两端镶抹头翘起，腿足雕双环卡子花，造型挺拔端庄。',
 '我是明式翘头案，两端微扬如古建飞檐，最宜靠北墙悬画设清供。', '[]'::jsonb, '["玄关对景", "条案"]', 112),

('luohan_bed', '宋韵三屏风独板罗汉床', 'FURNITURE', '两宋', '京作', '/models/luohan_bed.glb', '[1.92, 0.78, 0.92]', false, true,
 '三面矮围子成山水阶梯式，昼可待客论道，夜可小憩听雨，是中式起居的灵魂卧具。',
 '围子以攒框装独板榫接，床下内翻马蹄足稳健有力，配素麻软垫与引枕。',
 '我是三屏风罗汉床。白日置小几对弈烹茶，闲暇斜倚引枕卧听檐雨，兼容待客与燕居。', '[]'::jsonb, '["卧憩待客", "内翻马蹄"]', 128),

('duobaoge_shelf', '错落博古多宝格书架', 'FURNITURE', '明清', '苏作', '/models/duobaoge_shelf.glb', '[1.08, 1.96, 0.32]', false, false,
 '格眼疏密高低错落不对称，突破呆板矩阵，兼具藏书与雅玩陈列之趣。',
 '薄板攒接配回纹卡子，下设双开对门暗柜藏杂物，上层通透留白如立体画框。',
 '我是博古多宝格。疏可走马、密不容针，每一格皆为瓷器与古籍量身裁出一方画框。', '[]'::jsonb, '["藏书雅玩", "留白构图"]', 164),

('screen_silk', '三扇素绢青绿山水折屏', 'FURNITURE', '两宋', '苏作', '/models/screen_silk.glb', '[1.32, 1.78, 0.28]', false, false,
 '半透素绢微绘远山青黛，《园冶》障景、框景与化解“开门见厅/见案”之利器。',
 '细窄胡桃木外框配铜活页折叠，素绢透光不透影，隔而不断、气韵流动。',
 '我是三扇素绢折屏。立于入户或案侧，既障俗尘直冲，又漏天光竹影，得欲扬先抑之妙。', '[]'::jsonb, '["障景隔断", "长物志推荐"]', 198),

('lantern_bamboo', '非遗东阳竹编落地宫灯', 'DECOR', '当代', '苏作', '/models/lantern_bamboo.glb', '[0.38, 1.52, 0.38]', false, false,
 '融合浙江东阳非遗细篾竹编与现代极简胡桃木三足架，入夜投射温柔篾影。',
 '二十道柔韧毛竹青篾弯弧成笼，内罩桑蚕丝暖光灯芯，色温2700K护眼恬静。',
 '我是东阳竹编落地宫灯。白日如清雅竹器，入夜亮起暖琥珀微光，伴先生夜读不倦。', '[]'::jsonb, '["非遗竹编", "夜读氛围"]', 175),

('celadon_vase', '汝窑天青釉胆瓶斜梅清供', 'DECOR', '两宋', '京作', '/models/celadon_vase.glb', '[0.28, 0.52, 0.22]', false, false,
 '雨过天青玛瑙入釉，仅插一枝疏影白梅，尽显宋人插花“清、疏、远”之境。',
 '小口细长颈垂腹胆瓶器型，釉面温润似玉带细密蝉翼开片。',
 '我是汝窑天青胆瓶，取雨过天青云破处之色，斜倚一枝寒梅，点亮满室春意。', '[]'::jsonb, '["案头清供", "宋人插花"]', 149),

('taihu_bonsai', '太湖瘦石文人迎客松盆景', 'DECOR', '明清', '苏作', '/models/taihu_bonsai.glb', '[0.52, 0.62, 0.38]', false, false,
 '白釉浅长方紫砂盆内植蟠曲黑松，伴瘦漏透皱太湖石，缩千里山林于咫尺几案。',
 '讲究一景二盆三几架，苍松斜逸出枝呼应《长物志·花木》品格。',
 '我是咫尺松石盆景。不出城廓而获林泉之致，一峰则太华千寻。', '[]'::jsonb, '["咫尺山林", "文人花木"]', 108),

('modern_lounge', '当代极简亚麻休闲单椅组合', 'FURNITURE', '当代', '广作', '/models/modern_lounge.glb', '[0.92, 0.72, 0.88]', false, false,
 '低重心原木框架配高克重燕麦色粗纺亚麻软包，证明现代舒适家具与宋明古器可无缝共融。',
 '圆润倒角橡木短腿配人体工学微倾靠垫，适合当代小户型阅读角混搭。',
 '我是当代亚麻休闲椅，以素雅低饱和织物与温润木色，陪伴千年古器共筑今日温馨小家。', '[]'::jsonb, '["古今混搭", "现代舒适"]', 156),

('win_icecrack', '苏式冰裂纹木格漏窗', 'WINDOW', '明清', '苏作', '/models/win_icecrack.glb', '[1.92, 1.56, 0.06]', true, false,
 '苏州拙政园经典窗式，以天然裂冰多边形构图打破横平竖直束缚，日照投影极富韵律。',
 '采用短木条三向交接榫攒斗，无一处十字通缝，阳光穿过如碎玉铺地。',
 '我是苏式冰裂纹漏窗，师法寒冬冰面自然开裂之理，为室内裁出满地斜阳碎锦。', '[]'::jsonb, '["苏式漏窗", "光影必选"]', 232),

('win_begonia', '江南海棠步步锦花窗', 'WINDOW', '明清', '苏作', '/models/win_begonia.glb', '[1.92, 1.56, 0.06]', true, false,
 '中心镌四瓣海棠花开光，四周环绕直横交错“步步锦”格心，寓意满堂富贵锦绣。',
 '曲直对比鲜明，中心圆润海棠与外围严谨直角步步锦相映成趣。',
 '我是江南海棠步步锦花窗，中藏四瓣海棠春色，外绕步步生锦吉祥规制。', '[]'::jsonb, '["海棠开光", "吉祥纹样"]', 141),

('win_song_lattice', '宋式密直棂上支摘窗', 'WINDOW', '两宋', '苏作', '/models/win_song_lattice.glb', '[1.92, 1.56, 0.28]', true, false,
 '严格复原《营造法式》小木作支摘窗，下扇密直棂沉静滤光，上扇外挑支竿迎风入室。',
 '一寸之内密排直棂，光影成平行琴弦状铺洒桌面，宋画书斋出镜率第一。',
 '我是宋代直棂支摘窗。晴日将上扇以铜竿轻轻支起，清风竹影便随平行光弦悄然入室。', '[]'::jsonb, '["营造法式", "琴弦光影"]', 167),

('ai_dunhuang_lamp', 'AI文创·敦煌藻井流光落地灯', 'AI_CRAFT', '当代', '京作', '/models/ai_dunhuang_lamp.glb', '[0.42, 1.48, 0.42]', false, false,
 '由【AI造物工坊】融合莫高窟第407窟三兔共耳莲花藻井几何纹样与现代黄铜胡桃木灯架生成。',
 '顶部八角斗四藻井镂空顶盖可向天花与地面投射敦煌几何花影。',
 '我诞生于传统敦煌藻井纹样与当代AI生成技术的碰撞，将千年石窟星辉带入现代卧室。', '[]'::jsonb, '["AI造物", "敦煌文创"]', 89),

('ai_bronze_table', 'AI文创·青铜云雷纹胡桃木边几', 'AI_CRAFT', '当代', '晋作', '/models/ai_bronze_table.glb', '[0.52, 0.56, 0.52]', false, false,
 '由【AI造物工坊】提取商周青铜器回纹腰线与极简黑胡桃圆几融合生成的新中式茶几。',
 '几面边缘嵌拉丝黄铜回纹束腰圈，轻巧适配沙发侧或茶席角。',
 '我是AI融合青铜回纹与胡桃原木生成的当代小茶几，小巧百搭，古意盎然。', '[]'::jsonb, '["AI造物", "青铜回纹"]', 76)
ON CONFLICT (code) DO NOTHING;

-- 4. Seed Classical Books & Parent-Child Chunks + Semantic Feature Embeddings (12-dim normalized topic space)
-- Topic Axes: [0:门冲/障景/折屏, 1:窗/借景/采光/花窗, 2:几案/平头案/书斋, 3:椅榻/圈椅/罗汉床/坐姿,
--              4:多宝格/器玩/清供/插花, 5:色彩/天青/素白/不俗, 6:动线/间距/疏朗/留白, 7:榫卯/大木/结构/侧脚,
--              8:节气/朝向/冬暖夏凉/日影, 9:竹石/盆景/庭院, 10:灯烛/夜读/氛围, 11:古今融合/宜室宜家]

INSERT INTO kb_document (id, book_title, author_dynasty, chapter_name, domain_tag) VALUES
(1, '《长物志》', '明 · 文震亨', '卷十 · 位置 / 卷六 · 几榻 / 卷一 · 室庐', '居室陈设美学'),
(2, '《园冶》', '明 · 计成', '卷一 · 兴造论 / 卷三 · 装折 · 窗栏 / 卷十 · 借景', '造园借景与门窗'),
(3, '《营造法式》', '北宋 · 李诫', '卷四 · 大木作制度 / 卷六 · 小木作制度', '宋代建筑与榫卯规制'),
(4, '《栖居工效与新中式导则》', '当代 · 栖居华章研习社', '现代户型动线、采光与传统色配比规范', '现代人体工学与混搭')
ON CONFLICT (id) DO NOTHING;

INSERT INTO kb_chunk_parent (id, doc_id, section_title, classical_text, vernacular_note, spatial_tags) VALUES
(101, 1, '《长物志·卷十·位置》论坐具与几案清疏',
 '位置之法，繁简不同，寒暑各异，高堂广榭，曲房奥室，各有所宜。大抵贵疏不贵密，贵清不贵俗；几榻有度，器具有式，位置有定，罔敢越礼。室中天然几一、藤床一，几置古砚、胆瓶花一枝，余皆屏去，方得幽人清致。',
 '室内家具摆放最忌贪多拥挤，应留出充足呼吸感与通行余地（过道宜大于65cm）；书案上只需置一方端砚、一尊汝窑胆瓶插梅，清疏方显高雅。',
 '["CROWDED_ITEMS", "NARROW_WALKWAY", "DESK_STYLING"]'::jsonb),

(102, 1, '《长物志·卷一·室庐》论门径曲折与屏风障景',
 '斋室忌开门直冲几榻，气散而不聚，外目一览无余则乏深致。宜于入户侧设素屏或湘竹折屏一架，欲扬先抑，既障俗尘直视，又令室内曲折有幽趣。',
 '书房或客厅切忌入户门正对书案或卧榻（开门见案，易受惊扰且视线直冲无隐私）。应在门与主案之间斜置一扇素绢折屏作为“障景”，形成优雅玄关缓冲。',
 '["DOOR_CLASH_DESK", "MISSING_SCREEN", "ENTRANCE_BUFFER"]'::jsonb),

(103, 1, '《长物志·卷六·几榻》论书案临窗受光',
 '设几之法，必就明窗净壁。窗在左则光自左来，运笔挥毫而手影不蔽纸墨；若背窗逆光而坐，或面壁幽暗，皆非读书临池之宜。',
 '书案与圈椅的朝向必须讲究受光角度：宜侧向临近花窗或面朝采光侧（左手或前方采光），切忌背窗而坐导致自身阴影投在书卷上，亦忌离窗太远昏暗伤目。',
 '["BACKLIGHT_DESK", "WINDOW_LIGHT_ALIGNMENT"]'::jsonb),

(104, 2, '《园冶·卷十·借景》论轩窗巧借竹石四时',
 '夫借者，园虽别内外，得景则无拘远近。俗则屏之，嘉则收之。轩窗虚邻，窗外植修竹数竿、立峰石一拳，晴日斜阳穿冰裂漏窗，移竹影于素壁几案之上，坐卧皆成画本。',
 '现代小户型虽无大园林，只需在西窗或南窗嵌入苏式冰裂纹或海棠漏窗，窗外配数竿青竹与奇石，午后阳光便能将流动的花窗竹影借入室内，咫尺之内收尽四时烂漫。',
 '["PLAIN_WINDOW", "BORROWED_SCENERY", "SOLAR_SHADOW"]'::jsonb),

(105, 3, '《营造法式·大木与小木作》论侧脚、夹头榫与支摘窗',
 '凡立柱并令柱首微收向内，谓之侧脚，令屋宇重心向心不倾。梁柱交接施绰幕方，后世演为几案夹头榫；小木作造支摘窗，密排直棂，上扇可支、下扇可摘，兼具障日与纳凉。',
 '宋代建筑柱子下端微向外挓、上端内收称为“侧脚”，宋式平头案四足继承了这一抗倾覆智慧，并以开口夹头榫夹持牙板；宋式直棂支摘窗则能柔化烈日眩光。',
 '["SONG_JOINERY", "MORTISE_TENON", "SONG_WINDOW"]'::jsonb),

(106, 4, '《栖居工效与新中式导则》论古今混搭色彩与通行尺度',
 '当代新中式空间切忌全屋堆砌深暗红木。宜遵循“六分素宣浅色背景、三分温润原木主体、一分天青或丹砂点睛”之传统色配比；主通道净宽不小于60cm，圈椅后退起坐区预留不小于55cm。',
 '小户型混搭传统家具时，墙面首选雨过天青、秋香或宣纸白提亮空间，家具间距保持60cm以上舒适动线，明式圈椅与现代亚麻单椅可形成轻重平衡的对谈区。',
 '["COLOR_HARMONY", "NARROW_WALKWAY", "CHAIR_CLEARANCE"]'::jsonb)
ON CONFLICT (id) DO NOTHING;

INSERT INTO kb_chunk_child (id, parent_id, chunk_text, keywords, embedding) VALUES
(1001, 101, '位置贵疏不贵密，几榻有度，过道留白不拥挤，案置胆瓶古砚即可。', '长物志 位置 拥挤 过道 留白 胆瓶 清疏', ARRAY[0.05, 0.10, 0.45, 0.20, 0.55, 0.25, 0.85, 0.05, 0.05, 0.10, 0.05, 0.35]),
(1002, 102, '斋室忌开门直冲几榻气散无藏，宜设素绢折屏障景，欲扬先抑曲折藏幽。', '长物志 室庐 门冲 开门见案 折屏 屏风 障景 玄关', ARRAY[0.95, 0.15, 0.35, 0.15, 0.10, 0.15, 0.30, 0.05, 0.05, 0.10, 0.05, 0.25]),
(1003, 103, '设几必就明窗净壁，光自左或前来不蔽纸墨，忌背窗逆光或面壁幽暗。', '长物志 几榻 书案 采光 逆光 临窗 圈椅 角度', ARRAY[0.10, 0.80, 0.75, 0.45, 0.05, 0.10, 0.20, 0.05, 0.65, 0.10, 0.20, 0.20]),
(1004, 104, '园冶借景俗则屏之嘉则收之，冰裂纹漏窗与海棠窗纳窗外翠竹奇石斜阳入室。', '园冶 借景 冰裂纹 海棠窗 漏窗 花窗 竹影 斜阳 节气', ARRAY[0.20, 0.92, 0.15, 0.05, 0.15, 0.20, 0.10, 0.15, 0.78, 0.85, 0.10, 0.25]),
(1005, 105, '营造法式柱侧脚稳固重心，绰幕方演为夹头榫平头案，支摘窗密直棂纳风滤光。', '营造法式 夹头榫 侧脚 榫卯 楔钉榫 步步高 支摘窗 斗拱', ARRAY[0.05, 0.40, 0.55, 0.40, 0.05, 0.05, 0.10, 0.96, 0.20, 0.05, 0.05, 0.15]),
(1006, 106, '新中式六分宣白天青背景三分原木一分丹砂，主过道净宽60cm圈椅起坐区55cm。', '中国传统色 雨过天青 秋香 暮山紫 动线 间距 现代混搭 竹编灯', ARRAY[0.10, 0.15, 0.25, 0.35, 0.20, 0.88, 0.75, 0.05, 0.15, 0.05, 0.40, 0.90])
ON CONFLICT (id) DO NOTHING;

-- 5. Seed 2-Hop Knowledge Graph (kg_entity + kg_relation + kg_chunk_entity)
INSERT INTO kg_entity (entity_key, name, entity_type, era, description) VALUES
('book_zhangwuzhi', '《长物志》', 'BOOK', '明清', '明代文震亨所著十二卷居室园林清玩审美百科全书。'),
('book_yuanye', '《园冶》', 'BOOK', '明清', '明代计成所著世界造园学专著，核心精髓为“虽由人作，宛自天开”与“巧于因借”。'),
('book_yingzaofashi', '《营造法式》', 'BOOK', '两宋', '北宋李诫奉敕编修官方建筑法典，确立材分模数与大小木作制度。'),
('prin_zhangjing', '障景藏幽', 'PRINCIPLE', '明清', '在入口或视线通廊设屏风、影壁或漏窗，避免一览无余，营造曲折深致。'),
('prin_jiejing', '巧于借景', 'PRINCIPLE', '明清', '借窗外四时天光、竹影、峰石入室，化有限方寸为无限画境。'),
('prin_shulang', '贵疏不贵密', 'PRINCIPLE', '明清', '器物陈设重留白与气脉畅通，忌堆砌阻塞居住动线。'),
('prin_tianyuandifang', '天圆地方', 'PRINCIPLE', '明清', '椅圈浑圆象天，座面严谨方正象地，融礼制哲学于起居器用。'),
('defect_door_clash', '开门冲案', 'DEFECT', '当代', '入户门洞与主书案/卧榻呈直线对冲，缺乏视线缓冲与心理安定感。'),
('defect_backlight', '背窗逆光', 'DEFECT', '当代', '坐具与书案朝向不当导致人影遮蔽桌面或眩光刺眼。'),
('defect_narrow_path', '动线局促', 'DEFECT', '当代', '家具间距小于60cm人体工学阈值，导致穿行与起坐干涉。'),
('art_song_table', '宋式夹头榫画案', 'ARTIFACT', '两宋', '源自大木绰幕方的经典文人宽案。'),
('art_ming_chair', '明式黄花梨圈椅', 'ARTIFACT', '明清', '五接楔钉榫椅圈配S形靠背板的传世坐具。'),
('art_folding_screen', '三扇素绢折屏', 'ARTIFACT', '两宋', '轻盈透光不透影的空间分隔与障景雅器。'),
('art_icecrack_win', '苏式冰裂纹漏窗', 'ARTIFACT', '明清', '以裂冰多边形格心剪裁斜阳竹影的江南名窗。'),
('join_jiatousun', '开口夹头榫', 'JOINERY', '两宋', '腿足顶端开槽夹持牙板并出双榫承托案面的经典结构。'),
('join_xiedingsun', '五接楔钉榫', 'JOINERY', '明清', '弧形圆材阶梯搭接后插入反向方楔锁死的隐秘榫法。'),
('join_bubugao', '步步高赶枨', 'JOINERY', '明清', '前低侧中后高渐次抬升的管脚枨，错开腿足卯眼防削弱强度。'),
('pal_tianqing', '雨过天青色谱', 'PALETTE', '两宋', '汝窑天青配宣纸素白的宋韵代表家居配色。')
ON CONFLICT (entity_key) DO NOTHING;

INSERT INTO kg_relation (source_key, target_key, relation_type, weight) VALUES
('defect_door_clash', 'prin_zhangjing', '化解法则', 0.98),
('prin_zhangjing', 'art_folding_screen', '推荐置入器物', 0.95),
('prin_zhangjing', 'book_zhangwuzhi', '理论典出', 0.92),
('defect_backlight', 'art_song_table', '涉及调整主器', 0.90),
('defect_backlight', 'art_ming_chair', '涉及回正坐具', 0.90),
('defect_backlight', 'book_zhangwuzhi', '理论典出', 0.92),
('defect_narrow_path', 'prin_shulang', '审美纠偏', 0.94),
('prin_shulang', 'book_zhangwuzhi', '理论典出', 0.90),
('art_icecrack_win', 'prin_jiejing', '承载造园手法', 0.96),
('prin_jiejing', 'book_yuanye', '理论典出', 0.96),
('art_song_table', 'join_jiatousun', '核心榫卯', 0.98),
('join_jiatousun', 'book_yingzaofashi', '大木制度渊源', 0.94),
('art_ming_chair', 'join_xiedingsun', '核心榫卯', 0.98),
('art_ming_chair', 'join_bubugao', '下架结构', 0.95),
('art_ming_chair', 'prin_tianyuandifang', '哲学意象', 0.96),
('pal_tianqing', 'art_song_table', '绝配器物', 0.88)
ON CONFLICT DO NOTHING;

INSERT INTO kg_chunk_entity (parent_id, entity_key) VALUES
(101, 'prin_shulang'), (101, 'defect_narrow_path'), (101, 'book_zhangwuzhi'),
(102, 'defect_door_clash'), (102, 'prin_zhangjing'), (102, 'art_folding_screen'),
(103, 'defect_backlight'), (103, 'art_song_table'), (103, 'art_ming_chair'),
(104, 'prin_jiejing'), (104, 'art_icecrack_win'), (104, 'book_yuanye'),
(105, 'join_jiatousun'), (105, 'book_yingzaofashi'), (105, 'art_song_table'),
(106, 'pal_tianqing'), (106, 'defect_narrow_path')
ON CONFLICT DO NOTHING;

-- 6. Seed Regional Furniture Schools & Ancient Architecture Stats (器脉万象大屏)
INSERT INTO regional_school_stat (region_name, province, lng, lat, school_name, heritage_count, representative_craft, feature_desc) VALUES
('苏州 · 江南核心区', '江苏', 120.5853, 31.2989, '苏作家具与香山帮营造', 342, '明式黄花梨圈椅 / 冰裂纹漏窗', '惜木如金、格调隽秀文雅，最得江南文人园林神韵。'),
('北京 · 皇城礼序区', '北京', 116.4074, 39.9042, '京作宫廷家具与官式四合院', 286, '紫檀罗汉床 / 抱厦隔扇', '气度端庄恢弘，兼融宋明法度与清代精雕百宝嵌。'),
('广州 · 岭南通商区', '广东', 113.2644, 23.1291, '广作硬木家具与满洲窗', 218, '酸枝嵌云石扶手椅 / 套色玻璃窗', '用料厚重充裕，中西合璧，镂雕繁复生动。'),
('平遥 · 三晋古建区', '山西', 112.1762, 37.2025, '晋作大漆核桃木与唐宋木构', 315, '大漆描金翘头案 / 斗拱大木作', '完整保存全国七成以上宋金以前木构古建，家具古朴敦厚。'),
('徽州 · 皖南村落区', '安徽', 118.3375, 29.7147, '徽派三雕与四水归堂民居', 264, '徽州冬瓜梁木雕 / 天井月梁', '粉墙黛瓦马头墙，木雕、砖雕、石雕精妙绝伦。'),
('东阳 · 浙中百工区', '浙江', 120.2419, 29.2894, '东阳木雕与非遗细篾竹编', 195, '东阳竹编宫灯 / 落地花罩', '竹丝细若发丝，木雕层次分明，当代新中式灯饰重要源地。'),
('景德镇 · 千年瓷都', '江西', 117.1784, 29.2688, '陈设雅瓷与青白釉器', 240, '仿宋影青/天青胆瓶 / 瓷板屏风', '书斋案头插花清供与多宝格陈设瓷核心产区。'),
('泉州 · 闽南红砖区', '福建', 118.6757, 24.8741, '闽南燕尾脊营造与大漆剔犀', 176, '燕尾脊出砖入石 / 建阳茶器', '红砖白石双曲燕尾脊，融合海洋丝路文化与宋代建盏点茶传统。')
ON CONFLICT DO NOTHING;

-- 7. Seed 4 Pre-Published Showcase Islands in Community Archipelago (万家雅集)
INSERT INTO user_island (id, user_id, author_name, title, subtitle, mode, palette_code, solar_term, solar_hour, area_sqm, scene_json, story_note, audit_status, like_count, fork_count) VALUES
(1, 2, '守灯筑客·Zwww', '18㎡ 宋韵听竹书斋', '西辟冰裂漏窗借竹影，夹头榫画案配黄花梨圈椅与现代亚麻阅读角', 'FLOORPLAN_CUSTOM', 'tianqing', '春分', 15.5, 18.5,
 '{"walls":[[-2.2,-2.0],[-2.2,2.0],[2.1,2.0],[2.1,-2.0]],"openings":[{"wallIndex":0,"offset":0.48,"width":1.92,"type":"win_icecrack"},{"wallIndex":2,"offset":0.75,"width":0.95,"type":"door_open"}],"palette":"tianqing","solarTerm":"春分","solarHour":15.5,"items":[{"uid":"i1","code":"song_pingtouan","x":-0.42,"z":-0.12,"rotY":0},{"uid":"i2","code":"ming_quanyi","x":-0.34,"z":-0.88,"rotY":-8},{"uid":"i3","code":"duobaoge_shelf","x":-1.32,"z":-1.80,"rotY":0},{"uid":"i4","code":"screen_silk","x":1.12,"z":-0.62,"rotY":-20},{"uid":"i5","code":"lantern_bamboo","x":-1.72,"z":-1.46,"rotY":0},{"uid":"i6","code":"celadon_vase","x":-0.92,"z":-0.16,"rotY":0},{"uid":"i7","code":"modern_lounge","x":1.12,"z":0.88,"rotY":142}]}'::jsonb,
 '把自家次卧改造成一方可以静心写代码的宋代极简书房，申时阳光穿过冰裂纹花窗落在键盘与宣纸手卷上，古今同框毫不违和。', 'PUBLISHED', 128, 34),

(2, 3, '姑苏听雨人', '14㎡ 江南秋香茶寮角', '海棠步步锦花窗配罗汉床与东阳竹编宫灯，一方城市小茶席', 'FLOORPLAN_CUSTOM', 'qiuxiang', '秋分', 16.8, 14.2,
 '{"walls":[[-1.9,-1.8],[-1.9,1.8],[1.9,1.8],[1.9,-1.8]],"openings":[{"wallIndex":0,"offset":0.5,"width":1.85,"type":"win_begonia"},{"wallIndex":3,"offset":0.72,"width":0.9,"type":"door_open"}],"palette":"qiuxiang","solarTerm":"秋分","solarHour":16.8,"items":[{"uid":"i1","code":"luohan_bed","x":-0.15,"z":-1.15,"rotY":0},{"uid":"i2","code":"ai_bronze_table","x":-0.15,"z":-0.15,"rotY":0},{"uid":"i3","code":"ming_quanyi","x":0.85,"z":0.15,"rotY":-65},{"uid":"i4","code":"taihu_bonsai","x":-1.35,"z":1.15,"rotY":25},{"uid":"i5","code":"lantern_bamboo","x":1.25,"z":-1.2,"rotY":0}]}'::jsonb,
 '用秋香绿配素宣白打底，放一张三屏风罗汉床代替传统双人沙发，朋友来家里围炉煮茶都夸像住进了苏州小院。', 'PUBLISHED', 96, 27),

(3, 4, '汴京点茶生', '22㎡ 暮山紫L形玄关客厅', '折屏障景化解入户门直冲，翘头案对景配敦煌藻井文创灯', 'FLOORPLAN_CUSTOM', 'mushan', '冬至', 19.8, 22.0,
 '{"walls":[[-2.4,-2.1],[-2.4,2.1],[0.6,2.1],[0.6,0.4],[2.3,0.4],[2.3,-2.1]],"openings":[{"wallIndex":0,"offset":0.52,"width":1.9,"type":"win_song_lattice"},{"wallIndex":4,"offset":0.5,"width":0.95,"type":"door_open"}],"palette":"mushan","solarTerm":"冬至","solarHour":19.8,"items":[{"uid":"i1","code":"qiaotou_table","x":-0.9,"z":-1.78,"rotY":0},{"uid":"i2","code":"screen_silk","x":1.15,"z":-0.65,"rotY":-32},{"uid":"i3","code":"modern_lounge","x":-0.75,"z":0.45,"rotY":160},{"uid":"i4","code":"ai_dunhuang_lamp","x":-1.85,"z":-1.35,"rotY":0},{"uid":"i5","code":"celadon_vase","x":-0.9,"z":-1.78,"rotY":0}]}'::jsonb,
 '原本L形奇葩客厅开门直见底，用「营造司南」诊断后加了一扇素绢折屏，冬夜点亮敦煌藻井台灯氛围绝了！', 'PUBLISHED', 84, 19),

(4, 2, '守灯筑客·Zwww', '12㎡ 松烟丹砂文人画室', '宋式直棂支摘窗投射平行琴弦日影，博古多宝格藏书百卷', 'FLOORPLAN_CUSTOM', 'songyan', '夏至', 10.5, 12.0,
 '{"walls":[[-1.75,-1.7],[-1.75,1.7],[1.75,1.7],[1.75,-1.7]],"openings":[{"wallIndex":0,"offset":0.5,"width":1.8,"type":"win_song_lattice"}],"palette":"songyan","solarTerm":"夏至","solarHour":10.5,"items":[{"uid":"i1","code":"song_pingtouan","x":-0.1,"z":0.0,"rotY":0},{"uid":"i2","code":"ming_quanyi","x":-0.1,"z":-0.82,"rotY":0},{"uid":"i3","code":"duobaoge_shelf","x":0.85,"z":-1.42,"rotY":0},{"uid":"i4","code":"taihu_bonsai","x":-1.2,"z":1.1,"rotY":15}]}'::jsonb,
 '大学生宿舍与小书房改造参考：松烟黛蓝一面背景墙瞬间稳住气场，直棂支摘窗把刺眼骄阳滤成温柔琴弦光。', 'PUBLISHED', 112, 41)
ON CONFLICT (id) DO NOTHING;

SELECT setval('user_island_id_seq', 10, true);
