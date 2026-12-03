-- 栖居华章 · 资产图谱与朝代、社区样板空间
-- 图谱逐行共 64 件资产及 1 件共用底座。底座由舞台管理。
-- 未逐项给出流派的条目沿用既有种子或按地域、工艺补充编目，朝代沿用图谱各组分期。
-- 拆解工序按图谱节点列次序编号；演示位移以米为单位。
-- 考据索引：佛光寺东大殿实测研究 https://www.dpm.org.cn/Uploads/pdf/5075/T00028_00.pdf
-- 故宫藏四出头官帽椅 https://www.dpm.org.cn/collection/gear/229330.html
-- 故宫藏霸王枨方桌 https://www.dpm.org.cn/collection/gear/229663.html
-- 故宫藏王希孟千里江山图卷 https://www.dpm.org.cn/collection/paint/228354.html
-- 陕西历史博物馆藏三彩载乐骆驼俑 https://www.sxhm.com/collections/detail/509.html
-- 中国国家博物馆《弦歌匡坐对南山》 https://www.chnmuseum.cn/yj/xscg/xslw/201812/t20181224_33173.shtml
-- 湖北省博物馆、湖北省文物考古研究所九连墩楚墓发掘资料 https://img.cjyun.org.cn/a/10695/202303/76adee32725a5022b1ed8a5e15c15640.pdf
-- 宋代点茶参照蔡襄《茶录》、赵佶《大观茶论》；园林与大木分别参照《园冶》《营造法式》。
BEGIN;

INSERT INTO cultural_artifact (
    code, name, category, era, school, glb_url, bbox_json, mountable_wall, puzzle_locked,
    summary, craft_detail, tts_monologue, mortise_parts_json, tags
) VALUES
-- 图谱 1.1
('arch_pavilion_section', '江南歇山亭榭四层营造剖面', 'ARCH_SECTION', '两宋', '苏作', '/models/arch_pavilion_section.glb', '[2.4,2.95,2.4]'::jsonb, FALSE, FALSE,
 '取宋式大木铺作与江南园亭相参，四层截面从青石台基升至歇山黛瓦，一亭足以纳雨声与水光。',
 '歇山由上部两山面和下部四面坡合成。依《营造法式》的举折思路布置檩位，屋面荷载经椽、檩、铺作与柱传到石础。',
 '我在水边站了许久。石础托稳我的脚，斗拱挑开我的檐，来客凭栏时，雨便落在他们衣袖之外。',
 '[
  {"id":"YZ_Pav_01_Plinth","name":"青石台基与柱础","order":1,"delta":[0,-0.28,0],"desc":"台基扩大落地面积，覆盆石础承柱脚压力并隔开潮土，台沿散排檐水。"},
  {"id":"YZ_Pav_02_Columns","name":"檐柱与吴王靠","order":2,"delta":[0,0,0],"desc":"檐柱受屋架轴压，微侧脚与阑额维持柱网整体性；美人靠的坐槛反力由其下横枋和柱分担。"},
  {"id":"YZ_Pav_03_Dougong","name":"出跳斗拱铺作","order":3,"delta":[0,0.34,0],"desc":"栌斗承压，华拱逐跳向外传托撩檐，慢拱沿檐方向联结承托点，将出挑弯矩导回柱头。"},
  {"id":"YZ_Pav_04_Roof","name":"举折歇山屋面","order":4,"delta":[0,0.68,0],"desc":"递升的檩位形成折线坡度，椽将瓦面均布重送入诸檩，歇山两端以山面和斜坡收边。"}
 ]'::jsonb, '["歇山","铺作","举折"]'::jsonb),
('arch_huizhou_skywell', '徽派“四水归堂”马头墙天井五层剖面', 'ARCH_SECTION', '明清', '徽派', '/models/arch_huizhou_skywell.glb', '[2.8,3.1,2.8]'::jsonb, FALSE, TRUE,
 '取徽州民居天井、穿斗堂屋与阶梯马头墙，重现四面檐水归于一庭的日常景象。',
 '柱枋与穿枋维持堂屋构架，山墙分隔相邻屋面。四坡内倾，檐水落入天井，经石槽向外导排。',
 '我是堂屋之间的一方天。雨从四角来到我身边，循青石槽出去，晴后只留一方明亮的云影。',
 '[
  {"id":"YZ_Hui_01_SkywellPool","name":"青石天井池与基座","order":1,"delta":[0,-0.32,0],"desc":"青石铺地预留通向池槽的找坡，梁柱立于独立石础上，天井收水经沟渠导排。"},
  {"id":"YZ_Hui_02_HallFrame","name":"堂屋穿斗柱网及隔扇","order":2,"delta":[0,-0.06,0],"desc":"穿枋贯联竖柱、削减柱架侧摇，柱顶承托檩条；隔扇格心分隔堂屋与内庭。"},
  {"id":"YZ_Hui_03_CarvedBeam","name":"冬瓜梁、雀替及楼层","order":3,"delta":[0,0.26,0],"desc":"横梁承接楼板及其上使用荷载，雀替缩短梁端有效净跨并改善梁柱节点局部支承。"},
  {"id":"YZ_Hui_04_MatouWall","name":"阶梯封火马头墙","order":4,"delta":[0,0.56,0],"desc":"山墙砖石将自重沿墙体传下，阶梯高出相邻瓦面，减少火经接续屋面蔓延的路径。"},
  {"id":"YZ_Hui_05_InwardRoof","name":"内倾黛瓦屋面","order":5,"delta":[0,0.88,0],"desc":"檩、椽与瓦沿天井找坡，瓦面自重向两侧承檩处传递，雨水集中落至石槽控制的边线。"}
 ]'::jsonb, '["徽州民居","四水归堂","马头墙"]'::jsonb),
('arch_siheyuan_chuihua', '京派四合院“一殿一卷”垂花门五层剖面', 'ARCH_SECTION', '明清', '京作', '/models/arch_siheyuan_chuihua.glb', '[2.5,3.05,2.2]'::jsonb, FALSE, TRUE,
 '取北京四合院内外院间的垂花门，门前垂莲如未放之花，过门方见深院。',
 '四柱将屋架荷载传至石础，垂莲柱由悬挑木构承挂。模型以相接的卷棚与歇山屋面展示勾连搭交角和汇水处。',
 '我立在外院与内宅之间。客人先看见我的两朵垂莲，再沿灰砖甬路，走进满庭日色。',
 '[
  {"id":"YZ_Chui_01_DrumPlinth","name":"青白石须弥座与抱鼓石","order":1,"delta":[0,-0.3,0],"desc":"柱脚由础石分压隔潮，抱鼓石局部约束门框根部，并与门槛形成进深明确的边界。"},
  {"id":"YZ_Chui_02_GatePosts","name":"四柱与棋盘攒边屏门","order":2,"delta":[0,-0.04,0],"desc":"四柱承屋架轴压，门扇自重由轴枢回到门框，攒边框约束门心板的平面外挠曲。"},
  {"id":"YZ_Chui_03_LotusPendants","name":"双垂莲柱及雕花雀替","order":3,"delta":[0,0.24,0],"desc":"垂柱与雀替依托挑出的额枋及木枋榫头，悬挂件的自重产生偏心弯矩，由横木传回柱身。"},
  {"id":"YZ_Chui_04_PaintedBeam","name":"苏式彩画额枋与麻叶斗拱","order":4,"delta":[0,0.52,0],"desc":"额枋贯联檐柱并承上部挑件，斗拱扩大托檐支承面；彩画覆盖木面并显露构件边界。"},
  {"id":"YZ_Chui_05_TwinRoof","name":"勾连搭卷棚与歇山顶","order":5,"delta":[0,0.84,0],"desc":"两屋分向起坡，共接处处理瓦沟汇水；相交檩椽各归本段梁架，交界支承需要连续。"}
 ]'::jsonb, '["四合院","垂花门","勾连搭"]'::jsonb),
('arch_tang_dougong', '佛光寺盛唐“七铺作双抄双下昂”斗拱解剖', 'ARCH_SECTION', '盛唐', '晋作', '/models/arch_tang_dougong.glb', '[2.1,2.35,2.1]'::jsonb, FALSE, TRUE,
 '以五台山佛光寺东大殿柱头铺作为据，展示唐构深檐。实物重建于唐大中十一年（857），属晚唐。',
 '七铺作双杪双下昂逐跳出挑，斗承受局部压应力，华拱与下昂传递出檐荷载。昂尾伸入内架，借上部重量与支承平衡外挑弯矩。',
 '我伏在佛光寺的檐下，一斗一拱地伸出阴影。檐椽挑得深，山雨就离殿门远些。',
 '[
  {"id":"YZ_Dg_01_ColumnLudou","name":"梭柱、普拍枋及大栌斗","order":1,"delta":[0,-0.32,0],"desc":"柱头以栌斗承集中压应力，枋沿面阔联结柱列。剖面采用图谱指定的构件组合。"},
  {"id":"YZ_Dg_02_FirstHua","name":"第一跳偷心华拱与泥道慢拱","order":2,"delta":[0,-0.08,0],"desc":"第一跳华拱以短臂挑托；该跳外端省横拱，柱心沿面阔方向仍有泥道拱承托。"},
  {"id":"YZ_Dg_03_SecondHua","name":"第二跳华拱及瓜子重拱","order":3,"delta":[0,0.18,0],"desc":"第二跳增大出挑，两向叠置的拱斗扩大支承点，并将外侧竖向反力传回下部华拱。"},
  {"id":"YZ_Dg_04_DoubleAng","name":"批竹昂嘴与双下昂","order":4,"delta":[0,0.46,0],"desc":"下昂斜贯铺作，昂嘴前端有檐部反力，昂尾在里转架中受约束，形成平衡深檐的杠杆。"},
  {"id":"YZ_Dg_05_EavePurlin","name":"令拱耍头及撩檐槫","order":5,"delta":[0,0.78,0],"desc":"令拱承托檐端槫枋，槫条沿檐汇合椽反力，逐朵将荷载分给柱头铺作。"}
 ]'::jsonb, '["佛光寺","双杪双下昂","七铺作"]'::jsonb),
('arch_moon_gate_wall', '苏式云墙满月洞门借景四层剖面', 'ARCH_SECTION', '明清', '苏作', '/models/arch_moon_gate_wall.glb', '[2.6,2.55,1.4]'::jsonb, FALSE, FALSE,
 '以《园冶》所述因借之意组织粉墙、圆洞与竹石，让有限门幅框住园中一段流景。',
 '圆洞用楔形砖沿弧线砌出砖券，洞顶荷载沿券线传向两肩及墙垛。黛瓦压顶出滴保护粉墙，石脚挡溅水。',
 '我把墙中间留空。你站近时只见一竿竹，再退一步，太湖石和半片天便同在我怀里。',
 '[
  {"id":"YZ_Moon_01_StoneBase","name":"青石勒脚与花街铺地","order":1,"delta":[0,-0.26,0],"desc":"勒脚扩展墙脚承面并耐雨溅，卵石铺地以透缝和找坡排走洞口聚水。"},
  {"id":"YZ_Moon_02_WhiteWall","name":"粉墙与砖璇圆门","order":2,"delta":[0,0.02,0],"desc":"砖券利用沿弧压力跨过门洞，两侧墙垛抵抗水平推力，完整券圈限制洞缘裂移。"},
  {"id":"YZ_Moon_03_TileCrest","name":"黛瓦压顶及花脊","order":3,"delta":[0,0.38,0],"desc":"压顶外挑形成滴水线，减少粉墙进水，瓦脊自重下传至连续墙身。"},
  {"id":"YZ_Moon_04_BambooRock","name":"太湖瘦石及修竹","order":4,"delta":[0,0.16,-0.36],"desc":"石脚以埋根或基垫抵抗倾覆，竹石各自落地并退在墙后，以前后距离构成独立对景。"}
 ]'::jsonb, '["月洞门","砖券","框景"]'::jsonb),
-- 图谱 1.2
('song_pingtouan', '宋式夹头榫平头画案', 'FURNITURE', '两宋', '苏作', '/models/mortise_song_table.glb', '[1.72,0.8,0.72]'::jsonb, FALSE, FALSE,
 '本案以宋人画中长案的疏朗尺度和传世夹头榫几案为参，留一整面纸墨天地。',
 '腿顶开口夹持牙头，出榫承接案框。穿带横托面心抑制翘曲，槽内留量供板料随湿度涨缩，侧枨约束足端张移。',
 '我是平头画案，长足托起一张素纸。梅雨来时，我容面心略宽几分，秋凉时又让它轻轻收回。',
 '[
  {"id":"YZ_SongTable_01_TopPanel","name":"攒边打槽案面","order":1,"delta":[0,0.34,0],"desc":"格肩榫使案框转角闭合，嵌入槽内的面心保有顺势涨缩量，荷载经四边与穿带下传。"},
  {"id":"YZ_SongTable_02_SupportBars","name":"鸠尾走马穿带","order":2,"delta":[0,0.15,0],"desc":"穿带缩短面板受弯跨距，燕尾断面限制板面上拱，顺穿带方向仍应预留木材伸缩余量。"},
  {"id":"YZ_SongTable_03_ApronSpandrels","name":"卷云牙板及牙头","order":3,"delta":[0,0.02,0],"desc":"牙头嵌夹口，牙板扩大腿顶和案框之间抗侧摇的受力臂，分散案沿偏压。"},
  {"id":"YZ_SongTable_04_SplitTopLegs","name":"侧脚夹头榫案足","order":4,"delta":[0,-0.18,0],"desc":"足顶开槽夹牙头，双榫将腿接到案框；略有侧脚的腿扩大地面支承范围。"},
  {"id":"YZ_SongTable_05_SideStretchers","name":"两侧横枨","order":5,"delta":[0,-0.3,0],"desc":"直榫横枨限制前后腿外张并联结两足，正面少设障碍以容膝。"}
 ]'::jsonb, '["夹头榫","攒边打槽","画案"]'::jsonb),
('ming_quanyi', '明式黄花梨五接圈椅', 'FURNITURE', '明清', '苏作', '/models/mortise_ming_chair.glb', '[0.64,0.96,0.52]'::jsonb, FALSE, FALSE,
 '明式圈椅以圆材椅圈与方座相济，黄花梨自然纹理衬出从搭脑向扶手下落的一笔弧线。',
 '五段椅圈以楔钉榫接合，靠背与联帮棍将倚靠力送到座框。赶枨高低错开，避免腿足同一截面多向开卯。',
 '我是五接圈椅。手掌从搭脑滑向扶手，摸不到陡折，坐久了背仍有一处稳稳的依托。',
 '[
  {"id":"YZ_MingChair_01_CrestRing","name":"五接楔钉榫椅圈","order":1,"delta":[0,0.32,0],"desc":"弧材搭接处由销楔抑制滑移，椅圈承受手臂的压载和起坐外撑力。"},
  {"id":"YZ_MingChair_02_SBackSplat","name":"S 形靠背板","order":2,"delta":[0,0.16,-0.15],"desc":"背板承弯，把倚靠水平力分别传向搭脑和座框，曲面令受压分布贴近腰背。"},
  {"id":"YZ_MingChair_03_PostsAndSpindles","name":"鹅脖与联帮棍","order":3,"delta":[0,0.11,0.09],"desc":"鹅脖承托扶手前段，联帮棍把扶手中段的弯曲反力送回座框边梃。"},
  {"id":"YZ_MingChair_04_MiteredSeat","name":"格肩榫藤席座框","order":4,"delta":[0,-0.02,0],"desc":"藤屉受张形成座面，围边承水平拉力并把人重传给腿脚上的榫肩。"},
  {"id":"YZ_MingChair_05_ApronAndStretchers","name":"券口牙子与赶枨","order":5,"delta":[0,-0.22,0],"desc":"牙条抵抗座框角变，前低、侧中、后高的枨错开卯眼，保留腿足同一高度的有效截面。"}
 ]'::jsonb, '["黄花梨","楔钉榫","步步高赶枨"]'::jsonb),
('mortise_babu_bed', '明代江南千工拔步床（屋中之屋）', 'FURNITURE', '明清', '苏作', '/models/mortise_babu_bed.glb', '[2.2,2.18,1.85]'::jsonb, FALSE, FALSE,
 '取明清江南拔步床的围合方式，在踏步、前廊与床榻间留出起居尺度，一榻宛如小屋。',
 '地平台统合床柱与前廊落脚点，床屉由四边床梃承托。挂落轻设于额枋下，帐顶荷载循上框、立柱向下传递。',
 '我是卧房里的一间小屋。迈上地平先到前廊，穿过花罩才见藤榻，帘一垂，灯声与脚步都远了。',
 '[
  {"id":"YZ_Babu_01_BasePlatform","name":"回纹踏步地平","order":1,"delta":[0,-0.28,0],"desc":"踏步将地面高差分级，地平台联接床柱与前廊底框，竖向荷载分到各落地点。"},
  {"id":"YZ_Babu_02_CorridorRail","name":"前廊围栏及小茶桌","order":2,"delta":[0,-0.05,0.32],"desc":"栏板与框梃抵抗侧推，限定位于高台边缘的通行面，桌架独自承茶具重。"},
  {"id":"YZ_Babu_03_BedFrame","name":"四柱攒边藤席床榻","order":3,"delta":[0,0.04,-0.12],"desc":"藤席张拉于床框，横带缓和中段挠度，四柱依据榫肩承压传入底平台。"},
  {"id":"YZ_Babu_04_ScreenPanels","name":"三面万字锦围屏","order":4,"delta":[0,0.28,-0.22],"desc":"格心荷载由边梃收住，围屏接入角柱与横档，减少独立竖件平面外摇摆。"},
  {"id":"YZ_Babu_05_GualuoFrieze","name":"冰裂纹挂落花罩","order":5,"delta":[0,0.52,0.16],"desc":"挂落通过额枋下的边框承挂，轻格心逐档连结，保持前廊开口通透。"},
  {"id":"YZ_Babu_06_CanopyTop","name":"盝顶承尘与帐顶","order":6,"delta":[0,0.82,0],"desc":"上框推定四柱间距，轻质承尘荷载通过横架和柱头下传，微型斗拱承托前沿。"}
 ]'::jsonb, '["拔步床","围屏","江南家具"]'::jsonb),
('mortise_luban_lock', '六根鲁班锁（十字暗榫心法标本）', 'DECOR', '两宋', '晋作', '/models/mortise_luban_lock.glb', '[0.56,0.56,0.56]'::jsonb, FALSE, TRUE,
 '六杆十字互锁的教学标本，以鲁班锁之习称入藏。两宋是本馆编目分组，此形制的确切起源尚无定论。',
 '三轴各有两杆，缺口让出正交杆件的穿行空间。末根无缺口锁心填满最后的退让位，约束各杆的平移自由度。',
 '我有六根木条。前五根各让一步，第六根走进来，方才松动的十字便成了整整一拳。',
 '[
  {"id":"YZ_Luban_01_PillarX1","name":"横向左梁","order":1,"delta":[-0.28,0,0],"desc":"左梁槽肩与竖杆侧边相抵，限制横竖杆件相交处的相对位移。"},
  {"id":"YZ_Luban_02_PillarX2","name":"横向右梁","order":2,"delta":[0.28,0,0],"desc":"右梁与同轴左梁共同围出侧向通槽，受力时两侧槽肩分担挤压。"},
  {"id":"YZ_Luban_03_PillarY1","name":"竖向上梁","order":3,"delta":[0,0.28,0],"desc":"上梁缺口跨过横梁，形成竖向夹边；搭接深度决定肩部有效截面。"},
  {"id":"YZ_Luban_04_PillarY2","name":"竖向下梁","order":4,"delta":[0,-0.28,0],"desc":"下梁补齐竖向承接面，和上梁相夹，给前后轴杆保留贯穿的通路。"},
  {"id":"YZ_Luban_05_PillarZ1","name":"进深后梁","order":5,"delta":[0,0,-0.28],"desc":"后梁先穿入相交空隙，缺口完成第三轴约束，并留出末根木键移入位置。"},
  {"id":"YZ_Luban_06_KeyPinZ2","name":"无缺口锁心柱","order":6,"delta":[0,0,0.38],"desc":"锁心末装，沿进深轴占满可退让的通道；回抽此件后，其余五杆才重获拆卸自由度。"}
 ]'::jsonb, '["鲁班锁","三轴互锁","木作益智"]'::jsonb),
('mortise_jiaoyi_chair', '明代黄花梨圆后背折叠交椅', 'FURNITURE', '明清', '京作', '/models/mortise_jiaoyi_chair.glb', '[0.68,0.98,0.58]'::jsonb, FALSE, FALSE,
 '取传世黄花梨圆后背交椅的可携形制，五接椅圈与交叉折腿并置，静时可坐，行时可收。',
 '前后脚以金属轴钉相铰，受张的软屉把坐重分给两侧横梁。足端铜件护木，踏脚与托泥稳定展开时的下架。',
 '我从行箧里起身，只消向两边一展。铜轴转过半弧，座绦绷紧，就能请远行人坐下。',
 '[
  {"id":"YZ_Jiaoyi_01_CrestRail","name":"五接椅圈及荷叶铜饰","order":1,"delta":[0,0.32,0],"desc":"五接弧木传递手扶与倚靠的力，接缝局部以铜件围护，减轻反复收展导致的木缘磨损。"},
  {"id":"YZ_Jiaoyi_02_CarvedSplat","name":"麒麟云纹靠背","order":2,"delta":[0,0.16,-0.16],"desc":"攒框以两侧边料引导背部弯矩，透雕心板留出纹样开口，边框连接椅圈与下座。"},
  {"id":"YZ_Jiaoyi_03_WovenSeat","name":"丝绦软屉","order":3,"delta":[0,0.04,0],"desc":"编织座面受张，重量沿座梁分到前后折腿。椅收折时丝绦随梁间距离缩短而合拢。"},
  {"id":"YZ_Jiaoyi_04_CrossLegs","name":"交叉折叠腿及黄铜轴钉","order":4,"delta":[0,-0.16,0],"desc":"中间轴钉连接两副交叉腿、允许绕轴旋转，并在张开时传剪，足端由地面提供支承反力。"},
  {"id":"YZ_Jiaoyi_05_FootrestBase","name":"活络脚踏及铜包角托泥","order":5,"delta":[0,-0.32,0.18],"desc":"脚踏由下架接住足压，托泥增加横向稳定；包角分散局部碰撞并护住木端。"}
 ]'::jsonb, '["交椅","软屉","轴钉"]'::jsonb),
('mortise_guantou_cabinet', '明式黄花梨圆角柜（木轴门枢结构）', 'FURNITURE', '明清', '苏作', '/models/mortise_guantou_cabinet.glb', '[0.96,1.82,0.48]'::jsonb, FALSE, TRUE,
 '取明式圆角柜柜帽出檐、四足微侧的轮廓，温润柜门后收卷轴与砚匣。',
 '门梃延伸成上下木轴，轴窝共同限定门扇转向。侧脚使上下枢点微错，门扇转动时略有起落；闩杆与面叶用于闭合定位。',
 '我是圆角柜。手指才离开面叶，木轴转了小半圈，书卷就回到一柜幽静的木香里。',
 '[
  {"id":"YZ_Cab_01_TopCap","name":"出檐攒边柜帽","order":1,"delta":[0,0.36,0],"desc":"顶框闭合后约束四立柱间距并接纳上轴窝，出檐保护门轴上端。"},
  {"id":"YZ_Cab_02_SplayedFrame","name":"侧脚四柱柜体及层板","order":2,"delta":[0,0.0,0],"desc":"四柱下宽上收，扩大支承多边形，侧框和层板连接竖材、缩短个别柱段的自由长度。"},
  {"id":"YZ_Cab_03_PivotDoors","name":"双扇木轴门","order":3,"delta":[0,0.04,0.34],"desc":"门上下木轴入两轴窝，受门扇剪力及偏心自重；轴线微倾使开闭时门重可产生轻微回转趋势。"},
  {"id":"YZ_Cab_04_CenterStile","name":"活动闩杆及白铜面叶","order":4,"delta":[0,0.04,0.52],"desc":"中闩对位后约束两门扇的横移和翻开，白铜面叶承受门扣的摩擦并保护局部木纹。"},
  {"id":"YZ_Cab_05_BaseApron","name":"壶门牙条及底枨","order":5,"delta":[0,-0.28,0],"desc":"底枨保持腿脚之间距离，牙条加大框角高度并把下部侧推分给相邻立柱。"}
 ]'::jsonb, '["圆角柜","木门轴","侧脚"]'::jsonb),
('mortise_fangjiao_stand', '宋式高束腰霸王枨香花几', 'FURNITURE', '两宋', '苏作', '/models/mortise_fangjiao_stand.glb', '[0.52,0.88,0.52]'::jsonb, FALSE, FALSE,
 '以宋式香几陈设意趣和传世高束腰霸王枨家具为参，取高脚托起一枝花的疏秀。',
 '四条曲枨从腿内侧斜联至面底，减少腿足外张和面框侧摇。高束腰绦环板收轮廓，托泥连结足端并扩大支承。',
 '我是香花几。长腿弯得舒展，四根曲枨暗中收住架势，案上只消一瓣兰花便觉满室。',
 '[
  {"id":"YZ_Stand_01_TopFrame","name":"冰盘沿攒边几面","order":1,"delta":[0,0.34,0],"desc":"格肩榫围框支承面心，内部板面将花器荷载向四周分散并传给腿、枨。"},
  {"id":"YZ_Stand_02_HighWaist","name":"高束腰绦环板","order":2,"delta":[0,0.16,0],"desc":"束腰框把面下空间环合，鱼门洞可见层次；洞周连续立、横料保留传压路径。"},
  {"id":"YZ_Stand_03_BawangStruts","name":"曲形霸王枨","order":3,"delta":[0,0.02,0],"desc":"S 形枨斜连足柱与桌面下方，缩短腿顶有效悬臂，限制受偏压时的外张与侧摇。"},
  {"id":"YZ_Stand_04_CabrioleLegs","name":"抱肩榫三弯足","order":4,"delta":[0,-0.16,0],"desc":"腿足榫肩贴住牙条遮住角缝；曲腿靠顺纹木料传递轴力及由曲率引起的弯矩。"},
  {"id":"YZ_Stand_05_BaseStretcher","name":"格肩托泥框","order":5,"delta":[0,-0.32,0],"desc":"封闭底框限制四足相对张移，扩大足端传向地面的承压面。"}
 ]'::jsonb, '["霸王枨","高束腰","香花几"]'::jsonb),
-- 图谱 2.1
('win_icecrack', '苏式冰裂纹木格漏窗', 'WINDOW', '明清', '苏作', '/models/win_icecrack.glb', '[1.92,1.56,0.06]'::jsonb, TRUE, FALSE,
 '从江南园窗的裂冰格心取意，斜长短棂交汇，日影碎若薄冰初解。',
 '外框收住不等长棂段，节点按来料方向刻口攒接。模型以不规则多边形留孔，重现夕照格影。',
 '我是冰裂纹漏窗，寒冰借我一身纹理。日头斜过粉墙，我便将它裁成满地碎玉。',
 '[]'::jsonb, '["漏窗","冰裂纹","苏式园林"]'::jsonb),
('win_begonia', '江南海棠步步锦花窗', 'WINDOW', '明清', '苏作', '/models/win_begonia.glb', '[1.92,1.56,0.06]'::jsonb, TRUE, FALSE,
 '四瓣海棠置于窗心，外接步步锦几何网，沿用江南装折中以曲形开光配方格的方法。',
 '海棠曲框分段挖制并拼合，横竖棂在分档处搭接，曲框将周围短棂收口。',
 '我是海棠花窗。花枝过了春会谢，我的四瓣春色却日日被天光重新描过。',
 '[]'::jsonb, '["海棠开光","步步锦","花窗"]'::jsonb),
('win_song_lattice', '宋式密直棂上支摘窗', 'WINDOW', '两宋', '苏作', '/models/win_song_lattice.glb', '[1.92,1.56,0.28]'::jsonb, TRUE, FALSE,
 '以《营造法式》小木作的直棂语汇与传统支摘窗构造合成宋韵窗样。',
 '上扇以撑杆外支通风，下扇可摘换。密直棂把宽窗光切成细条，浅角入射时窗影如弦。',
 '我是直棂支摘窗，晴天支起上扇，便替琴案收进一阵风，也收进一地平行的光。',
 '[]'::jsonb, '["直棂","支摘窗","小木作"]'::jsonb),
('win_wanzi_fret', '明清万字不到头吉祥花窗', 'WINDOW', '明清', '京作', '/models/win_wanzi_fret.glb', '[1.92,1.56,0.06]'::jsonb, TRUE, FALSE,
 '以万字回转连成通幅花窗，折角不断，寓吉庆绵长。',
 '短棂在转折和交会处错搭，四周连续纹样随边框裁齐。侧光将回旋轮廓投到室内素墙。',
 '我是万字不到头花窗，一笔折复一笔。太阳走过格心，墙上便多了一幅长长的回纹。',
 '[]'::jsonb, '["万字纹","攒棂","吉祥纹样"]'::jsonb),
('win_turtle_hex', '锦地龟背六角攒斗漏窗', 'WINDOW', '明清', '徽派', '/models/win_turtle_hex.glb', '[1.92,1.56,0.06]'::jsonb, TRUE, FALSE,
 '龟背锦取连续六边形，常见于传统小木和装饰纹样，以整片蜂巢般的格心寓寿。',
 '三向短棂在节点攒接，由外框约束边缘自由端。孔格错排，投影也随日光在地面错开。',
 '我是龟背漏窗。每只六角都牵着邻格，午后的光顺路铺开，像一匹无人织完的锦。',
 '[]'::jsonb, '["龟背锦","六角攒接","漏窗"]'::jsonb),
('win_moon_round', '姑苏满月套梅花圆洞窗', 'WINDOW', '明清', '苏作', '/models/win_moon_round.glb', '[1.92,1.56,0.08]'::jsonb, TRUE, FALSE,
 '姑苏园林的外方内圆框景，窗芯添五瓣梅花，方框之内宛如展扇。',
 '圆套由分段弧木拼接后嵌入方框，梅花棂收在圆套内。双重轮廓给通风的孔隙一道清晰边界。',
 '我是满月套梅花窗。日间借晴竹，薄暮借月色，一扇窗替一整面墙留住寒梅。',
 '[]'::jsonb, '["满月窗","梅花棂","框景"]'::jsonb),
('win_guang_manzhou', '广作岭南五彩套色满洲窗', 'WINDOW', '明清', '广作', '/models/win_guang_manzhou.glb', '[1.92,1.56,0.07]'::jsonb, TRUE, FALSE,
 '取晚清岭南传统宅园的彩色玻璃窗样，透明、套色玻片在小格内错落。',
 '木棂分隔并夹持玻片，套色玻璃可借雕刻或蚀刻露出底层色。模型以红、蓝、琥珀色模拟透光。',
 '我是岭南满洲窗。烈日进门，也要穿过我的红蓝小格，才在砖地上落成几方温软的颜色。',
 '[]'::jsonb, '["满洲窗","套色玻璃","岭南建筑"]'::jsonb),
('win_tang_pozi', '盛唐朱漆三棱破子直棂窗', 'WINDOW', '盛唐', '晋作', '/models/win_tang_pozi.glb', '[1.92,1.56,0.08]'::jsonb, TRUE, FALSE,
 '以唐代木构直棂窗为形制参照，取破子棂三棱截面与朱漆，呈现晋地唐风。',
 '纵棂以端榫入上下横框，尖棱朝向光侧。肋条截面遇斜照时明暗面相分，投影仍保持简明的平行节奏。',
 '我是朱漆破子窗。我的棂条只一排，早光从一侧点亮尖棱，便显出整堵墙的舒朗。',
 '[]'::jsonb, '["破子棂","唐构","直棂窗"]'::jsonb),
('door_gefan_four', '宋明四抹头绦环板隔扇门', 'WINDOW', '两宋', '苏作', '/models/door_gefan_four.glb', '[1.8,2.2,0.08]'::jsonb, TRUE, FALSE,
 '取宋至明隔扇门的可开合分隔方式，裙板稳实，格心透光。',
 '四扇以边梃、横抹组成扇框，绦环板和裙板嵌入横抹之间，上部攒棂。扇扇分启，单扇宽度与开合回转均可控制。',
 '我是四抹隔扇门。晨起开两扇，屋里先亮一半；午后四扇齐开，两间屋就连在一处。',
 '[]'::jsonb, '["隔扇","绦环板","裙板"]'::jsonb),
('partition_moon_gate', '室内博古满月洞门框景隔断', 'WINDOW', '明清', '苏作', '/models/partition_moon_gate.glb', '[2.2,2.15,0.32]'::jsonb, FALSE, FALSE,
 '以园中月洞门移作室内框景，两侧博古格兼安卷册与清供。',
 '圆套和侧架用横竖框联结，底脚加深承托竖向框架。须给圆洞净口留通行空间，格架重件宜下置。',
 '我把园里的圆门请入客厅。过了我的圆框是灯下茶席，两翼的瓷瓶把远处只露半分。',
 '[]'::jsonb, '["博古格","月洞","落地隔断"]'::jsonb),
-- 图谱 2.2
('era_han_low_mat', '秦汉蒲草编织筵席与朱黑漆案', 'FURNITURE', '秦汉', '楚作', '/models/era_han_low_mat.glb', '[1.65,0.44,1.15]'::jsonb, FALSE, FALSE,
 '以马王堆汉墓所见漆食器与席地起居传统为参，蒲编筵席铺陈于朱黑矮案之前。',
 '蒲草顺逆相压成席，边缘绞缉收束；矮案木胎上髹漆，席面与用器落在不同的高度层。',
 '我是蒲筵和矮案。请屈膝席前，朱黑案面就在手边，一盏温酒伸手可及。',
 '[]'::jsonb, '["席居","漆案","马王堆"]'::jsonb),
('han_pingji_armrest', '战国秦汉三足弧形朱漆凭几', 'FURNITURE', '秦汉', '楚作', '/models/han_pingji_armrest.glb', '[0.78,0.36,0.28]'::jsonb, FALSE, FALSE,
 '凭几供席坐者肘倚，也见于礼仪陈设。弧木三足取战国秦汉凭具的低伏轮廓。',
 '三落足形成稳定支承面，弧形凭板受肘压后沿三支脚传地。木胎髹漆令扶凭面平滑耐摩。',
 '我是三足凭几。你在蒲席上坐得久了，把手肘递给我，像把一时的倦意交给老友。',
 '[]'::jsonb, '["凭几","三足","髹漆"]'::jsonb),
('han_boshan_censer', '西汉错金青铜仙山博山炉', 'DECOR', '秦汉', '汉作', '/models/han_boshan_censer.glb', '[0.26,0.34,0.26]'::jsonb, FALSE, FALSE,
 '满城汉墓错金博山炉提供仙山炉盖的实物参照。峰峦之间的烟缕映照汉人对海上神山的想象。',
 '青铜炉体承香，山形空透炉盖分散出烟，错金以金丝或片嵌入预刻槽后磨平，光线映出峰脚细纹。',
 '我是博山炉，一身峰谷藏在青铜盖里。香烟从嶙峋处出来，半寸青霭也有了山势。',
 '[]'::jsonb, '["博山炉","错金","满城汉墓"]'::jsonb),
('han_lianhe_drum', '楚汉漆绘虎座凤架悬鼓摆件', 'DECOR', '秦汉', '楚作', '/models/han_lianhe_drum.glb', '[0.68,0.86,0.32]'::jsonb, FALSE, FALSE,
 '九连墩楚墓出土虎座鸟架鼓可为参。模型将蹲虎、昂凤与悬鼓缩为楚汉漆绘陈设。',
 '虎座为架体扩展支承面，两鸟托住悬挂点，鼓体悬绳释放振动。彩漆沿羽翅、虎背及圆鼓分区描绘。',
 '我是双虎驮双鸟的一面鼓。鼓锤将落未落，朱漆凤颈已经先一步昂向天光。',
 '[]'::jsonb, '["楚漆器","虎座鸟架鼓","悬鼓"]'::jsonb),
('han_eating_an', '汉代蹄足朱漆食案配羽觞耳杯', 'FURNITURE', '秦汉', '楚作', '/models/han_eating_an.glb', '[0.92,0.26,0.54]'::jsonb, FALSE, FALSE,
 '汉代墓葬所见漆案和耳杯呈现分案列食之趣。模型在低案上置羽觞，供席地者举饮。',
 '木质朱漆案下设蹄足，足端略张以稳定案面。耳杯两侧伸耳可持，杯与案构成一套模型。',
 '我是蹄足食案。两耳小杯在我背上，来客伸袖轻取，朱色一闪，便是一席的开端。',
 '[]'::jsonb, '["食案","羽觞","朱漆"]'::jsonb),
-- 图谱 2.3
('tang_box_bed', '盛唐朱漆描金壶门箱形床榻', 'FURNITURE', '盛唐', '晋作', '/models/tang_box_bed.glb', '[1.88,0.52,1.06]'::jsonb, FALSE, FALSE,
 '参考唐代墓室图像中的围座和壶门轮廓，化为朱漆描金的箱形榻。',
 '箱形围板将座面荷载传向四周下框，壶门开口在侧板中段减虚，转折处由连续边框约束。',
 '我是唐风箱榻。朱漆铺得厚，壶门开得舒展，论诗的人在我身上坐到檐月升起。',
 '[]'::jsonb, '["壶门","箱榻","描金"]'::jsonb),
('tang_crescent_stool', '唐代螺钿宝相花月牙坐墩', 'FURNITURE', '盛唐', '唐风', '/models/tang_crescent_stool.glb', '[0.52,0.44,0.4]'::jsonb, FALSE, FALSE,
 '取唐风宝相花与跨域席坐意趣制成月牙坐墩，以一圈螺钿点亮木胎。',
 '弯形座面由下架分担压力，镶嵌贝片随色光配入浅槽，细磨后与漆面齐平。',
 '我是月牙坐墩。夜宴散后，剩下窗前的一钩月，照亮我膝上的一朵宝相花。',
 '[]'::jsonb, '["螺钿","宝相花","坐墩"]'::jsonb),
('tang_sancai_camel', '唐三彩胡人载乐骆驼博古件', 'DECOR', '盛唐', '长安唐作', '/models/tang_sancai_camel.glb', '[0.42,0.52,0.22]'::jsonb, FALSE, FALSE,
 '取国博与陕历博所藏三彩载乐骆驼俑的母题，将驼背胡乐缩成一件博古陈设。',
 '三彩低温铅釉受热流淌交融，模型取黄、绿、白三色。人物与驮架以分层轮廓显出高低。',
 '我是背着胡乐远来的骆驼。一路风沙落在黄釉上，驮架上的小乐班仍奏着长安听过的曲子。',
 '[]'::jsonb, '["唐三彩","载乐","胡俑"]'::jsonb),
('tang_pipa_stand', '盛唐螺钿五弦曲颈琵琶连立架', 'DECOR', '盛唐', '唐风', '/models/tang_pipa_stand.glb', '[0.44,1.08,0.36]'::jsonb, FALSE, FALSE,
 '以正仓院螺钿五弦琵琶与唐画曲项琵琶为两路造型来源，连立架制成可独置的乐器陈设。',
 '琴腹托架承重，背部支点分担侧倾；贝片按纹样镶入木胎，随入光角度在深色琴背上变彩。',
 '我是架上的五弦琵琶。琴腹迎着灯，螺钿一闪，像远行的人刚刚拨过一串弦。',
 '[]'::jsonb, '["五弦琵琶","螺钿","正仓院"]'::jsonb),
('tang_bronze_mirror', '盛唐海兽葡萄铜镜连宝座镜台', 'DECOR', '盛唐', '唐风', '/models/tang_bronze_mirror.glb', '[0.36,0.48,0.24]'::jsonb, FALSE, FALSE,
 '海兽与葡萄藤蔓是唐镜常见的复合装饰题材。本件以座架立镜，露出层层环绕的镜背。',
 '铜镜模型保留突起的钮、内区兽纹与外环藤蔓，镜面表现磨光。下沿坐入托槽，后架承住镜身。',
 '我是海兽葡萄镜。正面照鬓，转个身，葡萄枝和伏卧的瑞兽便一齐围上来。',
 '[]'::jsonb, '["海兽葡萄纹","铜镜","镜台"]'::jsonb),
-- 图谱 2.4
('song_guqin_table', '宋制仲尼式断纹古琴配琴砖卓', 'FURNITURE', '两宋', '苏作', '/models/song_guqin_table.glb', '[1.48,0.78,0.54]'::jsonb, FALSE, FALSE,
 '取仲尼式琴颈与腰部内收的外形，将宋琴漆面断纹和琴卓合为一件文房陈设。',
 '琴桌以修长面宽容纳七弦琴。琴底借琴轸一侧与足位留空保持可操作，漆面断纹表征胎、灰与漆层长期变化。',
 '我是琴桌上的仲尼琴。修指落在弦上，桌面让出一方余响，窗外一枝竹也像听见了。',
 '[]'::jsonb, '["仲尼式","断纹","琴卓"]'::jsonb),
('song_rose_chair', '宋式细圆材横棂玫瑰文椅', 'FURNITURE', '两宋', '苏作', '/models/song_rose_chair.glb', '[0.58,0.86,0.48]'::jsonb, FALSE, FALSE,
 '细圆材、矮靠背取宋画中高坐形象的清瘦比例，构型借鉴后世定型的玫瑰椅。',
 '横棂以端榫入背柱，扶手和座框形成侧向闭合。圆材在交接处保有顺纹余量，开卯错开防止削弱。',
 '我是细棂文椅。我的靠背低些，让案边窗光越过肩头，正落在摊开的纸上。',
 '[]'::jsonb, '["圆材","横棂","高坐"]'::jsonb),
('song_tea_whisk_set', '宋代兔毫建盏汤瓶茶筅点茶席', 'DECOR', '两宋', '建窑', '/models/song_tea_whisk_set.glb', '[0.48,0.24,0.32]'::jsonb, FALSE, FALSE,
 '参照蔡襄《茶录》及宋徽宗《大观茶论》所述点茶，撮入茶末、注汤击拂，黑盏可辨汤面颜色。',
 '汤瓶细流便于分次注水，竹筅细丝助悬混与起沫。兔毫色釉以铁系结晶纹理呈现束束细辉。',
 '我是兔毫盏和手边的汤瓶。热水细如一线，筅锋轻响几回，我便留下一盏白沫给客人看。',
 '[]'::jsonb, '["宋代点茶","兔毫盏","茶筅"]'::jsonb),
('song_incense_stand', '宋式五足梅花高香几配哥窑炉', 'FURNITURE', '两宋', '苏作', '/models/song_incense_stand.glb', '[0.44,0.92,0.44]'::jsonb, FALSE, FALSE,
 '取宋人焚香场景与五足花几轮廓，炉、几合置。炉面以传世哥窑式开片为表现参照。',
 '五足沿几面外缘分布，托圈回束足端。炉盖出烟孔留疏密，香炉落在梅花式几面中心。',
 '我是高香几，五足托住一炉薄烟。午后卷帘，先见我的影子，才闻到香。',
 '[]'::jsonb, '["焚香","花几","开片"]'::jsonb),
('song_scroll_rack', '宋代斑竹画斗与山水手卷缸', 'DECOR', '两宋', '苏作', '/models/song_scroll_rack.glb', '[0.38,0.68,0.38]'::jsonb, FALSE, FALSE,
 '以卷轴立收的文房习惯为参，竹画斗与山水卷同置，立卷高低有致。',
 '斑竹杆围束成架，底托承卷重，开口留出抓取余量。纸绢卷芯以收纳处的轻缓曲率表现。',
 '我是墙边画斗。卷紧时，我能收住满筒江山。读画的人抽出一卷，今天就多了一段山路。',
 '[]'::jsonb, '["画斗","卷轴","斑竹"]'::jsonb),
('celadon_vase', '汝窑天青釉胆瓶斜梅清供', 'DECOR', '两宋', '京作', '/models/celadon_vase.glb', '[0.28,0.52,0.22]'::jsonb, FALSE, FALSE,
 '以北宋汝窑传世器的天青釉色为参，将小口胆瓶与一枝斜梅合成案头清供。',
 '颈细腹垂，外轮廓由较窄的足托起。模型用淡天青、温润反光与细开片表现釉层。',
 '我是天青胆瓶。梅枝偏向一侧，我替它在案上站稳，等窗外新雪映亮瓶腹。',
 '[]'::jsonb, '["汝窑","天青釉","胆瓶"]'::jsonb),
('song_ding_lotus', '定窑白釉刻花荷口碗水培睡莲', 'DECOR', '两宋', '定窑', '/models/song_ding_lotus.glb', '[0.34,0.22,0.34]'::jsonb, FALSE, FALSE,
 '以宋代定窑白釉刻花器为参，将荷口浅碗化作养莲小景。',
 '荷瓣口沿随器壁起伏，白釉在刻线和沟槽内略聚。浅腹便于看到水面倒影，小盆中单置一朵莲。',
 '我是荷口白碗。莲刚醒时，刻花还睡在水底，等天光移动，才浮出几道很浅的白。',
 '[]'::jsonb, '["定窑","刻花","水培清供"]'::jsonb),
-- 图谱 2.5
('qiaotou_table', '明式翘头长条供案', 'FURNITURE', '明清', '苏作', '/models/qiaotou_table.glb', '[1.56,0.84,0.44]'::jsonb, FALSE, FALSE,
 '翘头案两端拱起，明式长条比例留足墙下展轴与陈设的横幅。',
 '取平案心和端部翘头构成连续轮廓，牙条与侧足支撑窄长案面，清供宜靠近脚架的承重线。',
 '我是厅前翘头案。两端卷起几分，留中间一段长直，等玉石、秋花与来客慢慢上场。',
 '[]'::jsonb, '["翘头案","条案","对景"]'::jsonb),
('luohan_bed', '宋韵三屏风独板罗汉床', 'FURNITURE', '明清', '京作', '/models/luohan_bed.glb', '[1.92,0.78,0.92]'::jsonb, FALSE, FALSE,
 '取明清传世三面围子罗汉床的构型，以独板阶梯围子寄寓宋韵。可在榻上盘坐，也可倚枕小憩。',
 '三面围子在转角相接，限位入床梃框边；床面下横枨和四足分担坐卧荷载。',
 '我是三面有围的罗汉床。晨间可倚我读卷，友人来时摆上一只小几，半榻就成了茶室。',
 '[]'::jsonb, '["罗汉床","围子","榻居"]'::jsonb),
('duobaoge_shelf', '错落博古多宝格书架', 'FURNITURE', '明清', '苏作', '/models/duobaoge_shelf.glb', '[1.08,1.96,0.32]'::jsonb, FALSE, FALSE,
 '从明清陈设格中取错落多宝格，层高随物调整，让书卷和小瓷各有一格留白。',
 '隔板连结竖向侧框，竖档缩短层板跨距。底柜收重物，高格留轻器，以降低重心。',
 '我是多宝格，高低藏着不同景色。最小一格是茶罐的家，最高一格只留给一寸空明。',
 '[]'::jsonb, '["多宝格","博古","陈设"]'::jsonb),
('screen_silk', '三扇素绢青绿山水折屏', 'FURNITURE', '两宋', '苏作', '/models/screen_silk.glb', '[1.32,1.78,0.28]'::jsonb, FALSE, FALSE,
 '青绿山水题材取宋画之意，按《长物志》所述明代室内屏具审美，制成素绢三扇障景。',
 '框边夹持张绷素绢，以合页连扇，可在地面折成稳定支撑。山水薄设色使自然光柔和散入。',
 '我是素绢折屏。折出一道浅弯，门外人的脚步便慢下来，越过我才看见茶案。',
 '[]'::jsonb, '["折屏","绢本","障景"]'::jsonb),
('ming_official_hat_chair', '明式黄花梨四出头官帽椅', 'FURNITURE', '明清', '苏作', '/models/ming_official_hat_chair.glb', '[0.62,1.12,0.52]'::jsonb, FALSE, FALSE,
 '故宫藏黄花梨四出头官帽椅可见搭脑和左右扶手的出头，本件取其简静线脚。',
 '搭脑、背柱与后腿形成连贯支点，鹅脖托住扶手，座下牙条与管脚枨约束前后侧摇。',
 '我是四出头官帽椅。搭脑两梢与扶手两梢各探出一点，坐者的肩背恰好安在中间。',
 '[]'::jsonb, '["四出头官帽椅","黄花梨","管脚枨"]'::jsonb),
('ming_drum_stool', '明清紫檀海棠开光坐鼓绣墩', 'FURNITURE', '明清', '京作', '/models/ming_drum_stool.glb', '[0.4,0.48,0.4]'::jsonb, FALSE, FALSE,
 '取明清坐墩鼓腹与海棠形开光，紫檀深色从洞口边缘映出绵密木纹。',
 '圈座、内竖料与下圈相接，开光沿边起线并保留立向承重料，圆形下沿均匀着地。',
 '我是海棠绣墩，圆肚子藏着四面小窗。扶我在帘边坐下，裙边也有一处好归拢。',
 '[]'::jsonb, '["绣墩","海棠开光","紫檀"]'::jsonb),
('ming_painting_cabinet', '明式万字纹亮格藏书立柜', 'FURNITURE', '明清', '苏作', '/models/ming_painting_cabinet.glb', '[0.98,1.88,0.44]'::jsonb, FALSE, FALSE,
 '取传世亮格柜上透下藏的次序，上格显卷帙，下柜收笺谱与匣盒。',
 '面框和隔板与连续立柱相接，万字格保留透气。重书分置下层，柜体较高宜倚实墙陈设。',
 '我是亮格立柜，明处给书脊，暗处给珍笺。暮色进屋，字迹先从上格一行行隐去。',
 '[]'::jsonb, '["亮格柜","藏书","万字纹"]'::jsonb),
('qing_zitan_throne_screen', '京作紫檀嵌掐丝珐琅三折座屏', 'FURNITURE', '明清', '京作', '/models/qing_zitan_throne_screen.glb', '[1.68,1.62,0.36]'::jsonb, FALSE, FALSE,
 '取清宫陈设中的紫檀座屏与金属胎掐丝珐琅，三面分展如一幅有厚度的屏画。',
 '紫檀框托住珐琅板，画面由掐丝分色、填釉烧制呈现。中扇与侧扇在枝口收稳，宽脚分散板重。',
 '我是紫檀座屏。一寸寸铜丝在我胸前拐弯，灯近时，釉里的碧水就先亮起来。',
 '[]'::jsonb, '["京作","紫檀","掐丝珐琅"]'::jsonb),
-- 图谱 2.6
('lantern_bamboo', '非遗东阳竹编落地宫灯', 'DECOR', '当代', '苏作', '/models/lantern_bamboo.glb', '[0.38,1.52,0.38]'::jsonb, FALSE, FALSE,
 '取东阳竹编细篾传统，以当代落地灯方式呈现篾纹与短夜暖色。',
 '去青薄篾经分丝后交织成罩，留空散热、散光；内侧加扩散层，减弱裸光点与格影反差。',
 '我是落在书房一角的竹编灯。白天每一根篾都清楚，入夜只有一圈柔光，慢慢爬上纸页。',
 '[]'::jsonb, '["东阳竹编","落地宫灯","夜读"]'::jsonb),
('lamp_palace_hex', '明清朱穗六角流苏羊角高架宫灯', 'DECOR', '明清', '京作', '/models/lamp_palace_hex.glb', '[0.46,1.76,0.46]'::jsonb, FALSE, FALSE,
 '循明清宫灯多棱灯架与垂穗装饰，取六面分光、角端外挑的高架形态。',
 '六方框分扇接合灯骨，挑角分挂流苏。模型以六面透光片匀光，灯架把灯罩荷载导至落地底座。',
 '我是六角高灯。朱穗轻轻垂着，晚风来时，我身边六面光跟着摆动。',
 '[]'::jsonb, '["六角宫灯","朱穗","夜灯"]'::jsonb),
('lamp_suzhou_silk', '苏绣团扇竹影护眼案头台灯', 'DECOR', '当代', '苏作', '/models/lamp_suzhou_silk.glb', '[0.3,0.46,0.18]'::jsonb, FALSE, FALSE,
 '借苏绣团扇的圆幅与竹影，把原可手持的小景移到近案灯罩。',
 '绷绢入扇框，分丝错针表现深浅。柔光层将点光铺到扇面，背侧遮光控制案头眩光。',
 '我是绣着几竿竹的团扇灯。夜读人把我转向纸页，绢上细针也跟着亮起来。',
 '[]'::jsonb, '["苏绣","团扇","案头灯"]'::jsonb),
('taihu_bonsai', '太湖瘦石文人迎客松盆景', 'DECOR', '明清', '苏作', '/models/taihu_bonsai.glb', '[0.52,0.62,0.38]'::jsonb, FALSE, FALSE,
 '依《长物志》赏石、盆玩取意，取太湖石瘦漏之态与蟠松组成几案远山。',
 '拳石置于盆重心附近，松干向外斜出，虬枝和石洞在轮廓间交替。有足浅盆给根盘与山石稳定底面。',
 '我是案上一盆松石。小小石洞能盛半片天，斜枝探过去，替屋里留一点山风。',
 '[]'::jsonb, '["太湖石","松盆景","清供"]'::jsonb),
('plant_orchid_rock', '宜兴紫砂盆幽兰拳石案头清供', 'DECOR', '明清', '苏作', '/models/plant_orchid_rock.glb', '[0.36,0.44,0.28]'::jsonb, FALSE, FALSE,
 '幽兰、拳石和宜兴紫砂借明清文房花木清供之趣，取质朴泥色衬叶间清气。',
 '紫砂盆低壁收边，盆底以稳定面积承石。拳石偏置，兰叶从另一侧舒出，成疏密相对。',
 '我是紫砂盆里的幽兰。石头替我压住一角，我把最长的一片叶伸向你正在读的书。',
 '[]'::jsonb, '["宜兴紫砂","兰石","清供"]'::jsonb),
('plant_bamboo_trough', '室内青石水钵菖蒲与潇湘竹景槽', 'DECOR', '当代', '苏作', '/models/plant_bamboo_trough.glb', '[1.15,1.85,0.36]'::jsonb, FALSE, FALSE,
 '取江南庭院水石与菖蒲、修竹对景，收为当代室内一条青石槽。',
 '槽底表现蓄水区与植根区，较重的石槽在下稳定细高竹枝，长向靠墙布置可让出通道。',
 '我是墙根一条青石槽。菖蒲沿水边坐，竹子在它背后立着，窗来的光便有了前后。',
 '[]'::jsonb, '["竹石","菖蒲","对景"]'::jsonb),
('wall_landscape_scroll', '北宋《千里江山图》青绿横披画卷', 'DECOR', '两宋', '北宋院体', '/models/wall_landscape_scroll.glb', '[1.56,0.68,0.05]'::jsonb, TRUE, FALSE,
 '故宫藏王希孟《千里江山图》为绢本长卷，模型以局部横披为室内壁挂。',
 '青绿山体传达石青、石绿设色层次。横披装裱托住画心，悬挂时以卷轴轮廓呈现跨室山势。',
 '我是从长卷中借来的一段江山。人未过门，先沿画里的水去到隔岸，再回头看自家一桌清茶。',
 '[]'::jsonb, '["王希孟","青绿山水","手卷"]'::jsonb),
('wall_calligraphy_plaque', '明代文徵明“室雅何须大”漆金匾联', 'DECOR', '明清', '苏作', '/models/wall_calligraphy_plaque.glb', '[1.42,1.28,0.06]'::jsonb, TRUE, FALSE,
 '取文徵明行书的清润气息与厅堂匾联形式，重组“室雅何须大”题旨；当前题字为展陈设计。',
 '木胎髹漆后于刻字处填金，横匾与竖联留足墙面空白。挂件以几何中心定位，正面见光才现漆金层次。',
 '我是漆金匾联。屋宽几尺，我只问窗边能否摆一枝花、案前能否好好坐一位客。',
 '[]'::jsonb, '["行书","匾联","漆金"]'::jsonb),
-- 图谱 2.7
('modern_lounge', '当代极简亚麻休闲单椅', 'FURNITURE', '当代', '广作', '/models/modern_lounge.glb', '[0.72,0.72,0.7]'::jsonb, FALSE, FALSE,
 '素色亚麻包面的阅读单椅，低而稳的坐姿适合与细木古器相邻。',
 '倾靠由座框和靠背骨架承托，短足压低重心。亚麻织面保留纤维结粒和细密阴影。',
 '我是亚麻单椅。深坐时肩背便有依靠，手里那本书也可以迟些合上。',
 '[]'::jsonb, '["亚麻","休闲椅","古今混搭"]'::jsonb),
('modern_cloud_sofa', '当代“云岫”燕麦棉麻三人主沙发', 'FURNITURE', '当代', '新中式', '/models/modern_cloud_sofa.glb', '[2.16,0.76,0.92]'::jsonb, FALSE, FALSE,
 '取云横山岫的宽缓轮廓，燕麦色棉麻坐面将客厅压低到茶桌旁的日常尺度。',
 '三位坐垫分段承压，底框和短足分散重力，前缘圆缓，适于与独立茶桌留出取物及通行间隙。',
 '我是燕麦色云岫沙发。三个人一同坐下，安静时像三座山，笑起来又像云散了一回。',
 '[]'::jsonb, '["棉麻","三人沙发","当代客厅"]'::jsonb),
('modern_tea_island', '当代青石岩板配黑胡桃整木功夫茶桌', 'FURNITURE', '当代', '新中式', '/models/modern_tea_island.glb', '[1.82,0.75,0.78]'::jsonb, FALSE, FALSE,
 '以青石色岩板配黑胡桃木架，取当代功夫茶的小席秩序。',
 '石质台面经托框传重至落地脚，实木底架留出板材变形余量。湿器与木质处各有分区。',
 '我是功夫茶桌。岩面收一滴水，木脚托一片暖意，客人伸手取盏，刚好隔我一席之宽。',
 '[]'::jsonb, '["岩板","黑胡桃","功夫茶"]'::jsonb),
('modern_floor_rug_ink', '水墨远山渐变羊毛编织大圆毯', 'DECOR', '当代', '新中式', '/models/modern_floor_rug_ink.glb', '[2.2,0.02,2.2]'::jsonb, FALSE, FALSE,
 '以水墨远山渲染为圆毯图式，低明度远峰把坐席围成一段软边景。',
 '羊毛纱用邻近灰阶交织，色级随织密缓变。薄型毯面可铺于成组家具脚下，地面边缘近于平接。',
 '我是铺在茶桌下的一卷远山。杯盏响过一阵，脚步落到我身上，房里就静了几分。',
 '[]'::jsonb, '["圆毯","水墨","羊毛"]'::jsonb),
('ai_dunhuang_lamp', 'AI文创·敦煌藻井流光落地灯', 'AI_CRAFT', '当代', '京作', '/models/ai_dunhuang_lamp.glb', '[0.42,1.5,0.42]'::jsonb, FALSE, FALSE,
 '从莫高窟藻井的层叠方框、莲瓣和三兔题材取纹，转成当代落地灯罩。',
 '罩框逐层转叠固定，通过镂空与扩散片分配光束。灯柱与下盘支承整体，顶面可映出层叠花影。',
 '我是藻井落地灯。抬头看我投在墙顶的几重花纹，像石窟深处有一朵莲刚刚开。',
 '[]'::jsonb, '["敦煌藻井","三兔共耳","文创灯"]'::jsonb),
('ai_bronze_table', 'AI文创·青铜云雷纹胡桃木边几', 'AI_CRAFT', '当代', '晋作', '/models/ai_bronze_table.glb', '[0.52,0.54,0.52]'::jsonb, FALSE, FALSE,
 '以商周青铜器地纹中常见的云雷回旋为译形，配黑胡桃桌面做低边几。',
 '纹样转为几面外侧的黄铜细带，木面仍以腿足和框底结构支撑。低窄台面适合榻旁近手取杯。',
 '我是沙发边的小几。铜带转了一个又一个弯，杯底在我身上放平，恰听见一声轻响。',
 '[]'::jsonb, '["青铜云雷纹","边几","胡桃木"]'::jsonb),
('ai_sanxingdui_lamp', 'AI文创·三星堆青铜神树分形氛围灯', 'AI_CRAFT', '当代', '川作', '/models/ai_sanxingdui_lamp.glb', '[0.48,1.38,0.48]'::jsonb, FALSE, FALSE,
 '以广汉三星堆一号青铜神树枝干、立鸟的造型为参，演为现代氛围灯。',
 '主干承担分叉灯臂自重，支臂长短控制弯矩；灯点收于枝梢，扩散罩令青铜色表面分层受光。',
 '我是青铜神树的一束新光。小鸟歇在末梢，夜深时，最先亮的也总是那几根细枝。',
 '[]'::jsonb, '["三星堆","青铜神树","氛围灯"]'::jsonb),
('ai_bluewhite_speaker', 'AI文创·元青花缠枝莲陶瓷声学音箱', 'AI_CRAFT', '当代', '景德镇', '/models/ai_bluewhite_speaker.glb', '[0.32,0.42,0.32]'::jsonb, FALSE, FALSE,
 '取元青花瓷缠枝莲的环行纹带，在现代陶瓷音箱上重组留白与钴蓝。',
 '青花纹置于釉下视觉层，器壁为壳体，声学单元经安装环与壳接合；开孔、内衬和脚垫处理振动。',
 '我是缠枝莲音箱。一圈青花绕着瓷腹，曲子从留白处响起，沿客厅慢慢走远。',
 '[]'::jsonb, '["元青花","缠枝莲","音箱"]'::jsonb),
('ai_mortise_cat_tree', 'AI文创·鲁班斗拱榫卯原木猫爬架', 'AI_CRAFT', '当代', '新中式', '/models/ai_mortise_cat_tree.glb', '[0.78,1.56,0.68]'::jsonb, FALSE, FALSE,
 '取鲁班锁交叠与斗拱层层外挑的构想，制成供宠物攀跳的原木阶架。',
 '台板由短出挑与立柱连接，榫肩承压，底盘以大支承面抵抗侧翻；受力节点应留可检修的锁止件。',
 '我是猫的斗拱。它从最低的一跳上来，尾尖划过第二层，最后占住高处那一块日光。',
 '[]'::jsonb, '["猫爬架","斗拱","榫卯"]'::jsonb)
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
    tags = EXCLUDED.tags;

-- 朝代样板同时提供现行墙体/开口契约以及旧版 pos 高度。
INSERT INTO era_chronicle (
    era_code, era_name, period_span, sort_order, arch_summary, interior_summary,
    posture_mode, signature_features, preset_scene_json
)
SELECT e.era_code, e.era_name, e.period_span, e.sort_order, e.arch_summary,
       e.interior_summary, e.posture_mode, e.signature_features, seed.scene
FROM (VALUES
  ('qinhan', jsonb_build_object(
    'walls', '[[-2.8,-2.4],[-2.8,2.4],[2.8,2.4],[2.8,-2.4]]'::jsonb,
    'palette', 'songyan',
    'solarTerm', '秋分',
    'solarHour', 15.4,
    'windowType', 'win_tang_pozi',
    'eraStage', 'qinhan',
    'wallHex', '#4A5862',
    'secondaryHex', '#E5DEC9',
    'historicalNote', '唐式破子直棂用作席居样板的跨时代展陈框景。',
    'openings', '[
      {"wallIndex":0,"offset":0.48,"width":1.92,"type":"win_tang_pozi"},
      {"wallIndex":3,"offset":0.68,"width":0.95,"type":"door_open"}
    ]'::jsonb,
    'items', '[
      {"uid":"qinhan_01","code":"era_han_low_mat","x":-0.85,"z":-0.45,"rotY":0,"pos":[-0.85,0,-0.45]},
      {"uid":"qinhan_02","code":"han_pingji_armrest","x":-0.85,"z":-1.38,"rotY":0,"pos":[-0.85,0,-1.38]},
      {"uid":"qinhan_03","code":"han_boshan_censer","x":-0.48,"z":-0.5,"rotY":0,"pos":[-0.48,0.44,-0.5]},
      {"uid":"qinhan_04","code":"han_lianhe_drum","x":1.55,"z":-1.62,"rotY":-16,"pos":[1.55,0,-1.62]},
      {"uid":"qinhan_05","code":"han_eating_an","x":0.95,"z":0.65,"rotY":-12,"pos":[0.95,0,0.65]}
    ]'::jsonb
  )),
  ('tang', jsonb_build_object(
    'walls', '[[-2.8,-2.4],[-2.8,2.4],[2.8,2.4],[2.8,-2.4]]'::jsonb,
    'palette', 'mushan',
    'solarTerm', '谷雨',
    'solarHour', 14.8,
    'windowType', 'win_tang_pozi',
    'eraStage', 'tang',
    'wallHex', '#8D8799',
    'secondaryHex', '#ECE5DA',
    'openings', '[
      {"wallIndex":0,"offset":0.6,"width":1.92,"type":"win_tang_pozi"},
      {"wallIndex":2,"offset":0.2,"width":1.0,"type":"door_open"}
    ]'::jsonb,
    'items', '[
      {"uid":"tang_01","code":"tang_box_bed","x":-0.85,"z":-1.1,"rotY":0,"pos":[-0.85,0,-1.1]},
      {"uid":"tang_02","code":"tang_crescent_stool","x":0.75,"z":-0.35,"rotY":-14,"pos":[0.75,0,-0.35]},
      {"uid":"tang_03","code":"tang_sancai_camel","x":-1.4,"z":-1.2,"rotY":8,"pos":[-1.4,0.52,-1.2]},
      {"uid":"tang_04","code":"tang_pipa_stand","x":1.98,"z":-1.46,"rotY":-20,"pos":[1.98,0,-1.46]},
      {"uid":"tang_05","code":"tang_bronze_mirror","x":-0.34,"z":-1.2,"rotY":-10,"pos":[-0.34,0.52,-1.2]},
      {"uid":"tang_06","code":"tang_crescent_stool","x":-1.68,"z":0.83,"rotY":165,"pos":[-1.68,0,0.83]}
    ]'::jsonb
  )),
  ('song', jsonb_build_object(
    'walls', '[[-3.0,-2.5],[-3.0,2.5],[3.0,2.5],[3.0,-2.5]]'::jsonb,
    'palette', 'tianqing',
    'solarTerm', '春分',
    'solarHour', 14.2,
    'windowType', 'win_song_lattice',
    'eraStage', 'song',
    'wallHex', '#8FAEA8',
    'secondaryHex', '#EAE5DB',
    'openings', '[
      {"wallIndex":0,"offset":0.42,"width":1.92,"type":"win_song_lattice"},
      {"wallIndex":2,"offset":0.23,"width":0.95,"type":"door_open"}
    ]'::jsonb,
    'items', '[
      {"uid":"song_01","code":"song_pingtouan","x":-1.25,"z":0.48,"rotY":0,"pos":[-1.25,0,0.48]},
      {"uid":"song_02","code":"song_guqin_table","x":0.88,"z":-1.36,"rotY":0,"pos":[0.88,0,-1.36]},
      {"uid":"song_03","code":"song_tea_whisk_set","x":-1.0,"z":0.44,"rotY":0,"pos":[-1.0,0.8,0.44]},
      {"uid":"song_04","code":"song_rose_chair","x":-1.27,"z":-0.36,"rotY":0,"pos":[-1.27,0,-0.36]},
      {"uid":"song_05","code":"song_incense_stand","x":2.25,"z":-1.68,"rotY":0,"pos":[2.25,0,-1.68]},
      {"uid":"song_06","code":"celadon_vase","x":-1.88,"z":0.45,"rotY":9,"pos":[-1.88,0.8,0.45]},
      {"uid":"song_07","code":"wall_landscape_scroll","x":0.88,"z":-2.42,"rotY":0,"pos":[0.88,1.63,-2.42]},
      {"uid":"song_08","code":"song_scroll_rack","x":-2.34,"z":-1.74,"rotY":0,"pos":[-2.34,0,-1.74]},
      {"uid":"song_09","code":"song_ding_lotus","x":-1.49,"z":0.48,"rotY":0,"pos":[-1.49,0.8,0.48]}
    ]'::jsonb
  )),
  ('mingqing', jsonb_build_object(
    'walls', '[[-3.3,-2.7],[-3.3,2.7],[3.3,2.7],[3.3,-2.7]]'::jsonb,
    'palette', 'qiuxiang',
    'solarTerm', '白露',
    'solarHour', 16.4,
    'windowType', 'win_icecrack',
    'eraStage', 'mingqing',
    'wallHex', '#9BA376',
    'secondaryHex', '#EFECE1',
    'openings', '[
      {"wallIndex":0,"offset":0.6,"width":1.92,"type":"win_icecrack"},
      {"wallIndex":2,"offset":0.23,"width":1.0,"type":"door_open"}
    ]'::jsonb,
    'items', '[
      {"uid":"mingqing_01","code":"mortise_babu_bed","x":-1.7,"z":-1.4,"rotY":0,"pos":[-1.7,0,-1.4]},
      {"uid":"mingqing_02","code":"ming_quanyi","x":0.54,"z":0.6,"rotY":-17,"pos":[0.54,0,0.6]},
      {"uid":"mingqing_03","code":"ming_official_hat_chair","x":2.11,"z":0.55,"rotY":20,"pos":[2.11,0,0.55]},
      {"uid":"mingqing_04","code":"ming_painting_cabinet","x":2.46,"z":-1.86,"rotY":-8,"pos":[2.46,0,-1.86]},
      {"uid":"mingqing_05","code":"qing_zitan_throne_screen","x":0.83,"z":-2.24,"rotY":0,"pos":[0.83,0,-2.24]},
      {"uid":"mingqing_06","code":"duobaoge_shelf","x":-2.37,"z":1.43,"rotY":90,"pos":[-2.37,0,1.43]},
      {"uid":"mingqing_07","code":"wall_calligraphy_plaque","x":1.96,"z":-2.62,"rotY":0,"pos":[1.96,1.72,-2.62]},
      {"uid":"mingqing_08","code":"ming_drum_stool","x":-0.58,"z":1.63,"rotY":0,"pos":[-0.58,0,1.63]},
      {"uid":"mingqing_09","code":"qiaotou_table","x":1.4,"z":-0.48,"rotY":0,"pos":[1.4,0,-0.48]}
    ]'::jsonb
  )),
  ('modern', jsonb_build_object(
    'walls', '[[-3.0,-2.5],[-3.0,2.5],[3.0,2.5],[3.0,-2.5]]'::jsonb,
    'palette', 'tianqing',
    'solarTerm', '冬至',
    'solarHour', 19.1,
    'windowType', 'win_moon_round',
    'eraStage', 'modern',
    'wallHex', '#8FAEA8',
    'secondaryHex', '#EAE5DB',
    'openings', '[
      {"wallIndex":0,"offset":0.54,"width":1.92,"type":"win_moon_round"},
      {"wallIndex":1,"offset":0.61,"width":1.92,"type":"win_icecrack"},
      {"wallIndex":2,"offset":0.25,"width":0.95,"type":"door_open"}
    ]'::jsonb,
    'items', '[
      {"uid":"modern_01","code":"modern_cloud_sofa","x":-0.87,"z":-1.57,"rotY":0,"pos":[-0.87,0,-1.57]},
      {"uid":"modern_02","code":"modern_tea_island","x":-0.8,"z":0.06,"rotY":0,"pos":[-0.8,0,0.06]},
      {"uid":"modern_03","code":"ai_mortise_cat_tree","x":-2.35,"z":0.89,"rotY":13,"pos":[-2.35,0,0.89]},
      {"uid":"modern_04","code":"ai_sanxingdui_lamp","x":0.65,"z":-1.77,"rotY":0,"pos":[0.65,0,-1.77]},
      {"uid":"modern_05","code":"ai_bluewhite_speaker","x":1.39,"z":-1.49,"rotY":8,"pos":[1.39,0.54,-1.49]},
      {"uid":"modern_06","code":"modern_floor_rug_ink","x":-0.68,"z":0.29,"rotY":0,"pos":[-0.68,0,0.29]},
      {"uid":"modern_07","code":"ai_bronze_table","x":1.36,"z":-1.5,"rotY":0,"pos":[1.36,0,-1.5]},
      {"uid":"modern_08","code":"modern_lounge","x":1.27,"z":0.76,"rotY":-55,"pos":[1.27,0,0.76]}
    ]'::jsonb
  ))
) AS seed(era_code, scene)
JOIN era_chronicle AS e USING (era_code)
ON CONFLICT (era_code) DO UPDATE SET preset_scene_json = EXCLUDED.preset_scene_json;

-- 样板占用 5–8，冲突时保留岛屿已有数据与互动计数。02 已将序列推进至 10。
INSERT INTO user_island (
    id, user_id, author_name, title, subtitle, mode, palette_code, solar_term, solar_hour,
    area_sqm, scene_json, story_note, audit_status, like_count, fork_count
) VALUES
(5, 4, '汴京点茶生', '20㎡ 汴京点茶抚琴雅室', '西墙支摘窗滤光，前席点茶，后席抚琴', 'FLOORPLAN_CUSTOM', 'tianqing', '谷雨', 15.1, 20,
  jsonb_build_object(
    'walls', '[[-2.5,-2.0],[-2.5,2.0],[2.5,2.0],[2.5,-2.0]]'::jsonb,
    'palette', 'tianqing',
    'solarTerm', '谷雨',
    'solarHour', 15.1,
    'openings', '[
      {"wallIndex":0,"offset":0.57,"width":1.92,"type":"win_song_lattice"},
      {"wallIndex":2,"offset":0.23,"width":0.92,"type":"door_open"}
    ]'::jsonb,
    'items', '[
      {"uid":"showcase_01","code":"song_pingtouan","x":-1.12,"z":0.35,"rotY":0},
      {"uid":"showcase_02","code":"song_guqin_table","x":0.78,"z":-1.22,"rotY":0},
      {"uid":"showcase_03","code":"song_rose_chair","x":-1.1,"z":-0.52,"rotY":0},
      {"uid":"showcase_04","code":"song_tea_whisk_set","x":-0.78,"z":0.35,"rotY":0},
      {"uid":"showcase_05","code":"celadon_vase","x":-1.68,"z":0.36,"rotY":0},
      {"uid":"showcase_06","code":"song_incense_stand","x":1.96,"z":-1.43,"rotY":0},
      {"uid":"showcase_07","code":"song_scroll_rack","x":-1.97,"z":-1.46,"rotY":0},
      {"uid":"showcase_08","code":"wall_landscape_scroll","x":0.72,"z":-1.93,"rotY":0},
      {"uid":"showcase_09","code":"song_ding_lotus","x":-1.24,"z":0.34,"rotY":0}
    ]'::jsonb
  ),
  '午光从西窗斜入，画案左边安天青瓶，右边留给盏筅。琴卓靠北，画斗与香几各守一端，入户先有一段空地放下行囊。', 'PUBLISHED', 92, 16),
(6, 2, '守灯筑客·Zwww', '26㎡ 徽州四水归堂藏书斋', '北侧展天井剖面，书柜和画案分据东侧', 'FLOORPLAN_CUSTOM', 'songyan', '白露', 17.4, 26,
  jsonb_build_object(
    'walls', '[[-3.25,-2.0],[-3.25,2.0],[3.25,2.0],[3.25,-2.0]]'::jsonb,
    'palette', 'songyan',
    'solarTerm', '白露',
    'solarHour', 17.4,
    'openings', '[
      {"wallIndex":0,"offset":0.7,"width":1.92,"type":"win_turtle_hex"},
      {"wallIndex":1,"offset":0.39,"width":0.98,"type":"door_open"}
    ]'::jsonb,
    'items', '[
      {"uid":"showcase_01","code":"arch_huizhou_skywell","x":-1.67,"z":-0.4,"rotY":0},
      {"uid":"showcase_02","code":"ming_painting_cabinet","x":2.15,"z":-1.6,"rotY":0},
      {"uid":"showcase_03","code":"mortise_guantou_cabinet","x":0.62,"z":-1.58,"rotY":0},
      {"uid":"showcase_04","code":"song_pingtouan","x":1.58,"z":0.36,"rotY":0},
      {"uid":"showcase_05","code":"ming_official_hat_chair","x":1.61,"z":-0.46,"rotY":0},
      {"uid":"showcase_06","code":"lamp_suzhou_silk","x":2.16,"z":0.41,"rotY":0},
      {"uid":"showcase_07","code":"plant_orchid_rock","x":0.99,"z":0.39,"rotY":9},
      {"uid":"showcase_08","code":"wall_calligraphy_plaque","x":1.24,"z":-1.92,"rotY":0},
      {"uid":"showcase_09","code":"lantern_bamboo","x":2.82,"z":1.32,"rotY":0}
    ]'::jsonb
  ),
  '把天井营造标本安在西北展位，斜对龟背窗。归家沿南侧入室，先看一眼聚水的屋面，再到书案近前，灯光沿书脊向上走。', 'PUBLISHED', 86, 13),
(7, 3, '姑苏听雨人', '19㎡ 岭南满洲琉璃花厅', '满洲窗彩光落入砖地，罗汉床与松石清供同席', 'FLOORPLAN_CUSTOM', 'qiuxiang', '秋分', 16.2, 19,
  jsonb_build_object(
    'walls', '[[-2.5,-1.9],[-2.5,1.9],[2.5,1.9],[2.5,-1.9]]'::jsonb,
    'palette', 'qiuxiang',
    'solarTerm', '秋分',
    'solarHour', 16.2,
    'openings', '[
      {"wallIndex":0,"offset":0.52,"width":1.92,"type":"win_guang_manzhou"},
      {"wallIndex":2,"offset":0.26,"width":0.95,"type":"door_open"}
    ]'::jsonb,
    'items', '[
      {"uid":"showcase_01","code":"luohan_bed","x":-0.6,"z":-1.1,"rotY":0},
      {"uid":"showcase_02","code":"ming_quanyi","x":0.6,"z":0.53,"rotY":-38},
      {"uid":"showcase_03","code":"ming_drum_stool","x":-1.25,"z":0.55,"rotY":8},
      {"uid":"showcase_04","code":"ai_bronze_table","x":-0.42,"z":0.04,"rotY":0},
      {"uid":"showcase_05","code":"qiaotou_table","x":2.1,"z":0.09,"rotY":-90},
      {"uid":"showcase_06","code":"taihu_bonsai","x":2.1,"z":0.31,"rotY":-90},
      {"uid":"showcase_07","code":"lamp_palace_hex","x":1.44,"z":-1.28,"rotY":0},
      {"uid":"showcase_08","code":"plant_bamboo_trough","x":-1.4,"z":1.56,"rotY":0}
    ]'::jsonb
  ),
  '让彩窗占西墙，斜光先落地再照进两面对坐。供案靠东，上陈松石；青石植物槽顺南墙伸展，给窗前留出一条观影路。', 'PUBLISHED', 77, 12),
(8, 2, '守灯筑客·Zwww', '24㎡ 养猫青年的鲁班斗拱客厅', '月窗旁留给猫，茶席与棉麻坐区共享一盏神树灯', 'FLOORPLAN_CUSTOM', 'tianqing', '冬至', 19.4, 24,
  jsonb_build_object(
    'walls', '[[-3.0,-2.0],[-3.0,2.0],[3.0,2.0],[3.0,-2.0]]'::jsonb,
    'palette', 'tianqing',
    'solarTerm', '冬至',
    'solarHour', 19.4,
    'openings', '[
      {"wallIndex":0,"offset":0.55,"width":1.92,"type":"win_moon_round"},
      {"wallIndex":2,"offset":0.23,"width":0.95,"type":"door_open"}
    ]'::jsonb,
    'items', '[
      {"uid":"showcase_01","code":"modern_cloud_sofa","x":-0.79,"z":-1.38,"rotY":0},
      {"uid":"showcase_02","code":"modern_tea_island","x":-0.62,"z":0.09,"rotY":0},
      {"uid":"showcase_03","code":"ai_mortise_cat_tree","x":-2.43,"z":0.8,"rotY":10},
      {"uid":"showcase_04","code":"ai_sanxingdui_lamp","x":0.68,"z":-1.54,"rotY":0},
      {"uid":"showcase_05","code":"ai_bronze_table","x":1.43,"z":-1.45,"rotY":0},
      {"uid":"showcase_06","code":"ai_bluewhite_speaker","x":1.45,"z":-1.46,"rotY":0},
      {"uid":"showcase_07","code":"modern_floor_rug_ink","x":-0.59,"z":0.38,"rotY":0},
      {"uid":"showcase_08","code":"modern_lounge","x":1.39,"z":0.64,"rotY":-57},
      {"uid":"showcase_09","code":"song_ding_lotus","x":-1.15,"z":0.1,"rotY":0}
    ]'::jsonb
  ),
  '把窗边高处留给猫，爬架不横过进门的走道。人坐在棉麻沙发上，青花音箱从边几送来曲声，茶桌与圆毯合围成一片低缓的远山。', 'PUBLISHED', 98, 20)
ON CONFLICT (id) DO NOTHING;
-- 历史原型、构造和陈设法分设节点，用以连接展品与古籍检索。
INSERT INTO kg_entity (entity_key, name, entity_type, era, description) VALUES
('mortise_babu_bed', '千工拔步床', 'ARTIFACT', '明清', '江南围合式床榻，地平台包含踏步和前廊，床身、围屏与帐顶形同室内小屋。'),
('arch_tang_dougong', '佛光寺东大殿七铺作斗拱', 'ARTIFACT', '晚唐', '857 年重建的佛光寺东大殿檐柱柱头铺作，外出双杪双下昂。'),
('arch_huizhou_skywell', '徽派四水归堂天井', 'ARTIFACT', '明清', '围绕内庭的四面檐水归入石槽，穿斗堂屋与高出瓦面的马头墙共同塑造院落。'),
('arch_siheyuan_chuihua', '京派四合院垂花门', 'ARTIFACT', '明清', '四合院内外院之间的礼序界面，额枋出挑悬挂垂莲。'),
('arch_moon_gate_wall', '苏式满月洞门', 'ARTIFACT', '明清', '粉墙内砖券圆洞框取竹石，以起伏瓦顶和园路构成前后层次。'),
('win_guang_manzhou', '广作满洲窗', 'ARTIFACT', '明清', '晚清岭南木框彩玻窗，以红蓝琥珀等颜色透光成景。'),
('mortise_fangjiao_stand', '高束腰霸王枨香花几', 'ARTIFACT', '两宋', '以宋式清供为意，取高束腰轮廓、曲形暗撑与托泥支稳。'),
('mortise_guantou_cabinet', '木轴圆角柜', 'ARTIFACT', '明清', '侧脚四柱上收下宽，双扇门梃延伸成上下木轴，随枢点轻转开阖。'),
('mortise_jiaoyi_chair', '折叠圆后背交椅', 'ARTIFACT', '明清', '交叉腿由金属轴钉联动，丝绦软屉随展开受张，荷叶式铜饰保护五接椅圈。'),
('mortise_luban_lock', '六根鲁班锁', 'ARTIFACT', NULL, '双横、双竖与双进深杆件在三轴互夹，无缺口锁心填补最后的退让空间。'),
('song_tea_whisk_set', '兔毫建盏点茶席', 'ARTIFACT', '两宋', '由执壶、兔毫盏与击拂用具构成的点茶场景组合。'),
('song_guqin_table', '仲尼式古琴与琴卓', 'ARTIFACT', '两宋', '以仲尼式琴的收肩束腰轮廓、漆面断纹与独立琴桌表现文房操缦。'),
('wall_landscape_scroll', '千里江山图横披', 'ARTIFACT', '两宋', '取王希孟绢本长卷局部而作的壁挂展陈，青绿重彩描摹山川。'),
('han_boshan_censer', '错金博山炉', 'ARTIFACT', '秦汉', '取满城汉墓错金博山炉的仙山轮廓，孔隙导烟出峰。'),
('ai_sanxingdui_lamp', '三星堆神树文创灯', 'ARTIFACT', '当代', '从广汉三星堆青铜神树的分枝和立鸟取灵感，将枝端转换为光点。'),
('ai_bluewhite_speaker', '元青花纹样文创音箱', 'ARTIFACT', '当代', '将釉下钴蓝缠枝莲引入陶瓷声学外壳的设计。'),
('ai_mortise_cat_tree', '鲁班斗拱猫爬架', 'ARTIFACT', '当代', '斗拱逐层出挑与三向互锁启发原木攀架台板。'),
('join_double_ang', '双杪双下昂', 'JOINERY', '唐', '两跳华拱和两重斜昂把承檐点推出柱网，昂尾与内架形成平衡支承。'),
('join_bawang_strut', '霸王枨', 'JOINERY', '明清', '从腿上部内侧向上斜联案底的弯枨，抵抗腿足外张和偏压引起的侧摇。'),
('join_wood_pivot', '上下木门轴', 'JOINERY', '明清', '门边梃端头进入柜帽与下槛的轴窝，形成转动副；轴线微偏可形成回转趋势。'),
('join_luban_key', '无缺口锁心柱', 'JOINERY', NULL, '占用三轴组合最后的退让空间，先抽出它才可松动其他杆件。'),
('prin_skywell_drainage', '四水归堂导排', 'PRINCIPLE', '明清', '屋面向天井内倾，汇水由池槽与暗沟接纳、导出。'),
('prin_song_diancha', '宋代点茶', 'PRINCIPLE', '两宋', '碾末入盏，分次注汤并击拂，茶汤浮出细匀白沫。'),
('book_chalu', '《茶录》', 'BOOK', '两宋', '北宋蔡襄论茶品、茶器及烹试方法，记录建安盏与点茶。'),
('book_daguan_tea', '《大观茶论》', 'BOOK', '两宋', '宋徽宗记茶的采制、汤候、盏筅及注汤击拂。')
ON CONFLICT (entity_key) DO UPDATE SET
    name = EXCLUDED.name,
    entity_type = EXCLUDED.entity_type,
    era = EXCLUDED.era,
    description = EXCLUDED.description;

-- 01 中 kg_relation 只有主键唯一性。串行化检查与写入，兼容 02/03 和现有边。
LOCK TABLE kg_relation IN SHARE ROW EXCLUSIVE MODE;
INSERT INTO kg_relation (source_key, target_key, relation_type, weight)
SELECT edge.source_key, edge.target_key, edge.relation_type, edge.weight
FROM (VALUES
    ('mortise_babu_bed', 'book_zhangwuzhi', '参照几榻陈设', 0.84),
    ('mortise_babu_bed', 'prin_zhangjing', '围合藏景', 0.86),
    ('arch_tang_dougong', 'join_double_ang', '外檐柱头铺作', 0.99),
    ('join_double_ang', 'book_yingzaofashi', '宋代制度可供比读', 0.89),
    ('arch_huizhou_skywell', 'prin_skywell_drainage', '营造排水', 0.99),
    ('arch_huizhou_skywell', 'arch_siheyuan_chuihua', '院落地域对读', 0.80),
    ('arch_siheyuan_chuihua', 'prin_zhangjing', '院落内外分隔', 0.93),
    ('arch_moon_gate_wall', 'prin_jiejing', '圆门框景', 0.97),
    ('arch_moon_gate_wall', 'win_guang_manzhou', '对读光影框景', 0.80),
    ('win_guang_manzhou', 'prin_jiejing', '彩玻纳光取景', 0.91),
    ('win_guang_manzhou', 'art_icecrack_win', '南北格心对读', 0.81),
    ('mortise_fangjiao_stand', 'join_bawang_strut', '核心撑枨', 0.99),
    ('mortise_fangjiao_stand', 'prin_shulang', '案头清供取疏', 0.85),
    ('mortise_fangjiao_stand', 'han_boshan_censer', '高低焚香陈设对读', 0.80),
    ('mortise_guantou_cabinet', 'join_wood_pivot', '柜门转轴', 0.99),
    ('mortise_guantou_cabinet', 'book_zhangwuzhi', '参照室内贮藏陈设', 0.84),
    ('mortise_jiaoyi_chair', 'art_ming_chair', '圆后背坐具对读', 0.91),
    ('mortise_jiaoyi_chair', 'join_xiedingsun', '分段椅圈接合', 0.91),
    ('mortise_luban_lock', 'join_luban_key', '收尾锁合', 0.99),
    ('song_tea_whisk_set', 'prin_song_diancha', '复现茶事用器', 0.99),
    ('prin_song_diancha', 'book_chalu', '古籍著录', 0.99),
    ('prin_song_diancha', 'book_daguan_tea', '古籍著录', 0.99),
    ('song_tea_whisk_set', 'art_song_table', '配合点茶案面', 0.88),
    ('song_guqin_table', 'art_song_table', '文房几案对读', 0.86),
    ('song_guqin_table', 'wall_landscape_scroll', '宋人居室雅事', 0.86),
    ('wall_landscape_scroll', 'prin_jiejing', '室内引入山水', 0.87),
    ('ai_mortise_cat_tree', 'mortise_luban_lock', '借鉴三轴互锁', 0.94),
    ('ai_mortise_cat_tree', 'arch_tang_dougong', '借鉴逐跳出挑', 0.94),
    ('ai_sanxingdui_lamp', 'han_boshan_censer', '神山神树题材对读', 0.78),
    ('ai_bluewhite_speaker', 'prin_shulang', '器表留白', 0.81)
) AS edge(source_key, target_key, relation_type, weight)
WHERE NOT EXISTS (
    SELECT 1
    FROM kg_relation AS existing
    WHERE existing.source_key = edge.source_key
      AND existing.target_key = edge.target_key
      AND existing.relation_type = edge.relation_type
)
ON CONFLICT DO NOTHING;

COMMIT;

