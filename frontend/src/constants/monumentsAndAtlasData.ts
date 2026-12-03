import type { AtlasLandmarkDto, EraMonumentDto } from '@/types/api'

export const ERA_MONUMENTS_FALLBACK: EraMonumentDto[] = [
  {
    "monumentCode": "han_weiyang",
    "eraCode": "qinhan",
    "eraName": "先秦两汉 · 高台崇阙",
    "periodSpan": "前 221 — 公元 220",
    "sortOrder": 1,
    "subOrder": 1,
    "buildingType": "皇家宫阙",
    "monumentName": "汉长安未央宫前殿复原群（高台双阙四阿大殿）",
    "locationLabel": "陕西西安 · 汉长安城龙首原遗址复原",
    "scaleSpec": "三级版筑夯土崇台 · 前列子母双阙 · 五间四阿顶正殿",
    "glbUrl": "/models/monument_han_weiyang.glb",
    "bbox": [
      5.6,
      2.77,
      5.2
    ],
    "tagline": "以山岳般的版筑夯土高台托起四阿深檐，前列子母双阙明礼定制，尽显大汉雄浑古拙之气。",
    "archEssence": "两汉大型宫室尚处于“土木并重”的高台建筑时代：匠人循《周礼·考工记》“堂崇九尺”之制，就龙首原高地层层版筑夯土崇台，以防潮御敌、俯瞰九州；台顶木构施直坡四阿瓦顶、正脊两端饰鸱尾雏形，柱头初现“一斗三升”托挑深远屋檐以遮护下部夯土台壁；宫前左右分立子母双阙，构成“阙门—御陛—崇台—正殿”的恢弘礼制序列。",
    "materialsStruct": "版筑黄土崇台 · 朱红圆木梭柱 · 一斗三升铺作 · 青灰筒板瓦直坡四阿顶",
    "roofBadge": "直坡四阿顶（约 19.5% 缓坡）",
    "dougongBadge": "一斗二升 / 一斗三升雏形",
    "courtyardBadge": "三级夯土高台 + 宫前子母双阙",
    "deconstructCode": "arch_tang_dougong",
    "hotspots": [
      {
        "x": 0.0,
        "y": 2.55,
        "z": 0.0,
        "id": "han_roof",
        "badge": "屋顶形制",
        "title": "直坡四阿顶与正脊鸱尾",
        "detail": "汉代尚未形成成熟反宇曲线，屋面呈刚劲直折四坡（四阿顶），深远出檐专为保护下部夯土台基免受雨水冲刷。"
      },
      {
        "x": 1.25,
        "y": 1.82,
        "z": 0.95,
        "id": "han_dougong",
        "badge": "斗拱起源",
        "title": "柱头一斗三升铺作",
        "detail": "在檐柱顶端安大栌斗，横施一拱承三升托起挑檐檩，标志中国木构由纯柱梁迈向斗拱悬挑的关键跃迁。"
      },
      {
        "x": 0.0,
        "y": 0.92,
        "z": 1.35,
        "id": "han_terrace",
        "badge": "台基核心",
        "title": "三级版筑夯土崇台",
        "detail": "汉人尚高台，《史记》载未央前殿“北阙高数十丈”，以层层收分的夯土巨台塑造山岳般崇高礼制气场。"
      },
      {
        "x": -2.05,
        "y": 1.35,
        "z": 1.85,
        "id": "han_que",
        "badge": "礼制门阙",
        "title": "子母双阙礼仪导引",
        "detail": "“阙，缺也”，双阙夹道而立、中留御道缺口，既作登高望远之楼，更是天子与诸侯等级森严的礼制标尺。"
      }
    ]
  },
  {
    "monumentCode": "han_watchtower_manor",
    "eraCode": "qinhan",
    "eraName": "先秦两汉 · 高台崇阙",
    "periodSpan": "前 221 — 公元 220",
    "sortOrder": 1,
    "subOrder": 2,
    "buildingType": "坞堡望楼",
    "monumentName": "东汉绿釉陶楼复原四合坞堡庄园（三重檐水榭望楼）",
    "locationLabel": "河南淮阳 / 河北望都东汉建筑明器考证复原",
    "scaleSpec": "外筑夯土坞壁 · 前开阙门陂池 · 三层重檐绿釉望楼",
    "glbUrl": "/models/monument_han_watchtower_manor.glb",
    "bbox": [
      5.2,
      3.65,
      5.0
    ],
    "tagline": "据东汉随葬绿釉水榭陶楼一比一立体复原，呈现汉代豪强“前池后楼、凭栏射雁”的庄园气象。",
    "archEssence": "汉代木构虽已无地面遗存，但大量出土的东汉绿釉建筑明器为我们封存了两千年前的真实营造细节：外以夯土高垣围成防御“坞堡”，院内引活水成陂塘；主楼高达三至四层，层层施平坐腰檐与一斗二升/三升挑拱，栏角悬挑承露盘与弧形勾栏，印证了汉代多层木构楼阁与低温铅绿釉陶瓦工艺的早熟。",
    "materialsStruct": "夯土坞堡围垣 · 穿插木构平坐楼阁 · 低温翡翠绿釉筒瓦四阿顶",
    "roofBadge": "三重檐四阿绿釉瓦顶",
    "dougongBadge": "层叠平坐一斗三升挑拱",
    "courtyardBadge": "防御坞垣 + 庄园水榭陂塘",
    "deconstructCode": "arch_tang_dougong",
    "hotspots": [
      {
        "x": 0.75,
        "y": 3.35,
        "z": -0.45,
        "id": "hw_roof",
        "badge": "① 绿釉陶瓦",
        "title": "东汉翡翠绿釉四阿顶",
        "detail": "两汉已掌握低温铅绿釉琉璃烧造技艺，层叠四阿重檐既显庄园威仪，亦防水护木。"
      },
      {
        "x": 0.75,
        "y": 2.18,
        "z": 0.35,
        "id": "hw_balcony",
        "badge": "② 平坐腰檐",
        "title": "三层平坐斗拱回廊",
        "detail": "每层皆以一斗三升托出宽阔平坐回廊与卧棂栏杆，兼具登高警戒、藏书与宴饮观荷之用。"
      },
      {
        "x": -0.85,
        "y": 0.32,
        "z": 0.55,
        "id": "hw_pond",
        "badge": "③ 庄园陂池",
        "title": "坞内蓄水荷塘与理水",
        "detail": "汉代庄园自给自足，院内必辟陂池养鱼植莲，既调节庭院温湿度，亦备战时汲水防火。"
      },
      {
        "x": 0.0,
        "y": 1.15,
        "z": 1.95,
        "id": "hw_gate",
        "badge": "④ 坞壁门楼",
        "title": "高垣坞堡重檐门阙",
        "detail": "两汉之际战乱频仍，世族聚族筑堡自卫，高耸夯土垣墙与门楼构成早期防御合院典范。"
      }
    ]
  },
  {
    "monumentCode": "han_gaoyi_que",
    "eraCode": "qinhan",
    "eraName": "先秦两汉 · 高台崇阙",
    "periodSpan": "前 221 — 公元 220",
    "sortOrder": 1,
    "subOrder": 3,
    "buildingType": "石阙祠堂",
    "monumentName": "东汉四川雅安高颐双石阙与神道享堂（建安十四年遗珍）",
    "locationLabel": "四川雅安雨城区 · 公元 209 年汉代仿木石构真迹",
    "scaleSpec": "神道辟邪石兽 · 重檐子母双石阙 · 五间汉代石祠享堂",
    "glbUrl": "/models/monument_han_gaoyi_que.glb",
    "bbox": [
      5.4,
      2.35,
      5.0
    ],
    "tagline": "中国现存最精美完整的汉代地面建筑实物，以坚硬红砂石毫厘毕现地摹刻出汉代木构斗拱与飞檐。",
    "archEssence": "东汉建安十四年（209）益州太守高颐墓前双阙，是研究秦汉木构的无价活化石：工匠以整块丹霞红砂石精雕出栌斗、纵横交互出跳拱、檐椽瓦当乃至车马画像；双阙夹神道而立，前蹲带翼石辟邪，后接汉代五间享堂祠院，将木构易朽之遗憾凝固为永恒石史。",
    "materialsStruct": "整石精雕仿木红砂岩 · 纵横叠涩出跳石斗拱 · 神道有翼辟邪石兽",
    "roofBadge": "石雕仿木介字形四阿顶",
    "dougongBadge": "汉式纵横交互石雕斗拱",
    "courtyardBadge": "神道石兽 + 子母双阙 + 享堂",
    "deconstructCode": "arch_tang_dougong",
    "hotspots": [
      {
        "x": -1.42,
        "y": 1.85,
        "z": 0.95,
        "id": "gq_que",
        "badge": "① 石雕木骨",
        "title": "高颐母子双石阙真迹",
        "detail": "母阙高耸、子阙相依，石壁满镌季札挂剑、高祖斩蛇等汉画像浮雕，是两汉地面建筑第一国宝。"
      },
      {
        "x": 1.42,
        "y": 1.65,
        "z": 0.85,
        "id": "gq_dougong",
        "badge": "② 汉拱化石",
        "title": "石刻纵横叠跳斗拱层",
        "detail": "阙顶之下忠实刻出汉代转角斗拱与阑额普拍枋关系，补齐了《考工记》至唐代木构间的关键缺环。"
      },
      {
        "x": -0.92,
        "y": 0.52,
        "z": 1.82,
        "id": "gq_bixie",
        "badge": "③ 神道辟邪",
        "title": "东汉有翼石辟邪瑞兽",
        "detail": "神道入口左右蹲踞昂首振翼之石辟邪，线条雄浑矫健，开启中国陵庙神道石像生之先河。"
      },
      {
        "x": 0.0,
        "y": 1.35,
        "z": -1.15,
        "id": "gq_shrine",
        "badge": "④ 汉祠享堂",
        "title": "五间汉制祭祀享堂",
        "detail": "阙后中轴升起宽敞享堂，疏朗梭柱配直坡四阿深檐，展现两汉祠庙端庄肃穆的礼祭空间。"
      }
    ]
  },
  {
    "monumentCode": "tang_foguang",
    "eraCode": "tang",
    "eraName": "魏晋隋唐 · 豪劲大木",
    "periodSpan": "220 — 907",
    "sortOrder": 2,
    "subOrder": 1,
    "buildingType": "佛寺大殿",
    "monumentName": "山西五台山佛光寺东大殿（唐大中十一年遗构）",
    "locationLabel": "山西五台县豆村 · 公元 857 年木构真迹",
    "scaleSpec": "面阔七间进深四间 · 金厢斗底槽 · 单檐四阿庑殿顶",
    "glbUrl": "/models/monument_tang_foguang.glb",
    "bbox": [
      5.8,
      2.71,
      4.5
    ],
    "tagline": "柱头斗拱高达柱身一半，四米深檐如大鹏展翅，全殿无一根多余装饰，尽显盛唐力与美的巅峰。",
    "archEssence": "1937 年梁思成、林徽因据殿前唐大中十一年（857）石经幢与梁下题记确认的唐代木构孤例：全殿面阔七间，采用内外两圈柱网的“金厢斗底槽”；柱头施宏伟的七铺作双抄双下昂，铺作高度竟达檐柱之半（50%），以纯粹结构力学悬挑出近四米深檐；外檐柱侧脚内倾千分之十、四角柱生起昂扬，内部平梁之上仅凭一对人字“大叉手”直抵脊槫而绝不用蜀柱，雄健舒展、毫无繁琐矫饰。",
    "materialsStruct": "金厢斗底槽巨木架 · 七铺作双抄双下昂 · 平梁人字大叉手 · 朱漆破子直棂窗",
    "roofBadge": "舒缓四阿庑殿顶（举高约 1/5）",
    "dougongBadge": "七铺作双抄双下昂（占柱高 50%）",
    "courtyardBadge": "低平宽广石台基 + 唐代纪年经幢",
    "deconstructCode": "arch_tang_dougong",
    "hotspots": [
      {
        "x": 0.0,
        "y": 2.55,
        "z": 0.0,
        "id": "tang_roof",
        "badge": "屋顶与叉手",
        "title": "舒缓四阿顶与平梁大叉手",
        "detail": "唐殿举高仅约前后跨度五分之一，轮廓舒展平远；揭开屋顶可见平梁上仅用两根斜撑“大叉手”构成三角桁架承托脊槫，力学纯粹至极。"
      },
      {
        "x": 1.45,
        "y": 1.55,
        "z": 1.25,
        "id": "tang_dougong",
        "badge": "大木灵魂",
        "title": "七铺作双抄双下昂 · 四米深檐",
        "detail": "斗拱绝非装饰，而是真正承重悬挑的巨型木托臂：铺作高约 2.5 米（占柱高一半），将屋檐推出近 4 米，遮风避雨而气吞万里。"
      },
      {
        "x": 0.55,
        "y": 1.05,
        "z": 1.02,
        "id": "tang_column",
        "badge": "抗震智慧",
        "title": "外柱侧脚生起与破子直棂窗",
        "detail": "全部外檐柱向殿心微倾 10‰（侧脚），自中心向四角柱逐间加高（生起），使木构在自重下向心咬合；前檐嵌朱红三棱破子直棂窗。"
      },
      {
        "x": -1.55,
        "y": 0.85,
        "z": 1.72,
        "id": "tang_pillar",
        "badge": "断代铁证",
        "title": "唐大中十一年石经幢",
        "detail": "殿前阶下矗立唐宣宗大中十一年（857）八角石经幢，与殿内梁栿墨书女弟子宁公遇题记互证，打破“中国无唐代木构”之断言。"
      }
    ]
  },
  {
    "monumentCode": "tang_daming_hanyuan",
    "eraCode": "tang",
    "eraName": "魏晋隋唐 · 豪劲大木",
    "periodSpan": "220 — 907",
    "sortOrder": 2,
    "subOrder": 2,
    "buildingType": "帝国朝堂",
    "monumentName": "唐长安大明宫含元殿复原群（三折龙尾道与翔鸾栖凤双阁）",
    "locationLabel": "陕西西安龙首原 · 唐高宗龙朔三年（663）万国朝贺正殿",
    "scaleSpec": "十五米龙首原崇台 · 七十米三折龙尾道 · 飞廊翼护翔鸾栖凤双阁",
    "glbUrl": "/models/monument_tang_daming_hanyuan.glb",
    "bbox": [
      6.2,
      3.1,
      5.4
    ],
    "tagline": "“九天阊阖开宫殿，万国衣冠拜冕旒”——凭龙首原天然高坡筑三折龙尾道与双翼飞阁，铸就盛唐气象之巅。",
    "archEssence": "含元殿为盛唐长安大明宫第一正殿，傅熹年院士据考古遗址主持科学复原：大殿巧借龙首原高地筑起逾十米大台，台前垂落三条长达七十余米的“三折龙尾道”；主殿面阔十一间重檐庑殿，左右以凌空飞廊连接高耸的“翔鸾阁”与“栖凤阁”，呈U形双阙合抱之势，俯瞰万国使节拾级朝拜，恢弘气魄旷古绝今。",
    "materialsStruct": "龙首原包砖巨台 · 十一间重檐四阿大木架 · 凌空飞廊与双翼高阁",
    "roofBadge": "盛唐重檐四阿庑殿顶 + 鎏金鸱尾",
    "dougongBadge": "巨型唐制铺作群与飞廊柱网",
    "courtyardBadge": "三折龙尾道 + 翔鸾栖凤双翼阁",
    "deconstructCode": "arch_tang_dougong",
    "hotspots": [
      {
        "x": 0.0,
        "y": 2.65,
        "z": -0.95,
        "id": "hy_main",
        "badge": "① 万国正殿",
        "title": "十一间重檐庑殿主殿与金鸱尾",
        "detail": "屋面舒展如鹏翼垂天，正脊两端高耸逾三米的鎏金铜质鱼尾形鸱尾，威震四夷。"
      },
      {
        "x": -2.28,
        "y": 2.05,
        "z": 0.85,
        "id": "hy_wings",
        "badge": "② 翔鸾栖凤",
        "title": "双翼高台翔鸾阁与栖凤阁",
        "detail": "主殿东西两侧各出飞廊连接高阁，与主殿共同围合成宏阔朝堂广场，是秦汉双阙向明清午门演变的枢纽。"
      },
      {
        "x": 0.0,
        "y": 0.62,
        "z": 1.15,
        "id": "hy_ramp",
        "badge": "③ 龙尾御道",
        "title": "三折盘升“龙尾道”石陛",
        "detail": "白居易诗云“风飘仙乐处处闻”，百官自丹凤门入，须循三折漫长龙尾石道仰望登朝，仪式张力登峰造极。"
      },
      {
        "x": 2.22,
        "y": 1.48,
        "z": -0.12,
        "id": "hy_corridor",
        "badge": "④ 凌空飞廊",
        "title": "高低错落转折飞廊",
        "detail": "斜向与水平飞廊将十余米高差的主殿崇台与两翼楼阁有机咬合，展现盛唐建筑群卓越的立体组合艺术。"
      }
    ]
  },
  {
    "monumentCode": "tang_dayanta",
    "eraCode": "tang",
    "eraName": "魏晋隋唐 · 豪劲大木",
    "periodSpan": "220 — 907",
    "sortOrder": 2,
    "subOrder": 3,
    "buildingType": "楼阁佛塔",
    "monumentName": "西安大慈恩寺大雁塔（玄奘法师督造七层方形楼阁砖塔）",
    "locationLabel": "陕西西安曲江慈恩寺 · 唐永徽三年（652）至长安年间",
    "scaleSpec": "高敞砖石方台 · 七层逐层收分方形塔身 · 砖雕仿木柱枋叠涩檐",
    "glbUrl": "/models/monument_tang_dayanta.glb",
    "bbox": [
      5.2,
      4.85,
      5.0
    ],
    "tagline": "玄奘西行归国贮藏贝叶梵经之所，以刚健笔直的四方锥体廓线与砖砌仿木柱枋，立起盛唐佛塔的不朽丰碑。",
    "archEssence": "大雁塔初由玄奘法师亲自主持营建以尊藏天竺经像，武则天长安年间改建为七层方形楼阁式砖塔（通高 64.5 米）：塔身立于高逾四米的宽广方台之上，每层以青砖砌出清晰的仿木扁柱（隐出柱）、阑额与斗拱，塔檐采用简练有力的层层叠涩挑砖，四面各辟石门楣券龛（内存褚遂良《大唐三藏圣教序》碑），轮廓刚毅端庄，尽显唐人崇尚阳刚几何之美。",
    "materialsStruct": "青砖磨砖对缝筒体结构 · 砖砌隐出仿木扁柱阑额 · 叠涩挑檐配鎏金宝刹",
    "roofBadge": "四角攒尖顶配鎏金相轮宝刹",
    "dougongBadge": "唐风隐出仿木扁柱与叠涩砖檐",
    "courtyardBadge": "慈恩寺高敞方台 + 圣教序碑龛",
    "deconstructCode": "arch_tang_dougong",
    "hotspots": [
      {
        "x": 0.0,
        "y": 4.45,
        "z": -0.22,
        "id": "dy_spire",
        "badge": "① 塔顶宝刹",
        "title": "四角攒尖顶与鎏金相轮宝珠",
        "detail": "七层逐级呈棱锥线稳健收分，塔顶冠以覆钵、相轮与宝珠刹尖，直指苍穹。"
      },
      {
        "x": 0.85,
        "y": 2.45,
        "z": 0.55,
        "id": "dy_eave",
        "badge": "② 叠涩仿木",
        "title": "青砖隐出扁柱与叠涩挑檐",
        "detail": "不用寸木做外檐，而以青砖逐层向外挑出叠涩檐口、壁面浮雕仿木方形倚柱与阑额，浑朴刚劲。"
      },
      {
        "x": 0.0,
        "y": 1.65,
        "z": 0.78,
        "id": "dy_niche",
        "badge": "③ 四面券龛",
        "title": "线刻佛像门楣与四面明窗",
        "detail": "每层四面正中均辟砖券明窗，底层石门楣线刻盛唐殿堂图样，是考证初盛唐木构比例的一手铁证。"
      },
      {
        "x": 0.0,
        "y": 0.52,
        "z": 1.55,
        "id": "dy_base",
        "badge": "④ 雁塔题名",
        "title": "慈恩高敞方台与进士题名处",
        "detail": "唐代新科进士及第后必聚慈恩寺登塔留名（“雁塔题名”），使佛塔升华为盛唐文脉的精神地标。"
      }
    ]
  },
  {
    "monumentCode": "song_tengwang",
    "eraCode": "song",
    "eraName": "五代两宋 · 法式醇和",
    "periodSpan": "907 — 1279",
    "sortOrder": 3,
    "subOrder": 1,
    "buildingType": "临江名楼",
    "monumentName": "宋画复原南昌滕王阁（十字歇山重檐平坐名楼）",
    "locationLabel": "江西南昌赣江东岸 · 据宋元界画与《营造法式》复原",
    "scaleSpec": "高耸城垣朱砂底座 · 明三暗七平坐勾栏 · 十字歇山抱厦顶",
    "glbUrl": "/models/monument_song_tengwang.glb",
    "bbox": [
      5.5,
      4.18,
      5.5
    ],
    "tagline": "依北宋《营造法式》材分模数与举折之制筑就十字歇山飞阁，于赣水之滨演绎宋式建筑的轻灵隽永。",
    "archEssence": "两宋大木由唐之豪劲转向醇和精巧：崇宁二年（1103）李诫编修《营造法式》，确立“以材为祖”的八等材分模数体系。宋式滕王阁高踞赣江章江门城垣崇台之上，以永定柱与平坐暗层层叠挑出绕楼回廊，主顶采用极尽繁复优雅的“十字歇山顶”配三面抱厦；屋面依“自上而下”举折算法逐缝折屋，形成柔美凹曲的“反宇”翼角，既利江南疾雨飞泻，又将潋滟江光引入重檐画栋之间。",
    "materialsStruct": "八等材分制厅堂木架 · 永定柱平坐暗层 · 十字歇山青绿琉璃剪边灰瓦顶",
    "roofBadge": "宋式举折十字歇山顶（举高约 27.5%）",
    "dougongBadge": "材分制铺作（敛至柱高 33%，每间两朵补间）",
    "courtyardBadge": "临江朱砂城垣崇台 + 赣水踏跺水埠",
    "deconstructCode": "arch_pavilion_section",
    "hotspots": [
      {
        "x": 0.0,
        "y": 3.85,
        "z": 0.35,
        "id": "song_roof",
        "badge": "举折反宇",
        "title": "十字歇山顶与飞鹤翼角",
        "detail": "两座歇山顶十字正交并出抱厦，依《营造法式》1/10、1/20、1/40 自上而下折屋，屋面凹曲优美、四角轻翘如江鸥振翅。"
      },
      {
        "x": 0.0,
        "y": 2.28,
        "z": 1.25,
        "id": "song_balcony",
        "badge": "楼阁构造",
        "title": "平坐暗层与寻杖勾栏",
        "detail": "宋代大型楼阁善设“暗层”，于暗层内布置斜撑结构加固抗风，外挑华美平坐回廊与鹅颈靠背勾栏，登临可揽千里赣江烟波。"
      },
      {
        "x": 0.95,
        "y": 1.65,
        "z": 0.95,
        "id": "song_frame",
        "badge": "模数工业化",
        "title": "八等材分制与厅堂减柱造",
        "detail": "全楼构件断面严守“材十份、栔六份”标准模数，铺作缩至柱高三分之一并增设补间铺作，殿内大胆减柱以容雅集宴饮。"
      },
      {
        "x": 0.0,
        "y": 0.68,
        "z": 1.55,
        "id": "song_platform",
        "badge": "江右地标",
        "title": "章江门城垣高台与临江水埠",
        "detail": "“襟三江而带五湖”，以厚重城垣高台抵御赣江汛期洪峰，台城与轻盈木楼刚柔相济，铸就江南三大名楼之首。"
      }
    ]
  },
  {
    "monumentCode": "song_yingxian_pagoda",
    "eraCode": "song",
    "eraName": "五代两宋 · 法式醇和",
    "periodSpan": "907 — 1279",
    "sortOrder": 3,
    "subOrder": 2,
    "buildingType": "纯木高塔",
    "monumentName": "山西应县佛宫寺释迦塔（世界最高最古纯木构八角楼阁塔）",
    "locationLabel": "山西朔州应县 · 辽清宁二年（1056，与北宋仁宗同期）",
    "scaleSpec": "通高 67.31 米 · 明五暗四（九层结构） · 全塔 54 种斗拱博物馆",
    "glbUrl": "/models/monument_song_yingxian_pagoda.glb",
    "bbox": [
      5.2,
      4.75,
      5.2
    ],
    "tagline": "不用一颗铁钉、凭数万木构件咬合耸立近七十米，历经千年大震炮击而不倾，被梁思成叹为“鬼斧神工”。",
    "archEssence": "应县木塔建于公元 1056 年，是全世界现存最高、最古老的纯木结构楼阁式建筑：平面呈八角形，外观五层六檐（底层施副阶周匝重檐），实则每两明层之间均设一道坚固的“平坐暗层”，内部暗嵌斜撑木骨构成刚柔并济的双环筒体抗震巨构！全塔共用多达 54 种不同形制的斗拱，被建筑学界尊为当之无愧的“中国古代斗拱第一博物馆”。",
    "materialsStruct": "内外双槽八角纯木筒体 · 明五暗四夹层斜撑 · 54 种斗拱攒合 · 十米铁刹",
    "roofBadge": "八角攒尖顶 + 副阶周匝六重飞檐",
    "dougongBadge": "全塔 54 种铺作（斗拱博物馆）",
    "courtyardBadge": "下托外方内八角双层须弥石台",
    "deconstructCode": "arch_pavilion_section",
    "hotspots": [
      {
        "x": 0.0,
        "y": 4.35,
        "z": 0.0,
        "id": "yx_spire",
        "badge": "① 铁刹避雷",
        "title": "八角攒尖顶与十米仰月铁刹",
        "detail": "塔顶高耸十余米锻铁宝刹，八条铁链系于八角脊端，兼具镇风配重与天然避雷针之奇效。"
      },
      {
        "x": 0.88,
        "y": 2.45,
        "z": 0.88,
        "id": "yx_anchen",
        "badge": "② 明五暗四",
        "title": "平坐暗层与隐蔽斜撑抗震环",
        "detail": "揭开外檐可见每层之间皆藏有一道刚性暗层斜撑桁架，正是木塔屹立 970 年不倒的结构奥秘。"
      },
      {
        "x": 0.0,
        "y": 1.65,
        "z": 1.12,
        "id": "yx_dougong",
        "badge": "③ 斗拱宝库",
        "title": "54 种变幻莫测的宋辽铺作",
        "detail": "从七铺作双抄双下昂到柱头攒尖，全塔汇聚 54 种功能各异的斗拱，冠绝天下木构。"
      },
      {
        "x": 0.0,
        "y": 0.88,
        "z": 1.52,
        "id": "yx_fujie",
        "badge": "④ 副阶周匝",
        "title": "底层重檐“副阶周匝”与八角石基",
        "detail": "底层外绕一圈回廊重檐以加宽底盘重心，下承上八角下四方巨石须弥台基，稳如泰山。"
      }
    ]
  },
  {
    "monumentCode": "song_jinci_hall",
    "eraCode": "song",
    "eraName": "五代两宋 · 法式醇和",
    "periodSpan": "907 — 1279",
    "sortOrder": 3,
    "subOrder": 3,
    "buildingType": "祠庙飞梁",
    "monumentName": "太原晋祠圣母殿与鱼沼飞梁（北宋盘龙柱重檐歇山孤例）",
    "locationLabel": "山西太原悬瓮山麓 · 北宋天圣年间（1023—1032）",
    "scaleSpec": "前跨十字石桥鱼沼飞梁 · 副阶周匝前廊深两间 · 八尊北宋木雕盘龙柱",
    "glbUrl": "/models/monument_song_jinci_hall.glb",
    "bbox": [
      5.6,
      2.85,
      5.4
    ],
    "tagline": "殿前碧泉架起中国最早十字立交石桥“鱼沼飞梁”，前廊八根怒目盘龙木柱与柔和宋式反宇交相辉映。",
    "archEssence": "晋祠圣母殿是北宋《营造法式》颁行前夕最纯正的宋代殿堂代表作：大殿大胆采用“减柱造”将前廊进深扩至两间，令殿前无比轩敞；前檐八根廊柱各雕一条矫健木质蟠龙，乃中国现存最早的木雕盘龙柱；外檐柱侧脚与角柱生起极为显著，屋顶覆翠绿琉璃剪边灰瓦，翼角柔和反宇；殿前更有北宋“鱼沼飞梁”十字形跨水石桥直通献殿，宛如大鸟展翼凌波。",
    "materialsStruct": "北宋副阶周匝减柱厅堂木架 · 前檐八尊木雕盘龙柱 · 十字跨水石桥鱼沼飞梁",
    "roofBadge": "宋式重檐歇山绿琉璃剪边顶",
    "dougongBadge": "上昂与下昂并施（北宋醇和铺作）",
    "courtyardBadge": "鱼沼碧泉 + 十字形石构飞梁",
    "deconstructCode": "arch_pavilion_section",
    "hotspots": [
      {
        "x": 0.0,
        "y": 2.52,
        "z": -0.88,
        "id": "jc_roof",
        "badge": "① 宋韵反宇",
        "title": "绿琉璃剪边重檐歇山反宇顶",
        "detail": "屋面凹曲流畅柔美，檐口随角柱生起划出微笑般的柔和弧线，尽显宋代审美之雅致醇和。"
      },
      {
        "x": 0.56,
        "y": 1.18,
        "z": 0.12,
        "id": "jc_dragon",
        "badge": "② 盘龙廊柱",
        "title": "前廊八尊北宋木雕蟠龙柱",
        "detail": "突破《营造法式》常规，八条木雕苍龙盘绕前檐柱身昂首吟啸，历经千年仍鳞爪飞扬。"
      },
      {
        "x": 0.0,
        "y": 0.42,
        "z": 1.28,
        "id": "jc_bridge",
        "badge": "③ 鱼沼飞梁",
        "title": "天下孤例十字水桥“鱼沼飞梁”",
        "detail": "方池清泉之中立三十四根八角石柱，承托南北直通、东西展翼的十字石桥，被梁思成誉为古代立交桥鼻祖。"
      },
      {
        "x": -2.15,
        "y": 0.95,
        "z": -0.45,
        "id": "jc_tree",
        "badge": "④ 周柏晋水",
        "title": "千年周柏与山水祠苑格局",
        "detail": "突破僵硬对称，古柏、难老泉水与宋代殿宇自然相融，开创祠庙园林化之典范。"
      }
    ]
  },
  {
    "monumentCode": "mingqing_taihe",
    "eraCode": "mingqing",
    "eraName": "元明清 · 官式斗口与样式雷",
    "periodSpan": "1271 — 1911",
    "sortOrder": 4,
    "subOrder": 1,
    "buildingType": "皇极宫殿",
    "monumentName": "北京紫禁城三台重檐庑殿大殿（样式雷烫样官式巅峰）",
    "locationLabel": "北京中轴线 · 清工部《工程做法则例》与江西永修样式雷图档",
    "scaleSpec": "三层汉白玉须弥座 · 十一间重檐庑殿黄琉璃顶 · 斗口制大木",
    "glbUrl": "/models/monument_mingqing_palace.glb",
    "bbox": [
      6.0,
      3.53,
      5.4
    ],
    "tagline": "三层汉白玉崇台拱卫金碧重檐庑殿，江西永修“样式雷”世家以寸木烫样统摄明清皇家礼制威仪。",
    "archEssence": "明清官式建筑走向高度定型与皇权威严：清雍正十二年《工程做法则例》确立十一等“斗口制”，屋顶改为“自下而上”五举、七举、九举累加的举架法，屋面高耸陡峻（举高逾 37%）；斗拱缩小至柱高六分之一，每间攒列五至八朵平身科，化作横贯檐下的青绿金彩装饰带；殿内以瓜柱叠梁（肥梁胖柱）取代唐宋叉手。鲜为人知的是，清代紫禁城、圆明园、天坛逾两百年皇家营造总设计师，皆出自江西九江永修的“样式雷”家族，其可层层揭顶验看隼卯的立体“烫样”，正是本平台三维解构之历史原型。",
    "materialsStruct": "官式十一等斗口制叠梁架 · 重檐黄琉璃瓦庑殿顶 · 三层汉白玉须弥座台基",
    "roofBadge": "官式举架重檐庑殿金顶（陡峻 37.5%）",
    "dougongBadge": "斗口制密列平身科（缩至柱高 16%）",
    "courtyardBadge": "三层汉白玉须弥座 + 丹陛御道",
    "deconstructCode": "arch_siheyuan_chuihua",
    "hotspots": [
      {
        "x": 0.0,
        "y": 3.35,
        "z": 0.0,
        "id": "mq_roof",
        "badge": "皇家极制",
        "title": "重檐庑殿黄琉璃顶与九举曲线",
        "detail": "重檐庑殿顶为古建最高等级，采用自下而上五举、七举、九举累加法，屋脊高耸庄重，满覆皇家专用明黄琉璃瓦与仙人走兽。"
      },
      {
        "x": 1.35,
        "y": 1.98,
        "z": 1.05,
        "id": "mq_dougong",
        "badge": "斗口演变",
        "title": "密列平身科青绿彩画檐带",
        "detail": "至清代，斗拱高度仅占檐柱约 16%，出檐缩短至 1.85 米以内，每间密布多攒斗拱，力学悬挑职能让位于繁复华美的等级秩序。"
      },
      {
        "x": 0.0,
        "y": 1.45,
        "z": 0.92,
        "id": "mq_yangshilei",
        "badge": "江右匠魂",
        "title": "瓜柱叠梁与江西“样式雷”烫样",
        "detail": "揭开重檐可见内部粗壮“肥梁胖柱”瓜柱叠梁架；江西永修雷氏八代掌管清廷样式房，必先以楠木宣纸制成百一比例揭顶烫样呈御览。"
      },
      {
        "x": 0.0,
        "y": 0.52,
        "z": 1.85,
        "id": "mq_terrace",
        "badge": "中轴礼序",
        "title": "三层汉白玉须弥座与丹陛",
        "detail": "高达八米的洁白汉白玉三台须弥座层层退收，中设雕龙御路丹陛，每层望柱下设螭首，暴雨时现“千龙吐水”奇观。"
      }
    ]
  },
  {
    "monumentCode": "mingqing_qiniandian",
    "eraCode": "mingqing",
    "eraName": "元明清 · 官式斗口与样式雷",
    "periodSpan": "1271 — 1911",
    "sortOrder": 4,
    "subOrder": 2,
    "buildingType": "皇家祭坛",
    "monumentName": "北京天坛祈年殿（三台汉白玉祈谷坛 · 三重檐蓝琉璃攒尖圆殿）",
    "locationLabel": "北京天坛北垣 · 明永乐始建 / 清光绪江西永修样式雷烫样重修",
    "scaleSpec": "三层圆形汉白玉坛基 · 二十八楠木天象柱网 · 三重青蓝琉璃鎏金宝顶",
    "glbUrl": "/models/monument_mingqing_qiniandian.glb",
    "bbox": [
      5.6,
      4.05,
      5.6
    ],
    "tagline": "以二十八根楠木巨柱对应四季、十二月与十二时辰，三重深蓝琉璃圆檐如苍穹垂覆，更是江西“样式雷”传世烫样之冠。",
    "archEssence": "天坛祈年殿是中国礼制宇宙观与木构几何学的绝唱：下承三层洁白汉白玉圆形祈谷坛，全殿无大梁长檩、无一寸铁钉，纯靠内圈四根“龙井柱”（象四季）、中圈十二根金柱（象十二月）、外圈十二根檐柱（象十二时辰，合二十四节气）及层层斗拱托起高 38 米的三重檐圆形攒尖巨顶；满覆象征蓝天的青蓝琉璃瓦。光绪十五年雷击焚毁后，正是凭江西永修“样式雷”家族保存的精细立体烫样得以丝毫不差复原！",
    "materialsStruct": "二十八柱天象圆形纯木架 · 三重檐青蓝琉璃瓦圆攒尖顶 · 三层汉白玉圆形祈谷坛",
    "roofBadge": "三重檐青蓝琉璃攒尖金顶",
    "dougongBadge": "清官式溜金斗拱层叠托檐",
    "courtyardBadge": "三层汉白玉圆坛（天圆地方）",
    "deconstructCode": "arch_siheyuan_chuihua",
    "hotspots": [
      {
        "x": 0.0,
        "y": 3.75,
        "z": 0.0,
        "id": "qn_top",
        "badge": "① 象天蓝瓦",
        "title": "三重青蓝琉璃圆檐与鎏金宝顶",
        "detail": "自明嘉靖起三层屋檐一统改为象征皇天上帝的深蓝琉璃瓦，冠以硕大鎏金宝顶，轮廓崇高纯净。"
      },
      {
        "x": 0.42,
        "y": 1.85,
        "z": 0.42,
        "id": "qn_pillars",
        "badge": "② 天象柱网",
        "title": "4+12+12 二十八宿节气楠木柱",
        "detail": "揭顶可见中心四根通天龙井柱与内外二十四根金柱檐柱，将中国历法二十四节气化为真实承重结构。"
      },
      {
        "x": 1.18,
        "y": 1.82,
        "z": 0.65,
        "id": "qn_tangyang",
        "badge": "③ 样式雷魂",
        "title": "永修“样式雷”祈年殿立体烫样",
        "detail": "中国国家博物馆与故宫现存多具清代雷氏家族精制的祈年殿楠木烫样，一榫一卯皆可拆解，助光绪大修完璧重生。"
      },
      {
        "x": 0.0,
        "y": 0.52,
        "z": 1.95,
        "id": "qn_altar",
        "badge": "④ 祈谷圆坛",
        "title": "三层汉白玉雕栏圆形祈谷坛",
        "detail": "坛面块数、栏板望柱皆合“九”之阳数极制，洁白石坛衬托深蓝圆殿恍若浮于云端。"
      }
    ]
  },
  {
    "monumentCode": "mingqing_belltower",
    "eraCode": "mingqing",
    "eraName": "元明清 · 官式斗口与样式雷",
    "periodSpan": "1271 — 1911",
    "sortOrder": 4,
    "subOrder": 3,
    "buildingType": "中轴城楼",
    "monumentName": "明代西安钟楼（四方十字券洞城台 · 重檐三滴水四角攒尖楼阁）",
    "locationLabel": "陕西西安四街交汇城心 · 明洪武十七年（1384）官式城楼孤冠",
    "scaleSpec": "九米青砖四通十字券洞高台 · 重檐三滴水翠绿琉璃剪边金顶",
    "glbUrl": "/models/monument_mingqing_belltower.glb",
    "bbox": [
      5.4,
      4.2,
      5.4
    ],
    "tagline": "雄踞古城东西南北四条大街十字轴心，下辟四方券洞通车马，上起“重檐三滴水”描金彩画飞阁，晨钟暮鼓统摄全城。",
    "archEssence": "西安钟楼是中国现存体量最大、形制最完备的明代城市中心钟楼：底座为边长 35.5 米的青砖包砌高台，四面正中贯通高大砖石拱券门洞，令全城四方车马穿台而过；台顶木楼外观三层重檐（“重檐三滴水”），实为两层暗藏结构，四角攒尖顶覆深绿琉璃瓦并冠以真金包裹的“金顶”，檐下旋子彩画与金琐菱花隔扇流光溢彩，西北角高悬唐代景云铜钟摹本。",
    "materialsStruct": "四向十字砖石筒拱高台 · 明代官式重檐三滴水木楼 · 绿琉璃瓦裹金攒尖宝顶",
    "roofBadge": "明式重檐三滴水四角攒尖金顶",
    "dougongBadge": "明初醇厚斗拱配和玺旋子彩画",
    "courtyardBadge": "四通十字券洞青砖城台",
    "deconstructCode": "arch_siheyuan_chuihua",
    "hotspots": [
      {
        "x": 0.0,
        "y": 3.88,
        "z": 0.0,
        "id": "bt_crown",
        "badge": "① 真金宝顶",
        "title": "四角攒尖绿琉璃顶与包金宝顶",
        "detail": "顶层四坡交汇于内裹桐木、外贴真金箔的鎏金宝顶，与深绿琉璃瓦屋面形成华贵夺目的明代皇家色彩。"
      },
      {
        "x": 0.95,
        "y": 2.68,
        "z": 0.95,
        "id": "bt_eaves",
        "badge": "② 三滴水制",
        "title": "“重檐三滴水”层叠飞檐雨帘",
        "detail": "三层屋檐逐级内收，降雨时雨水自上而下三次跌落如珠帘垂挂，故名“三滴水”。"
      },
      {
        "x": -1.38,
        "y": 1.58,
        "z": 1.38,
        "id": "bt_bell",
        "badge": "③ 景云晨钟",
        "title": "台角高悬“天下第一名钟”",
        "detail": "高台西北角悬巨型青铜大钟，古时“晨钟暮鼓”报时定更，声闻数十里。"
      },
      {
        "x": 0.0,
        "y": 0.62,
        "z": 1.82,
        "id": "bt_vault",
        "badge": "④ 十字城台",
        "title": "贯通全城四街的十字砖石券洞",
        "detail": "四面券洞正对东南西北四门大街，以一座高楼锁钥整座棋盘格礼制都城的空间几何中心。"
      }
    ]
  },
  {
    "monumentCode": "modern_museum",
    "eraCode": "modern",
    "eraName": "近现代与当代 · 东方地域转译",
    "periodSpan": "1920s — 至今",
    "sortOrder": 5,
    "subOrder": 1,
    "buildingType": "山水场馆",
    "monumentName": "当代东方地域主义山水美术馆（粉墙折板钢木水院）",
    "locationLabel": "江南与江右当代新中式公共及人居范式（致敬梁思成、贝聿铭、王澍）",
    "scaleSpec": "几何粉墙黛边折板采光顶 · 钢木悬挑轩廊 · 片石镜面水院",
    "glbUrl": "/models/monument_modern_museum.glb",
    "bbox": [
      5.8,
      2.45,
      5.2
    ],
    "tagline": "褪去繁复雕饰，以钢木折板坡顶、素白粉墙与片石水院，让千年东方空间意境在现代材料中重生。",
    "archEssence": "自 1930 年代梁思成、刘敦桢创立中国营造学社用现代测绘科学破译古建密码，至当代贝聿铭苏州博物馆、王澍象山校园及江西景德镇御窑与古村活化，中国建筑完成了从“复古大屋顶”向“现代地域主义精神转译”的蜕变：抛弃假古董式的混凝土斗拱，改以钢木复合桁架实现无柱通透大跨度，以几何切割的黛边折板天窗过滤天光，借一池静水、数叠片石与一扇月洞门，将“步移景异、天人合一”的千年栖居哲学无缝注入当代公共场馆与日常居室。",
    "materialsStruct": "现代钢木复合悬挑桁架 · 素白清水混凝土粉墙 · 黛色金属折板采光顶 · 超白玻璃格心幕墙",
    "roofBadge": "几何折板采光坡顶（现代转译 24.5%）",
    "dougongBadge": "钢木复合悬挑节点（免斗拱真结构）",
    "courtyardBadge": "镜面理水水院 + 片石月洞景墙",
    "deconstructCode": "arch_moon_gate_wall",
    "hotspots": [
      {
        "x": -0.35,
        "y": 2.25,
        "z": -0.15,
        "id": "mod_roof",
        "badge": "形制转译",
        "title": "粉墙黛边几何折板采光顶",
        "detail": "脱胎于江南与赣皖传统坡顶轮廓，将其提炼为利落的现代几何折面，屋脊嵌入遮阳条形天窗，令室内终日沐浴柔和漫射天光。"
      },
      {
        "x": 1.15,
        "y": 1.35,
        "z": 0.65,
        "id": "mod_frame",
        "badge": "现代结构",
        "title": "钢木复合悬挑轩廊梁架",
        "detail": "以深灰型钢与温润花旗松胶合木组合成现代张弦桁架，用真实材料力学呼应唐宋大木的诚实精神，释放自由流动的室内平面。"
      },
      {
        "x": 1.55,
        "y": 0.95,
        "z": 1.15,
        "id": "mod_water",
        "badge": "园冶新解",
        "title": "片石水院与月洞框景",
        "detail": "“以壁为纸，以石为绘”，月洞景墙框取一池碧水与青松倒影，正是当代小户型居室借鉴微缩中式景深的绝佳范本。"
      },
      {
        "x": -0.55,
        "y": 1.05,
        "z": 0.85,
        "id": "mod_curtain",
        "badge": "节能界面",
        "title": "双层Low-E玻璃内嵌传统格心",
        "detail": "将冰裂纹与直棂比例转译为断桥遮阳格栅，既满足现代建筑严苛保温气密标准，又保留了随节气游走的光影诗意。"
      }
    ]
  },
  {
    "monumentCode": "modern_jingdezhen_vault",
    "eraCode": "modern",
    "eraName": "近现代与当代 · 东方地域转译",
    "periodSpan": "1920s — 至今",
    "sortOrder": 5,
    "subOrder": 2,
    "buildingType": "◆ 江右当代地标",
    "monumentName": "江西景德镇御窑博物馆（老窑砖双曲抛物线拱壳群院落）",
    "locationLabel": "江西景德镇珠山御窑厂遗址 · 当代中国地域主义建筑世界大奖杰作",
    "scaleSpec": "八座尺度各异双曲红窑砖拱壳 · 窑渣再生砌体 · 下沉明代御窑遗迹水院",
    "glbUrl": "/models/monument_modern_jingdezhen_vault.glb",
    "bbox": [
      5.8,
      1.95,
      5.2
    ],
    "tagline": "汲取景德镇千年柴烧“挛窑”砖拱基因，以回收老窑砖砌筑轻盈双曲拱壳，让当代建筑从江西红土地里自然生长。",
    "archEssence": "由朱锫主持设计的景德镇御窑博物馆，是当代中国建筑摆脱西方玻璃幕墙同质化、回归本土工匠基因的世界级范本：设计以景德镇传统蛋形柴窑（镇窑）的“无模数砖拱（挛窑）”为原型，采集当地拆窑废弃的老红砖与新烧窑砖混合砌筑在混凝土薄壳两侧，生成八座高低错落的双曲抛物线拱筒；拱端敞开将明代御窑遗址、下沉水院与珠山龙珠阁框入画卷，实现了江右窑作智慧的当代涅槃。",
    "materialsStruct": "新老景德镇再生红窑砖双曲薄壳拱 · 混凝土张弦肋拱 · 覆水御窑考古遗址院落",
    "roofBadge": "双曲抛物线再生红窑砖拱壳",
    "dougongBadge": "现代无柱薄壳张弦拱结构",
    "courtyardBadge": "下沉御窑遗址坑 + 镜面理水水院",
    "deconstructCode": "arch_ganpai_skywell",
    "hotspots": [
      {
        "x": 0.35,
        "y": 1.58,
        "z": 0.15,
        "id": "jd_vault",
        "badge": "① 挛窑拱壳",
        "title": "双曲抛物线红砖拱筒群",
        "detail": "脱胎于景德镇千年柴窑“挛窑”营造法，双向微曲的砖拱拥有极高结构刚度，内部无一根立柱而深邃神圣。"
      },
      {
        "x": -0.85,
        "y": 1.22,
        "z": -0.65,
        "id": "jd_brick",
        "badge": "② 老砖重生",
        "title": "回收柴窑老窑砖与窑渣肌理",
        "detail": "每一块带着千年窑火釉斑与烟熏痕迹的废旧老窑砖被重新砌入墙拱，封存着半部景德镇制瓷记忆。"
      },
      {
        "x": 0.65,
        "y": 0.32,
        "z": 1.35,
        "id": "jd_ruin",
        "badge": "③ 遗址共生",
        "title": "拱下直视明清御窑考古探方",
        "detail": "建筑顺应地下古窑遗址走势轻盈避让，游人步入拱廊即可俯瞰真实的明代御窑残片地层。"
      },
      {
        "x": -1.15,
        "y": 0.22,
        "z": 0.55,
        "id": "jd_water",
        "badge": "④ 拱影映水",
        "title": "半月形镜池倒映双曲砖拱",
        "detail": "拱端半圆开口倒映于浅池静水之中，合成圆满窑膛光环，夏季江风携水汽穿拱而过清凉宜人。"
      }
    ]
  },
  {
    "monumentCode": "modern_crown_pavilion",
    "eraCode": "modern",
    "eraName": "近现代与当代 · 东方地域转译",
    "periodSpan": "1920s — 至今",
    "sortOrder": 5,
    "subOrder": 3,
    "buildingType": "现代巨构",
    "monumentName": "现代“东方之冠”巨型层叠钢构斗拱国家馆（何镜堂团队代表作）",
    "locationLabel": "上海浦东世博轴心 · 当代大国纪念性大跨度斗拱转译经典",
    "scaleSpec": "四根巨型核心筒立柱抬升 · 56 根钢箱梁层叠九宫出跳 · 城市架空九州清晏台",
    "glbUrl": "/models/monument_modern_crown_pavilion.glb",
    "bbox": [
      5.8,
      3.55,
      5.6
    ],
    "tagline": "将传统木构小小一攒“斗拱”放大百倍化作七十米巨型钢桁架层叠悬挑，以现代钢铁工业语汇重塑盛唐般雄浑冠冕。",
    "archEssence": "以何镜堂院士领衔设计的中国馆“东方之冠”，开创了传统大木符号向超大型现代公共钢结构转译的标志性路径：底层以四根混凝土巨型筒柱将主体高高托起，释放出宽广荫凉的架空“九州清晏”市民山水基座；上部由 56 根涂装七种阶梯“故宫红”的大跨度钢箱梁纵横交叠、逐层向外悬挑出跳，把中国独有的“斗拱层叠力学”直接转化为整座建筑的真实承重骨架与遮阳生态屋盖。",
    "materialsStruct": "四巨柱核心筒支承 · 56 根大跨度箱形钢梁九宫叠挑 · 七色渐变中国红氟碳铝板",
    "roofBadge": "层叠悬挑九宫格采光屋顶花园",
    "dougongBadge": "巨尺度现代钢桁架结构斗拱",
    "courtyardBadge": "底层全架空“九州清晏”山水广场",
    "deconstructCode": "arch_tang_dougong",
    "hotspots": [
      {
        "x": 0.0,
        "y": 3.35,
        "z": 0.0,
        "id": "cp_crown",
        "badge": "① 钢骨斗拱",
        "title": "56 根巨型钢箱梁层叠悬挑冠冕",
        "detail": "不再把斗拱当作檐下装饰挂件，而是将“纵横穿插、逐层出跳”法则放大为整栋场馆的大跨度钢桁架体系。"
      },
      {
        "x": 1.45,
        "y": 2.55,
        "z": 1.45,
        "id": "cp_red",
        "badge": "② 七阶华红",
        "title": "由外及内七色退晕“故宫红”",
        "detail": "历经数百次色彩试验，外明内暗搭配七种不同明度的中国红肌理板，令巨型体量在阳光下层次分明而不压抑。"
      },
      {
        "x": -1.35,
        "y": 2.05,
        "z": 1.35,
        "id": "cp_shade",
        "badge": "③ 自遮阳腔",
        "title": "倒金字塔层叠自遮阳节能体系",
        "detail": "上宽下窄的层叠挑檐如盛唐深檐般阻绝盛夏高角度烈日，底层架空广场形成天然拔风冷岛。"
      },
      {
        "x": 0.0,
        "y": 0.42,
        "z": 1.85,
        "id": "cp_plaza",
        "badge": "④ 九州清晏",
        "title": "架空巨柱下的东方山水基座",
        "detail": "四柱高抬释放出全天候遮阴避雨的公共庆典台基与理水镜池，呼应古代“高台明堂”礼制空间。"
      }
    ]
  },
  {
    "monumentCode": "tang_nanchan",
    "eraCode": "tang",
    "eraName": "隋唐五代 · 雄浑豪劲",
    "periodSpan": "581 — 960",
    "sortOrder": 2,
    "subOrder": 4,
    "buildingType": "最古唐构",
    "monumentName": "山西五台山南禅寺大殿（唐建中三年 · 现存最古原构木殿）",
    "locationLabel": "山西忻州五台县 · 公元 782 年中国现存最古老木构殿堂",
    "scaleSpec": "面阔三间进深三间 · 殿内彻上无柱 · 五铺作双抄偷心造",
    "glbUrl": "/models/monument_tang_nanchan.glb",
    "bbox": [5.0, 2.38, 4.8],
    "tagline": "建中三年劫后孤存，无普拍枋、无补间铺作、殿内无一根内柱，凝练盛唐木构至简至雄之骨。",
    "archEssence": "南禅寺大殿建于唐德宗建中三年（782），比佛光寺东大殿尚早七十五年，因深藏五台山乡野而逃过会昌灭佛，成为中国现存最早的原构木建筑：全殿仅由十二根檐柱承托四架椽屋盖，柱头仅施阑额而无普拍枋，柱头铺作采用极古朴的五铺作双抄偷心造，屋顶举高平缓（约 1/5.15），正脊两端施强劲内弯唐式鸱吻。",
    "materialsStruct": "十二檐柱无内柱 · 五铺作双抄偷心造 · 平缓九脊歇山灰瓦顶",
    "roofBadge": "单檐歇山顶（举高 1:5.15）",
    "dougongBadge": "五铺作双抄偷心造（无补间）",
    "courtyardBadge": "崇高砖包夯土台 + 唐代石灯幢",
    "deconstructCode": "arch_tang_dougong",
    "hotspots": [
      { "x": 0.0, "y": 2.25, "z": 0.25, "id": "nc_roof", "badge": "① 最古歇山", "title": "平缓唐风九脊歇山与鸱吻", "detail": "屋面坡度平缓舒展，正脊两端存唐代原制月牙形鸱吻，毫无后世繁缛雕饰。" },
      { "x": 1.22, "y": 1.56, "z": -0.75, "id": "nc_dg", "badge": "② 偷心双抄", "title": "五铺作双抄偷心造柱头斗拱", "detail": "华拱两跳皆不施横拱（偷心造），且柱间无补间铺作、阑额上无普拍枋，尽显中唐古制。" }
    ]
  },
  {
    "monumentCode": "wudai_hualin",
    "eraCode": "tang",
    "eraName": "隋唐五代 · 雄浑豪劲",
    "periodSpan": "581 — 960",
    "sortOrder": 2,
    "subOrder": 5,
    "buildingType": "五代孤例",
    "monumentName": "福建福州华林寺大殿（长江以南现存最早原构木殿）",
    "locationLabel": "福建福州市鼓楼区 · 五代乾化/乾德年间江南唯一木构孤例",
    "scaleSpec": "三间四架椽九脊顶 · 圆浑梭形巨柱 · 七铺作双杪双下昂",
    "glbUrl": "/models/monument_wudai_hualin.glb",
    "bbox": [5.2, 2.86, 4.9],
    "tagline": "承唐启宋的江南千年孤品，斗拱高逾柱高之半，更跨海成为日本镰仓时代“大佛样”建筑祖源。",
    "archEssence": "全国现存五代木构仅五座（山西四座、福建一座），福州华林寺大殿即为长江以南唯一五代木构遗珍：为抵御东南沿海台风与梅雨，匠人采用上下收分的圆浑梭柱，柱头施超大七铺作双杪双下昂斗拱，并提高屋面举折以利迅捷排水，其穿插构造直接影响了南宋重源和尚传入日本的“大佛样”。",
    "materialsStruct": "闽地圆浑梭柱 · 七铺作双杪双下昂 · 高举折抗风九脊歇山顶",
    "roofBadge": "九脊歇山顶（南方高举折）",
    "dougongBadge": "七铺作双杪双下昂",
    "courtyardBadge": "江南古刹高台石阶",
    "deconstructCode": "arch_tang_dougong",
    "hotspots": [
      { "x": 1.28, "y": 1.72, "z": -1.0, "id": "hl_dg", "badge": "① 大佛样源", "title": "七铺作双杪双下昂巨拱", "detail": "三间小殿竟施皇室最高等级七铺作斗拱，用材硕大冠绝江南。" },
      { "x": -0.45, "y": 1.05, "z": -1.0, "id": "hl_col", "badge": "② 梭形巨柱", "title": "五代圆浑梭柱收分", "detail": "柱身中部微丰、上下收杀呈优美梭形，兼具视觉张力与抗风稳定性。" }
    ]
  },
  {
    "monumentCode": "song_monidian",
    "eraCode": "song",
    "eraName": "两宋辽金 · 醇和俊秀",
    "periodSpan": "960 — 1279",
    "sortOrder": 3,
    "subOrder": 4,
    "buildingType": "北宋官式",
    "monumentName": "河北正定隆兴寺摩尼殿（北宋皇祐四年 · 十字四面抱厦孤品）",
    "locationLabel": "河北石家庄正定县 · 公元 1052 年北宋官式建筑教科书标杆",
    "scaleSpec": "七间方形副阶周匝 · 四面山花向前歇山抱厦 · 绿琉璃剪边",
    "glbUrl": "/models/monument_song_monidian.glb",
    "bbox": [5.8, 2.96, 5.8],
    "tagline": "重檐歇山四面各出山花向前的龟头屋抱厦，曲线流转如飞鹤展翼，被梁思成盛赞“只在宋画里见过”。",
    "archEssence": "正定隆兴寺摩尼殿建于北宋仁宗皇祐四年（1052），早于《营造法式》颁行四十八年，是研究北宋官式大木的无上标本：平面呈严整十字对称，方形重檐歇山殿身四面正中各接出一座山花朝前的歇山顶抱厦（宋称“龟头屋”），外檐五铺作单杪单下昂偷心造，屋顶灰瓦心配翡翠绿琉璃剪边，端庄与灵动兼得。",
    "materialsStruct": "十字副阶周匝柱网 · 五铺作单杪单下昂 · 灰瓦绿琉璃剪边十字抱厦顶",
    "roofBadge": "重檐歇山 + 四面十字抱厦",
    "dougongBadge": "五铺作单杪单下昂偷心造",
    "courtyardBadge": "十字对称崇台踏道",
    "deconstructCode": "arch_tang_dougong",
    "hotspots": [
      { "x": 0.0, "y": 1.72, "z": -1.95, "id": "mn_baosha", "badge": "① 十字抱厦", "title": "四面山花向前龟头屋抱厦", "detail": "打破传统单向立面，东南西北四面各出歇山抱厦，塑造立体丰富的重檐轮廓。" },
      { "x": 0.0, "y": 2.75, "z": 0.0, "id": "mn_glaze", "badge": "② 琉璃剪边", "title": "宋制青灰瓦心绿琉璃剪边", "detail": "屋面主体覆青灰筒板瓦，唯檐口与脊饰镶嵌翠绿琉璃，清雅隽永。" }
    ]
  },
  {
    "monumentCode": "liao_dulesi",
    "eraCode": "song",
    "eraName": "两宋辽金 · 醇和俊秀",
    "periodSpan": "960 — 1279",
    "sortOrder": 3,
    "subOrder": 5,
    "buildingType": "八大辽构",
    "monumentName": "天津蓟州独乐寺观音阁（辽统和二年 · 现存最古高层木楼阁）",
    "locationLabel": "天津市蓟州区 · 公元 984 年八大辽构魁首 · 明二暗三叉柱造",
    "scaleSpec": "面阔五间进深四间 · 外两层内三层暗层 · 承托十六米观音巨塑",
    "glbUrl": "/models/monument_liao_dulesi.glb",
    "bbox": [5.4, 3.88, 4.8],
    "tagline": "早于应县木塔七十二年的辽代高层木构鼻祖，历经二十八次地震（含唐山大震）而岿然不动。",
    "archEssence": "独乐寺观音阁重建于辽统和二年（984），是中国现存最古老的多层木构楼阁：外观两层，实则腰檐平坐处设刚性暗层（明二暗三），围绕中央十六米高辽代十一面观音泥塑开辟六角形通高空井；上层檐柱采用经典“叉柱造”向内收进半柱径插于平坐斗拱之上，全阁融汇二十四种硕大斗拱，尽显契丹辽构接续盛唐之豪迈。",
    "materialsStruct": "明二暗三刚性夹层 · 叉柱造退收柱网 · 上檐七铺作双杪双下昂",
    "roofBadge": "五间九脊重檐歇山巨顶",
    "dougongBadge": "二十四种辽式铺作集群",
    "courtyardBadge": "最早庑殿山门 + 高阁中轴",
    "deconstructCode": "arch_tang_dougong",
    "hotspots": [
      { "x": 0.0, "y": 2.82, "z": -0.96, "id": "dl_plaque", "badge": "① 观音之阁", "title": "上檐七铺作与李白题匾", "detail": "上檐施雄大七铺作双杪双下昂，明间悬“观音之阁”陡匾，气势凛然。" },
      { "x": 1.52, "y": 2.05, "z": -0.95, "id": "dl_chazhu", "badge": "② 叉柱暗层", "title": "腰檐平坐暗层与叉柱造", "detail": "二层暗层如水平刚性环梁箍紧全阁，上层柱脚十字开口叉立于平坐柱头斗拱之上。" }
    ]
  },
  {
    "monumentCode": "yuan_yonglegong",
    "eraCode": "mingqing",
    "eraName": "元明清官式 · 宏整严丽",
    "periodSpan": "1262 — 1911",
    "sortOrder": 4,
    "subOrder": 4,
    "buildingType": "元代巨构",
    "monumentName": "山西芮城永乐宫三清殿（元中统三年 · 顶级道教庑殿巨构）",
    "locationLabel": "山西运城芮城县 · 公元 1262 年元代官式大殿代表（山西占全国元构八成）",
    "scaleSpec": "七间单檐庑殿顶 · 粗壮大内额减柱 · 孔雀蓝琉璃三米鸱吻",
    "glbUrl": "/models/monument_yuan_yonglegong.glb",
    "bbox": [5.8, 2.82, 5.2],
    "tagline": "山西独占全国八成以上元代木构之冠冕代表，粗壮大额承托孔雀蓝琉璃巨脊，内藏《朝元图》鸿篇壁画。",
    "archEssence": "永乐宫三清殿建于元中统三年（1262），展现了元代木构由宋式严密模数迈向豪放自由的鲜明特征：前接宽阔工字形月台，七间大殿采用粗壮原木大阑额与由额垫板，柱头六铺作单抄双下昂、补间施 45° 斜拱；殿内借减柱大额腾出宏阔空间以铺陈四百平米《朝元图》壁画，屋顶正脊饰元代罕见孔雀蓝釉琉璃花脊与近三米高巨型鸱吻。",
    "materialsStruct": "元式大阑额与斜拱 · 七间单檐庑殿顶 · 孔雀蓝釉琉璃正脊鸱吻",
    "roofBadge": "七间单檐庑殿（孔雀蓝琉璃脊）",
    "dougongBadge": "六铺作单抄双下昂 + 45°斜拱",
    "courtyardBadge": "工字形崇高礼制月台",
    "deconstructCode": "arch_tang_dougong",
    "hotspots": [
      { "x": 0.0, "y": 2.72, "z": 0.35, "id": "yl_ridge", "badge": "① 孔雀蓝脊", "title": "元代孔雀蓝琉璃正脊与三米鸱吻", "detail": "元代河东琉璃烧造冠绝一时，孔雀蓝釉色深邃华贵，两端巨吻高达近三米。" },
      { "x": 0.68, "y": 1.65, "z": -0.72, "id": "yl_beam", "badge": "② 大额斜拱", "title": "粗犷大阑额与补间斜拱", "detail": "元构打破宋制束缚，以大断面原木内额配合斜向出跳斗拱，力学刚劲豪迈。" }
    ]
  }
]

export const ATLAS_LANDMARKS_FALLBACK: AtlasLandmarkDto[] = [
  {
    "landmarkCode": "cn_gan_central",
    "scope": "CHINA",
    "sortOrder": 1,
    "name": "赣派 · 流坑红石望火墙三进大宅",
    "schoolBadge": "◆ 江右赣派C位",
    "provinceOrCity": "江西省",
    "locationDetail": "抚州乐安流坑古村 / 南昌安义千年古村群",
    "climateZone": "夏热冬冷 · 江右盆地酷暑梅雨区",
    "lat": 27.95,
    "lng": 115.89,
    "winterNoonSolarDeg": 38.61,
    "summerNoonSolarDeg": 85.49,
    "isJiangxi": true,
    "accentHex": "#C85A48",
    "glbUrl": "/models/vernacular_ganpai_compound.glb",
    "physicsMode": "STACK_SKYWELL",
    "painPoint": "盛夏盆地酷暑逾 40℃ 闷热少风，春夏梅雨倾盆易涝，聚族连片木屋极易火烧连营。",
    "architecturalSolution": "外筑素面水磨青砖高耸阶梯“望火墙”阻断火势与西晒；大门四角镶砌赣抚丹霞红砂石防潮耐蚀；内部三进串联极窄深天井（宽深比仅 0.42），底蓄凉水、顶受日晒，形成天然“热压拔风烟囱”，将穿堂凉风源源抽入敞厅，暴雨则经红石龙虎暗沟瞬时排净。",
    "culturalStory": "赣派民居不施粉黛而显素砖红石之骨气，堂内悬圆润桐油“冬瓜梁”。这片江右水土不仅孕育了朱陆理学书院，更走出了执掌清代皇家宫苑两百年的永修“样式雷”建筑世家。",
    "keyMetrics": [
      {
        "label": "天井高宽拔风比",
        "value": "D/H = 0.42"
      },
      {
        "label": "外围青砖空斗墙",
        "value": "36 cm 隔热层"
      },
      {
        "label": "年均梅雨降水量",
        "value": "1720 mm"
      }
    ],
    "deconstructCode": "arch_ganpai_skywell"
  },
  {
    "landmarkCode": "cn_gan_hakka",
    "scope": "CHINA",
    "sortOrder": 2,
    "name": "赣南 · 关西新围九井十八厅方堡",
    "schoolBadge": "◆ 赣南客家C位",
    "provinceOrCity": "江西省",
    "locationDetail": "赣州龙南关西镇 · 东方古罗马砖石城堡",
    "climateZone": "亚热带山地 · 赣南湿热聚族防御区",
    "lat": 24.91,
    "lng": 114.79,
    "winterNoonSolarDeg": 41.65,
    "summerNoonSolarDeg": 88.53,
    "isJiangxi": true,
    "accentHex": "#D4AE6A",
    "glbUrl": "/models/vernacular_hakka_weiwu_full.glb",
    "physicsMode": "NINE_WELLS_MATRIX",
    "painPoint": "南岭群山匪患频仍需全族固守，而百间密闭深宅在亚热带湿热气候下极易闷腐缺光。",
    "architecturalSolution": "外围筑起厚达 1.35 米的糯米三合土包青砖高墙，四角耸立枪眼炮楼；围内摒弃单一院落，独创 3×3 棋盘式“九井十八厅”——九口采光水井受太阳角度变化形成微气压梯度，令纵横巷道终日清风流转，地下暗渠贯通九井，兼具自流排洪与战时汲水之功。",
    "culturalStory": "与闽西圆形土楼迥异，赣南客家围屋严守“家、祠、堡合一”的方形中轴礼制：中轴三进设下厅、叙伦堂、享堂，两侧十八厅对称铺展，堪称中国民间防御与微气候工程的奇迹。",
    "keyMetrics": [
      {
        "label": "三合土外堡墙厚",
        "value": "135 cm 防御隔热"
      },
      {
        "label": "棋盘通风天井阵",
        "value": "3×3 九井十八厅"
      },
      {
        "label": "围屋热惰性指标",
        "value": "D = 6.90"
      }
    ],
    "deconstructCode": "arch_hakka_weiwu"
  },
  {
    "landmarkCode": "cn_jing_siheyuan",
    "scope": "CHINA",
    "sortOrder": 3,
    "name": "京派 · 北京皇城三进规整四合院",
    "schoolBadge": "京派官式民居",
    "provinceOrCity": "北京市",
    "locationDetail": "北京东四 / 什刹海历史街区",
    "climateZone": "寒冷干燥 · 华北冬季严寒风沙区",
    "lat": 39.9,
    "lng": 116.4,
    "winterNoonSolarDeg": 26.66,
    "summerNoonSolarDeg": 73.54,
    "isJiangxi": false,
    "accentHex": "#B2352B",
    "glbUrl": "/models/vernacular_beijing_siheyuan.glb",
    "physicsMode": "SOLAR_COURTYARD",
    "painPoint": "北纬 40° 严冬漫长、西北寒风凛冽多沙尘，急需最大化截获冬日阳光并严密蓄热御寒。",
    "architecturalSolution": "采用宽阔舒朗的阳光庭院（院深与房高比 D/H ≈ 2.85），精确确保冬至正午 26.6° 低角度阳光越过南倒座房照暖北正房满堂，夏至 73.5° 烈日则被前出廊檐口挡在窗外；外墙厚砌近半米磨砖对缝青砖且北墙绝不开窗，东南巽位辟一殿一卷垂花门与影壁障风纳吉。",
    "culturalStory": "京师王府与官式四合院的营建规制，与清廷工部样式房一脉相承；江西永修“样式雷”留存的诸多京城宅第烫样，至今仍是研究北方合院尺度之圭臬。",
    "keyMetrics": [
      {
        "label": "冬至正午太阳角",
        "value": "26.6° 满堂纳阳"
      },
      {
        "label": "庭院进深檐高比",
        "value": "D/H = 2.85"
      },
      {
        "label": "北向御寒青砖墙",
        "value": "49 cm 蓄热墙"
      }
    ],
    "deconstructCode": "arch_siheyuan_chuihua"
  },
  {
    "landmarkCode": "cn_jin_yaodong",
    "scope": "CHINA",
    "sortOrder": 4,
    "name": "晋派 · 平遥砖券窑洞叠楼大院",
    "schoolBadge": "晋商黄土堡院",
    "provinceOrCity": "山西省",
    "locationDetail": "晋中平遥 / 灵石王家与乔家大院",
    "climateZone": "寒冷干旱 · 黄土高原昼夜大温差区",
    "lat": 37.2,
    "lng": 112.18,
    "winterNoonSolarDeg": 29.36,
    "summerNoonSolarDeg": 76.24,
    "isJiangxi": false,
    "accentHex": "#C69755",
    "glbUrl": "/models/vernacular_shanxi_yaodong.glb",
    "physicsMode": "THERMAL_VAULT",
    "painPoint": "黄土高原年降水不足 450mm、木材奇缺，且冬夏与昼夜温差逾 30℃，风沙劲疾。",
    "architecturalSolution": "因地制宜以砖石砌筑三孔厚重筒拱“靠崖/独立式窑洞”，覆以近两米厚黄土保温层，其超高热惰性（D > 8.0）将盛夏酷热波延迟 8–10 小时衰减，实现零能耗“冬暖夏凉”；窑顶叠筑木构明楼远眺御敌，左右厢房全用“单坡硬山顶”向内院汇水，谓之“肥水不流外人田”。",
    "culturalStory": "晋商大院的厚重拱券与江右商帮万寿宫的轻巧穿斗南北辉映，生动诠释了中国工匠在缺木少雨之地“化土石为华堂”的营造智慧。",
    "keyMetrics": [
      {
        "label": "覆土砖拱墙顶厚",
        "value": "180 cm 蓄热体"
      },
      {
        "label": "围护热惰性指标",
        "value": "D = 8.20 极高"
      },
      {
        "label": "年均稀缺降水量",
        "value": "425 mm 内聚水"
      }
    ],
    "deconstructCode": "arch_siheyuan_chuihua"
  },
  {
    "landmarkCode": "cn_su_waterhouse",
    "scope": "CHINA",
    "sortOrder": 5,
    "name": "苏派 · 苏州临水曲桥敞厅轩馆",
    "schoolBadge": "苏派香山帮园林",
    "provinceOrCity": "江苏省",
    "locationDetail": "苏州平江路 / 拙政园与网师园水院",
    "climateZone": "温和湿润 · 太湖水网梅雨溽暑区",
    "lat": 31.3,
    "lng": 120.62,
    "winterNoonSolarDeg": 35.26,
    "summerNoonSolarDeg": 82.14,
    "isJiangxi": false,
    "accentHex": "#8FAEA8",
    "glbUrl": "/models/vernacular_suzhou_waterhouse.glb",
    "physicsMode": "WATER_PAVILION",
    "painPoint": "江南河网密布、地基潮软，梅雨季湿度逾 85% 闷热粘滞，宅基地狭促而渴求山水之趣。",
    "architecturalSolution": "香山帮匠人以扁作抬梁与空透穿斗架起四面可拆卸长窗的“临水敞厅”，盛夏卸窗通透，东南风掠过前池碧水蒸发降温后穿堂而过；翼角采用“嫩戗发戗”高高挑起，既引天光入深檐，又令绵绵梅雨顺势远抛；围墙辟冰裂、海棠漏窗与曲桥相映，化咫尺水院为万里烟波。",
    "culturalStory": "计成《园冶》“巧于因借，精在体宜”在此化为实体；苏派花窗与框景手法沿长江水路西传九江、景德镇，更直接启发本平台当代小户型居室的借景设计。",
    "keyMetrics": [
      {
        "label": "水面蒸发穿堂风",
        "value": "四面卸窗敞厅"
      },
      {
        "label": "空斗粉墙防潮层",
        "value": "24 cm 空气夹层"
      },
      {
        "label": "嫩戗发戗挑檐深",
        "value": "1.55 m 导雨采光"
      }
    ],
    "deconstructCode": "arch_pavilion_section"
  },
  {
    "landmarkCode": "cn_hui_residence",
    "scope": "CHINA",
    "sortOrder": 6,
    "name": "徽派 · 宏村粉墙五岳马头墙水院",
    "schoolBadge": "徽州三雕山居",
    "provinceOrCity": "安徽省",
    "locationDetail": "皖南黟县宏村 / 西递世界遗产聚落",
    "climateZone": "夏热冬冷 · 皖南群山峡谷多雨区",
    "lat": 29.99,
    "lng": 117.98,
    "winterNoonSolarDeg": 36.57,
    "summerNoonSolarDeg": 83.45,
    "isJiangxi": false,
    "accentHex": "#DCD5C7",
    "glbUrl": "/models/vernacular_huizhou_residence.glb",
    "physicsMode": "STACK_SKYWELL",
    "painPoint": "八山一水一分田，峡谷聚落密度极高、山风受阻，夏季湿热难当且火灾隐患严峻。",
    "architecturalSolution": "四周高筑白灰粉刷空斗封火墙，山墙随屋坡层层跌落成“五岳朝天”马头墙以遏制飞火；白粉墙面反射强烈日照辐射，内设深窄天井构成“四水归堂”——四面坡顶雨水悉数注入堂前明塘蓄水降温，热压拔风时刻抽排底层潮气。",
    "culturalStory": "古徽州与江西婺源（旧属徽州，今属江西上饶）、景德镇浮梁山水相连，徽派“粉墙黛瓦马头墙”与赣派“素砖红石望火墙”并称东南天井民居双璧。",
    "keyMetrics": [
      {
        "label": "四水归堂天井比",
        "value": "D/H = 0.45"
      },
      {
        "label": "五岳朝天封火墙",
        "value": "反射日照+阻火"
      },
      {
        "label": "皖南山区年降水",
        "value": "1660 mm"
      }
    ],
    "deconstructCode": "arch_huizhou_skywell"
  },
  {
    "landmarkCode": "cn_min_tulou",
    "scope": "CHINA",
    "sortOrder": 7,
    "name": "闽客 · 永定振成楼圆形生土巨堡",
    "schoolBadge": "闽西生土圆楼",
    "provinceOrCity": "福建省",
    "locationDetail": "龙岩永定湖坑 / 漳州南靖土楼群",
    "climateZone": "夏热冬暖 · 闽西山谷台风暴雨区",
    "lat": 24.72,
    "lng": 116.98,
    "winterNoonSolarDeg": 41.84,
    "summerNoonSolarDeg": 88.72,
    "isJiangxi": false,
    "accentHex": "#C98A55",
    "glbUrl": "/models/vernacular_fujian_tulou.glb",
    "physicsMode": "EARTHEN_RING",
    "painPoint": "闽西深山多台风暴雨、地震与外寇侵扰，需在有限山谷平地容纳数百族人安全聚居。",
    "architecturalSolution": "采用力学最抗震抗风的闭合正圆平面：外环以红壤掺杉木枝条（墙骨）夯筑高达四层、厚达 1.65 米的生土承重巨墙，出檐深逾两米护住土壁免受台风暴雨冲刷；内环架设四层穿斗木构通廊围合成向心大圆院，形成均匀无死角的环形风压场与家族公共剧场。",
    "culturalStory": "与一山之隔的江西赣南方形“九井十八厅”围屋同源异流：闽西重“外圆向心环院”，赣南重“外方九井棋盘”，共同谱写客家迁徙史上的双子星建筑史诗。",
    "keyMetrics": [
      {
        "label": "生土夯筑外墙厚",
        "value": "165 cm 掺木骨"
      },
      {
        "label": "防台风巨幅挑檐",
        "value": "2.05 m 护土壁"
      },
      {
        "label": "向心四层穿斗廊",
        "value": "360° 抗震环院"
      }
    ],
    "deconstructCode": "arch_hakka_weiwu"
  },
  {
    "landmarkCode": "cn_lingnan_wokhouse",
    "scope": "CHINA",
    "sortOrder": 8,
    "name": "岭南 · 广州西关冷巷镬耳山墙大屋",
    "schoolBadge": "广府梳式冷巷",
    "provinceOrCity": "广东省",
    "locationDetail": "广州荔湾西关 / 佛山禅城历史街区",
    "climateZone": "夏热冬暖 · 珠三角长夏湿热台风区",
    "lat": 23.13,
    "lng": 113.26,
    "winterNoonSolarDeg": 43.43,
    "summerNoonSolarDeg": 89.69,
    "isJiangxi": false,
    "accentHex": "#5E9E8B",
    "glbUrl": "/models/vernacular_lingnan_wokhouse.glb",
    "physicsMode": "VENTURI_ALLEY",
    "painPoint": "地处北回归线长夏无冬，长达七个月高温高湿伴随强台风骤雨与刺眼亚热带眩光。",
    "architecturalSolution": "山墙高筑圆弧官帽状“镬耳封火墙”导引高空微风入庭；建筑一侧贯通幽深遮阴的“青云冷巷”，触发流体力学伯努利狭管效应——风入窄巷流速骤增、气压降低，强力抽吸各厅暑气（实测降温 3–5℃）；正门设防盗通风“趟栊门”，窗嵌五彩套色“满洲窗”柔化烈日眩光。",
    "culturalStory": "自唐张九龄开凿大庾岭梅关古道，江西赣州与广东珠三角商贸匠艺往来不绝，广作满洲琉璃与铁梨硬木工艺沿赣粤走廊北上，深刻影响了江南与江右近代民居。",
    "keyMetrics": [
      {
        "label": "青云冷巷狭管风",
        "value": "实测降温 3~5℃"
      },
      {
        "label": "花岗麻石防潮脚",
        "value": "高勒脚御内涝"
      },
      {
        "label": "冬夏温和年温差",
        "value": "仅 15.2℃ 长夏"
      }
    ],
    "deconstructCode": "arch_moon_gate_wall"
  },
  {
    "landmarkCode": "cn_chuan_stilthouse",
    "scope": "CHINA",
    "sortOrder": 9,
    "name": "川黔 · 穿斗青瓦悬挑干栏吊脚楼",
    "schoolBadge": "巴蜀山地干栏",
    "provinceOrCity": "四川省",
    "locationDetail": "川西林盘 / 重庆黔东南山地临溪聚落",
    "climateZone": "温和潮湿 · 巴蜀盆周陡坡多雾静风区",
    "lat": 30.65,
    "lng": 104.06,
    "winterNoonSolarDeg": 35.91,
    "summerNoonSolarDeg": 82.79,
    "isJiangxi": false,
    "accentHex": "#7BA37E",
    "glbUrl": "/models/vernacular_sichuan_stilthouse.glb",
    "physicsMode": "CHUANDOU_POROUS",
    "painPoint": "崇山峻岭平地寸金，溪谷瘴气蛇虫滋生、常年阴雨潮湿，且地处静风区极难散热排湿。",
    "architecturalSolution": "彻底放弃平地开挖与厚重砖墙，顺应陡坡以纤细轻韧的杉木立柱直接落地，架起底层完全架空的“干栏吊脚楼”——下层通风防洪、隔绝地气蛇虫；上层采用穿枋贯柱的“穿斗式木构”外挑美人靠走马廊，薄竹编夹泥白墙与青瓦大挑檐轻盈透气，地震时柔韧消能而不倒。",
    "culturalStory": "两湖两广与江西移民“湖广填四川”与“江西填湖广”的历史浪潮中，穿斗木构技艺在整个长江中上游山地开花结果，成为顺应自然地形的生态典范。",
    "keyMetrics": [
      {
        "label": "底层架空吊脚高",
        "value": "2.2 m 绝潮防洪"
      },
      {
        "label": "轻量化穿斗竹泥墙",
        "value": "仅 12 cm 透气"
      },
      {
        "label": "山地坡度适应力",
        "value": "零大开挖顺坡筑"
      }
    ],
    "deconstructCode": "arch_pavilion_section"
  },
  {
    "landmarkCode": "cn_minnan_redbrick",
    "scope": "CHINA",
    "sortOrder": 10,
    "name": "闽南 · 泉州“皇宫起”红砖燕尾脊古厝",
    "schoolBadge": "闽南海洋红砖厝",
    "provinceOrCity": "福建省",
    "locationDetail": "泉州鲤城 / 晋江五店市 / 漳州蔡氏古民居",
    "climateZone": "夏热冬暖 · 东南沿海强台风盐雾区",
    "lat": 24.87,
    "lng": 118.67,
    "winterNoonSolarDeg": 41.69,
    "summerNoonSolarDeg": 88.57,
    "isJiangxi": false,
    "accentHex": "#C84B36",
    "glbUrl": "/models/vernacular_minnan_redbrick.glb",
    "physicsMode": "VENTURI_ALLEY",
    "painPoint": "面朝台湾海峡强台风与高盐海雾侵蚀频仍，夏秋湿热暴晒，普通白灰粉墙极易剥落霉变。",
    "architecturalSolution": "以高温烧结、致密抗盐碱的胭脂红砖与泉州花岗白石砌筑“出砖入石”镜面厚墙，百年海风吹袭愈发鲜亮；正门内退辟“凹寿”门厅聚风遮阳，三间张配左右“双护龙”形成纵深导风冷巷；正脊两端高高翘起双叉“燕尾脊”并以嵌瓷灰塑压脊抗御十二级台风。",
    "culturalStory": "海上丝绸之路起点泉州将中原官式“皇宫起”大厝与海洋红砖美学完美熔铸，其燕尾飞脊跨海东传台湾与南洋华人聚落，成为闽台同根的鲜明建筑图腾。",
    "keyMetrics": [
      {
        "label": "抗盐雾墙体工艺",
        "value": "红砖镜面+出砖入石"
      },
      {
        "label": "防台风屋脊形制",
        "value": "双叉燕尾脊嵌瓷压顶"
      },
      {
        "label": "门厅纳凉构造",
        "value": "凹寿门廊聚风遮阳"
      }
    ],
    "deconstructCode": "arch_pavilion_section"
  },
  {
    "landmarkCode": "cn_yunnan_bai",
    "scope": "CHINA",
    "sortOrder": 11,
    "name": "滇西 · 大理白族“三坊一照壁”水墨院落",
    "schoolBadge": "苍洱白族彩绘院",
    "provinceOrCity": "云南省",
    "locationDetail": "大理喜洲古镇严家大院 / 双廊周城白族村落",
    "climateZone": "高原温和 · 苍山强西风与高紫外线区",
    "lat": 25.84,
    "lng": 100.13,
    "winterNoonSolarDeg": 40.72,
    "summerNoonSolarDeg": 87.6,
    "isJiangxi": false,
    "accentHex": "#9AB8C8",
    "glbUrl": "/models/vernacular_yunnan_bai.glb",
    "physicsMode": "SOLAR_COURTYARD",
    "painPoint": "海拔两千米高原紫外线极强，且苍山峡谷终年盛行强劲西风（“下关风”），冬季清晨寒凉。",
    "architecturalSolution": "坐西朝东背靠苍山以厚实后墙挡住凛冽西风；主房与南北两耳坊围成三面楼居（“三坊”），正东面不建高房而立一座雪白高耸的三滴水“一照壁”——每日午后斜阳射向东照壁，洁白石灰墙面如巨型反光板将柔和漫射暖光均匀反射回正房满堂！",
    "culturalStory": "白族工匠善治水墨青花壁画、苍山点苍石镶嵌与精巧木雕格子门，将中原合院礼制与高原风向光学推演结合得妙到毫巅。",
    "keyMetrics": [
      {
        "label": "高原光学黑科技",
        "value": "正东白照壁漫反射补光"
      },
      {
        "label": "御风朝向法则",
        "value": "背苍山挡西风坐西朝东"
      },
      {
        "label": "延伸合院格局",
        "value": "三坊一照壁·四合五天井"
      }
    ],
    "deconstructCode": "arch_moon_gate_wall"
  },
  {
    "landmarkCode": "cn_tibet_dzong",
    "scope": "CHINA",
    "sortOrder": 12,
    "name": "雪域 · 拉萨藏式梯形收分白墙红宫碉房",
    "schoolBadge": "青藏高原石木宗堡",
    "provinceOrCity": "西藏自治区",
    "locationDetail": "拉萨河谷八廓街古院 / 江孜山南藏式庄园宗堡",
    "climateZone": "高寒缺氧 · 强日照昼夜悬殊干冷区",
    "lat": 29.65,
    "lng": 91.13,
    "winterNoonSolarDeg": 36.91,
    "summerNoonSolarDeg": 83.79,
    "isJiangxi": false,
    "accentHex": "#B83A32",
    "glbUrl": "/models/vernacular_tibet_dzong.glb",
    "physicsMode": "THERMAL_VAULT",
    "painPoint": "海拔 3650 米高寒严冬漫长、昼夜温差近 20℃、木材匮乏，唯独全年日照高达 3000 小时（日光城）。",
    "architecturalSolution": "就地取材以花岗片石砌筑下厚（逾 1 米）上薄、外墙内倾收分的梯形“碉房”承重巨墙，抗震稳固且蓄热极强；南向辟大窗并外涂吸热黑色牛毛框边（“黑框蓄暖”），北墙仅留极小气孔；平屋顶夯打致密“阿嘎土”，女儿墙压一圈绛红“白玛草”既减轻顶层荷载又防冻酥裂。",
    "culturalStory": "白石下墙、绛红白玛草腰带与汉藏合璧的鎏金铜瓦歇山金顶在雪域蓝天下壮丽夺目，见证自唐文成公主入藏以来汉藏匠艺的千年共鸣。",
    "keyMetrics": [
      {
        "label": "梯形石墙底厚",
        "value": "100~140 cm 蓄热抗震"
      },
      {
        "label": "黑框梯形南窗",
        "value": "黑色吸热框截获高原阳光"
      },
      {
        "label": "女儿墙轻质奇材",
        "value": "柽柳枝染红“白玛草”"
      }
    ],
    "deconstructCode": "arch_tang_dougong"
  },
  {
    "landmarkCode": "cn_dunhuang_cliff",
    "scope": "CHINA",
    "sortOrder": 13,
    "name": "丝路 · 敦煌莫高窟依崖多檐木构飞阁",
    "schoolBadge": "河西丝路石窟崖阁",
    "provinceOrCity": "甘肃省",
    "locationDetail": "敦煌鸣沙山东麓莫高窟九层楼（第 96 窟北大像）",
    "climateZone": "极旱荒漠 · 戈壁风沙酷暑严寒区",
    "lat": 40.04,
    "lng": 94.8,
    "winterNoonSolarDeg": 26.52,
    "summerNoonSolarDeg": 73.4,
    "isJiangxi": false,
    "accentHex": "#C89B62",
    "glbUrl": "/models/vernacular_dunhuang_cliff.glb",
    "physicsMode": "THERMAL_VAULT",
    "painPoint": "年均降水不足 40mm 而蒸发量高达 2400mm，戈壁狂风飞沙走石，砾岩断崖内三十米泥塑大佛亟需遮护。",
    "architecturalSolution": "依傍鸣沙山垂直砾岩断崖凿石插梁，由下至上层层垒起依山附崖的多重朱红木构飞檐楼阁（“崖阁”）：深厚岩体提供恒温恒湿热质量，外部多层挑檐严密阻隔戈壁流沙与刺眼直射光，并通过每层明窗将柔和散射光分级导入幽深石窟佛面。",
    "culturalStory": "敦煌壁画中保存了自北魏、隋唐至五代宋初数百座珍贵古建图像，正是当年梁思成按图索骥寻获五台山佛光寺唐代木构的“藏宝图”！",
    "keyMetrics": [
      {
        "label": "年均荒漠降水量",
        "value": "仅 39 mm 极旱区"
      },
      {
        "label": "崖体热工协同",
        "value": "恒温砾岩窟+外挂多檐木阁"
      },
      {
        "label": "古建史学价值",
        "value": "唐宋建筑壁画活字典"
      }
    ],
    "deconstructCode": "arch_tang_dougong"
  },
  {
    "landmarkCode": "cn_shandong_seaweed",
    "scope": "CHINA",
    "sortOrder": 14,
    "name": "胶东 · 荣成虎皮石墙高脊海草房渔院",
    "schoolBadge": "胶东半岛海洋生态宅",
    "provinceOrCity": "山东省",
    "locationDetail": "威海荣成宁津东楮岛 / 烟台长岛百年海草渔村",
    "climateZone": "寒冷季风 · 黄渤海强海风冻融区",
    "lat": 37.16,
    "lng": 122.42,
    "winterNoonSolarDeg": 29.4,
    "summerNoonSolarDeg": 76.28,
    "isJiangxi": false,
    "accentHex": "#7E8C82",
    "glbUrl": "/models/vernacular_shandong_seaweed.glb",
    "physicsMode": "THERMAL_VAULT",
    "painPoint": "三面临海冬季西北寒潮裹挟暴雪呼啸，夏季海雾潮湿含盐，普通瓦片极易被狂风掀翻或冻裂。",
    "architecturalSolution": "外墙用乱石错缝砌成厚重防风的“虎皮石墙”；屋顶以 50°–60° 超陡坡木椽作骨，层层苫盖生长于浅海、富含胶质与卤盐的野生大叶海藻（“海草”），厚度逾一米并罩渔网防风——松软多孔的海草层热阻极高且天然阻燃、防虫抗腐，历经百年海风严霜而冬暖夏凉。",
    "culturalStory": "与南方干栏竹楼、西北黄土窑洞并称为中国民间“零碳原生态建筑”三大绝唱，尽显先民取之沧海、顺天应时的朴素生态智慧。",
    "keyMetrics": [
      {
        "label": "海草苫顶厚度",
        "value": "100+ cm 多孔保温层"
      },
      {
        "label": "排雪抗风屋坡",
        "value": "60° 高耸饱满圆脊"
      },
      {
        "label": "天然海洋特性",
        "value": "含卤盐阻燃防虫百年不腐"
      }
    ],
    "deconstructCode": "arch_siheyuan_chuihua"
  },
  {
    "landmarkCode": "cn_jingdezhen_kiln",
    "scope": "CHINA",
    "sortOrder": 15,
    "name": "瓷都 · 景德镇御窑双曲红砖拱与匣钵里弄",
    "schoolBadge": "◆ 江右窑作营造C位",
    "provinceOrCity": "江西省",
    "locationDetail": "景德镇珠山御窑厂 / 浮梁瑶里与彭家弄窑坊群",
    "climateZone": "夏热冬冷 · 昌江河谷千年窑火散热区",
    "lat": 29.29,
    "lng": 117.21,
    "winterNoonSolarDeg": 37.27,
    "summerNoonSolarDeg": 84.15,
    "isJiangxi": true,
    "accentHex": "#B84A35",
    "glbUrl": "/models/monument_modern_jingdezhen_vault.glb",
    "physicsMode": "STACK_SKYWELL",
    "painPoint": "全城数百座柴窑昼夜 1300℃ 高温焙烧，夏季叠加鄱阳湖盆地酷暑，排热、防火与瓷坯恒湿阴干成为生存命脉。",
    "architecturalSolution": "传统匠户独创以淘汰的多孔耐火黏土“匣钵”与老窑砖垒砌隔热防火山墙，辟垂直于昌江的狭长“冷风里弄”抽吸江面凉风；当代御窑博物馆更承袭柴窑“无模数挛窑双曲砖拱”绝技，以再生老窑砖筑起贯通水院的呼吸式拱廊。",
    "culturalStory": "从宋真宗赐名景德镇至当代世界建筑大奖，江西瓷都将“火与土”的热工智慧发挥到极致，与抚州赣派、赣南围屋共筑江右营造三足鼎立之势。",
    "keyMetrics": [
      {
        "label": "瓷都再生墙材",
        "value": "1300℃ 耐火废匣钵+老窑砖"
      },
      {
        "label": "标志拱壳原型",
        "value": "景德镇蛋形柴窑“挛窑”"
      },
      {
        "label": "街巷微气候",
        "value": "垂直昌江引风散热里弄"
      }
    ],
    "deconstructCode": "arch_ganpai_skywell"
  },
  {
    "landmarkCode": "jx_nanchang_tengwang",
    "scope": "JIANGXI",
    "sortOrder": 1,
    "name": "南昌 · 宋画复原滕王阁凌江楼阁",
    "schoolBadge": "豫章首府 · 江南名楼",
    "provinceOrCity": "南昌市",
    "locationDetail": "南昌市东湖区赣江与抚河交汇章江门畔",
    "climateZone": "鄱阳湖平原 · 赣抚水口季风区",
    "lat": 28.68,
    "lng": 115.89,
    "winterNoonSolarDeg": 37.88,
    "summerNoonSolarDeg": 84.76,
    "isJiangxi": true,
    "accentHex": "#C85A48",
    "glbUrl": "/models/monument_song_tengwang.glb",
    "physicsMode": "WATER_PAVILION",
    "painPoint": "地处赣江入鄱阳湖冲积平原，夏季江风浩荡而汛期洪峰高涨，需兼具城防镇水与登临远眺之功。",
    "architecturalSolution": "下筑十二米朱砂红石包砖城垣崇台直抵江岸以镇洪澜，上起“明三暗七”宋式材分木构飞阁；十字歇山重檐四面出抱厦与平坐回廊，迎纳赣江浩淼水风，将“落霞与孤鹜齐飞，秋水共长天一色”凝固为三维木构杰作。",
    "culturalStory": "始建于唐永徽四年（653），历代二十九次重修而不绝；梁思成先生曾据宋人《滕王阁图》亲绘复原草图，奉其为中国古代十字歇山大型楼阁之最高范本。",
    "keyMetrics": [
      {
        "label": "城垣崇台御洪高",
        "value": "12 m 临江台城"
      },
      {
        "label": "楼阁空间层次",
        "value": "明三暗七平坐"
      },
      {
        "label": "屋顶法式冠冕",
        "value": "宋式十字歇山"
      }
    ],
    "deconstructCode": "arch_pavilion_section"
  },
  {
    "landmarkCode": "jx_jiujiang_bailudong",
    "scope": "JIANGXI",
    "sortOrder": 2,
    "name": "九江 · 庐山白鹿洞书院与永修样式雷桑梓",
    "schoolBadge": "天下书院之首 · 样式雷故里",
    "provinceOrCity": "九江市",
    "locationDetail": "九江庐山五老峰下白鹿洞 & 永修县梅棠镇雷氏祖居",
    "climateZone": "匡庐山谷 · 溪涧云雾清凉微气候",
    "lat": 29.52,
    "lng": 116.04,
    "winterNoonSolarDeg": 37.04,
    "summerNoonSolarDeg": 83.92,
    "isJiangxi": true,
    "accentHex": "#8FAEA8",
    "glbUrl": "/models/vernacular_bailudong_academy.glb",
    "physicsMode": "WATER_PAVILION",
    "painPoint": "庐山五老峰南麓山岚多雨、林深雾重，书院讲学既需防潮采光，更求涵养心性的山水清音。",
    "architecturalSolution": "书院枕山面溪（贯道溪），五组院落沿溪谷东西一字舒展而非封闭高墙；前立石构棂星门与泮桥引山泉绕阶，礼圣殿与明伦堂采用疏朗穿斗抬梁混合敞轩，引匡庐林间清风穿堂拂卷，松影溪声皆成讲席清景。",
    "culturalStory": "九江一府双绝：北有朱熹钦定《白鹿洞书院揭示》之理学圣地，南有永修县雷发达（1619—1693）开创的清代皇家“样式雷”世家——八代掌案执掌故宫、圆明园、天坛设计，其独步世界的立体可拆解“烫样”技艺正发轫于此江右匠乡！",
    "keyMetrics": [
      {
        "label": "书院格局形制",
        "value": "枕山临溪五进院"
      },
      {
        "label": "皇家营造巨匠",
        "value": "永修八代样式雷"
      },
      {
        "label": "核心数字遗产",
        "value": "百一比例揭顶烫样"
      }
    ],
    "deconstructCode": "arch_moon_gate_wall"
  },
  {
    "landmarkCode": "jx_fuzhou_liukeng",
    "scope": "JIANGXI",
    "sortOrder": 3,
    "name": "抚州 · 流坑千古第一村赣派红石大宅",
    "schoolBadge": "临川才子乡 · 赣派母体",
    "provinceOrCity": "抚州市",
    "locationDetail": "抚州乐安牛田镇流坑村（乌江三面环抱）",
    "climateZone": "抚河盆地 · 酷暑梅雨拔风示范区",
    "lat": 27.98,
    "lng": 116.36,
    "winterNoonSolarDeg": 38.58,
    "summerNoonSolarDeg": 85.46,
    "isJiangxi": true,
    "accentHex": "#C85A48",
    "glbUrl": "/models/vernacular_ganpai_compound.glb",
    "physicsMode": "STACK_SKYWELL",
    "painPoint": "抚河中游盆地盛夏极端高温，董氏宗族数百栋古宅高密度毗连，防火、排洪与通风缺一不可。",
    "architecturalSolution": "全村规划“七横一纵”梳式街巷直通乌江迎纳江风，内掘龙湖串联全村暗沟排洪；单栋大宅高筑阶梯素砖望火墙，门框柱础皆采临川丹霞红砂石，三进窄天井配合敞口上堂与圆硕桐油冬瓜梁，不靠寸缕电力而堂内清凉如秋。",
    "culturalStory": "临川自古文风鼎盛（王安石、曾巩、汤显祖故里），流坑古村现存明清赣派建筑 260 余处，徐霞客曾赞叹“其宏丽为江右冠”，是赣派民居当之无愧的活态博物馆。",
    "keyMetrics": [
      {
        "label": "梳式理水街巷",
        "value": "七横一纵通乌江"
      },
      {
        "label": "标志地域石材",
        "value": "临川丹霞红砂石"
      },
      {
        "label": "明清古建遗存",
        "value": "260+ 栋活态群落"
      }
    ],
    "deconstructCode": "arch_ganpai_skywell"
  },
  {
    "landmarkCode": "jx_ganzhou_guanxi",
    "scope": "JIANGXI",
    "sortOrder": 4,
    "name": "赣州 · 龙南关西新围九井十八厅城堡",
    "schoolBadge": "虔州客家 · 方形围屋之王",
    "provinceOrCity": "赣州市",
    "locationDetail": "赣州市龙南关西镇（全国重点文物保护单位）",
    "climateZone": "赣南丘陵 · 亚热带聚族防御微气候",
    "lat": 25.85,
    "lng": 114.94,
    "winterNoonSolarDeg": 40.71,
    "summerNoonSolarDeg": 87.59,
    "isJiangxi": true,
    "accentHex": "#D4AE6A",
    "glbUrl": "/models/vernacular_hakka_weiwu_full.glb",
    "physicsMode": "NINE_WELLS_MATRIX",
    "painPoint": "赣粤湘三省交界山林险阻，百口之家同居一堡，必须在铜墙铁壁之内解决采光、通风、汲水与礼祭。",
    "architecturalSolution": "平面呈严整巨幅正方形（边长近 90 米），外筑 1.35 米厚三合土包砖铁壁与四角高耸炮楼；内部分设东、中、西三路，以 3×3 九口采光天井串联十八座厅堂，形成全天候微气压对流风网，地下排污与消防水渠直通围外溪流。",
    "culturalStory": "赣州（古称虔州）既是宋城福寿沟地下水利奇迹所在地，更拥有龙南、全南、定南近 400 座方形客家围屋，被联合国教科文组织专家盛赞为“东方的古罗马城堡”。",
    "keyMetrics": [
      {
        "label": "方形巨堡边长",
        "value": "约 88×88 m 宏制"
      },
      {
        "label": "通风采光核心",
        "value": "九井十八厅矩阵"
      },
      {
        "label": "赣南现存围屋群",
        "value": "370+ 座世界遗产级"
      }
    ],
    "deconstructCode": "arch_hakka_weiwu"
  },
  {
    "landmarkCode": "jx_shangrao_wuyuan",
    "scope": "JIANGXI",
    "sortOrder": 5,
    "name": "上饶 · 婺源徽饶古道粉墙四水归堂山居",
    "schoolBadge": "赣东北 · 徽赣交融谱系",
    "provinceOrCity": "上饶市",
    "locationDetail": "上饶婺源篁岭 / 思溪延村 / 铅山河口古镇",
    "climateZone": "赣皖怀玉山脉 · 峡谷云雾多雨区",
    "lat": 28.44,
    "lng": 117.97,
    "winterNoonSolarDeg": 38.12,
    "summerNoonSolarDeg": 85,
    "isJiangxi": true,
    "accentHex": "#DCD5C7",
    "glbUrl": "/models/vernacular_huizhou_residence.glb",
    "physicsMode": "STACK_SKYWELL",
    "painPoint": "怀玉与黄山余脉溪谷狭窄、春雨绵延不绝，山地坡度大而晒秋储粮空间极度受限。",
    "architecturalSolution": "融合徽派粉墙马头墙与赣东北穿斗楼居：白墙黛瓦反射山谷烈日，深井“四水归堂”聚水纳财、拔风除湿，屋顶阁楼外挑杉木晒架（篁岭晒秋），门罩砖雕、梁枋木雕与漏窗石雕精妙绝伦。",
    "culturalStory": "婺源朱熹故里自古为徽饶古道咽喉，兼具徽州儒商之雅致与江右山居之灵秀，见证了赣皖两省一衣带水的建筑血脉交融。",
    "keyMetrics": [
      {
        "label": "山居垂直利用",
        "value": "底层堂屋+挑楼晒架"
      },
      {
        "label": "水院微气候",
        "value": "四水归堂明塘蓄冷"
      },
      {
        "label": "赣皖匠艺结晶",
        "value": "砖木石徽赣三雕"
      }
    ],
    "deconstructCode": "arch_huizhou_skywell"
  },
  {
    "landmarkCode": "jx_jingdezhen_kiln",
    "scope": "JIANGXI",
    "sortOrder": 6,
    "name": "景德镇 · 浮梁昌江窑房里弄与红石商宅",
    "schoolBadge": "千年瓷都 · 窑作营造",
    "provinceOrCity": "景德镇市",
    "locationDetail": "景德镇御窑厂彭家弄 / 浮梁古县衙与瑶里古镇",
    "climateZone": "昌江河谷 · 窑火散热与梅雨通风区",
    "lat": 29.29,
    "lng": 117.21,
    "winterNoonSolarDeg": 37.27,
    "summerNoonSolarDeg": 84.15,
    "isJiangxi": true,
    "accentHex": "#6F98A8",
    "glbUrl": "/models/vernacular_ganpai_compound.glb",
    "physicsMode": "STACK_SKYWELL",
    "painPoint": "千年窑火昼夜逾 1300℃ 炙烤，工坊与匠户民居紧邻昌江码头，亟需高效排解窑区余热并防火防潮。",
    "architecturalSolution": "民居沿昌江垂直方向辟狭长“窑砖里弄”（以废弃匣钵与老窑砖砌墙，多孔隔热且耐火绝佳），院内设赣北高瘦天井加速热压排风，正堂施宽大敞轩便于坯架阴干与瓷商议事。",
    "culturalStory": "“匠从八方来，器成天下走”，景德镇将制瓷热工智慧反哺民居营造——匣钵墙与老窑砖的循环再生，更成为王澍与当代建筑师竞相致敬的东方可持续营造样本。",
    "keyMetrics": [
      {
        "label": "瓷都独创墙材",
        "value": "多孔废匣钵+老窑砖"
      },
      {
        "label": "街巷通风肌理",
        "value": "垂直昌江引风里弄"
      },
      {
        "label": "天井核心职能",
        "value": "拔风散热+阴干瓷坯"
      }
    ],
    "deconstructCode": "arch_ganpai_skywell"
  },
  {
    "landmarkCode": "jx_jian_meibei",
    "scope": "JIANGXI",
    "sortOrder": 7,
    "name": "吉安 · 庐陵渼陂古村永慕堂红石鳌鱼脊宗祠",
    "schoolBadge": "文章节义之邦 · 庐陵宗祠",
    "provinceOrCity": "吉安市",
    "locationDetail": "吉安青原区文陂镇渼陂古村 / 白鹭洲书院",
    "climateZone": "吉泰盆地 · 赣江中游酷暑雷雨区",
    "lat": 27.11,
    "lng": 114.99,
    "winterNoonSolarDeg": 39.45,
    "summerNoonSolarDeg": 86.33,
    "isJiangxi": true,
    "accentHex": "#C85A48",
    "glbUrl": "/models/vernacular_jian_ancestral.glb",
    "physicsMode": "STACK_SKYWELL",
    "painPoint": "吉泰盆地三面环山夏季酷热聚温，赣江支流富水汛期湍急，千人大族聚居亟需恢弘通风之礼祭核心。",
    "architecturalSolution": "祠前开挖半月形“泮池”蓄洪降温，正门高筑气势如虹的三间四柱牌楼式丹霞红石门楼，屋脊两端昂首高翘“鳌鱼吞脊”避火镇水；堂内立数十根合抱红石梭柱与巨硕杉木抬梁，前后宽深天井贯通穿堂江风，盛夏千人议事而凉爽通透。",
    "culturalStory": "“一门三进士，隔河两宰相”——吉安（古庐陵，欧阳修、文天祥、杨万里故里）拥有渼陂、钓源、燕坊等庞大赣派祠堂群，将江右宗族礼乐推向巅峰。",
    "keyMetrics": [
      {
        "label": "庐陵标志屋脊",
        "value": "高翘鎏金鳌鱼吞脊"
      },
      {
        "label": "理水防灾前庭",
        "value": "半月泮池蓄水降温"
      },
      {
        "label": "古村祠堂密度",
        "value": "渼陂现存 367 栋明清古建"
      }
    ],
    "deconstructCode": "arch_ganpai_skywell"
  },
  {
    "landmarkCode": "jx_yingtan_tianshi",
    "scope": "JIANGXI",
    "sortOrder": 8,
    "name": "鹰潭 · 龙虎山嗣汉天师府丹漆皇家道宫",
    "schoolBadge": "丹霞仙境 · 江南道教祖庭",
    "provinceOrCity": "鹰潭市",
    "locationDetail": "鹰潭贵溪上清古镇（面临泸溪河、背倚龙虎丹霞山）",
    "climateZone": "信江丹霞河谷 · 湿润山风微气候",
    "lat": 28.24,
    "lng": 117.03,
    "winterNoonSolarDeg": 38.32,
    "summerNoonSolarDeg": 85.2,
    "isJiangxi": true,
    "accentHex": "#B2352B",
    "glbUrl": "/models/vernacular_yingtan_tianshi.glb",
    "physicsMode": "SOLAR_COURTYARD",
    "painPoint": "地处武夷山北麓丹霞溪谷，春夏多雨湿润，作为敕建天师王府须兼顾北方皇家官式威仪与江南防潮通风。",
    "architecturalSolution": "依“前朝后寝、八卦九宫”格局沿泸溪河北岸铺展，高筑朱红宫墙御湿防涝，中庭以花岗白石精铺大型太极八卦丹墀排泄山雨，主殿采用江南罕见的官式抬梁大木配翠绿琉璃剪边歇山顶，院植千年古樟遮阴驱虫、涵养清气。",
    "culturalStory": "鹰潭龙虎山为中国道教发源地，天师府自明太祖敕建以来融合京师王府丹楹绿瓦与江右天井回廊，是江西境内极具辨识度的官式宗教府第建筑群。",
    "keyMetrics": [
      {
        "label": "院落空间哲理",
        "value": "九宫八卦丹墀中轴制"
      },
      {
        "label": "官民融合形制",
        "value": "皇家朱墙绿瓦+江右回廊"
      },
      {
        "label": "生态微气候",
        "value": "背丹霞山·面泸溪水·植古樟"
      }
    ],
    "deconstructCode": "arch_siheyuan_chuihua"
  },
  {
    "landmarkCode": "jx_yichun_qiaolou",
    "scope": "JIANGXI",
    "sortOrder": 9,
    "name": "宜春 · 唐代袁州谯楼（中国现存最古测时天文台城）",
    "schoolBadge": "唐韩愈遗泽 · 千年测时谯楼",
    "provinceOrCity": "宜春市",
    "locationDetail": "宜春袁州区鼓楼路（唐元和十四年 · 819 年始建）",
    "climateZone": "赣西丘陵 · 秀江河谷温润季风区",
    "lat": 27.8,
    "lng": 114.39,
    "winterNoonSolarDeg": 38.76,
    "summerNoonSolarDeg": 85.64,
    "isJiangxi": true,
    "accentHex": "#C69755",
    "glbUrl": "/models/monument_mingqing_belltower.glb",
    "physicsMode": "SOLAR_COURTYARD",
    "painPoint": "古代州城街巷稠密木屋林立，观测天象授时、铜壶滴漏恒温防冻与全城火警瞭望均依赖高耸稳固的中心台楼。",
    "architecturalSolution": "利用天然红砂岩高阜包砌青砖巨台，下辟拱券门洞贯通南北街市，上建重檐歇山过街木楼；厚重砖石台心设恒温暗室安置“夜天池日天池”四级铜壶滴漏与浑天仪，顶层四面敞窗登高望远，集观象、授时、报更、镇城四职于一身。",
    "culturalStory": "唐元和十四年大文豪韩愈任袁州刺史时亲倡修筑，历经宋明重修延续一千二百年，是中国现存最早集测时、候气、司辰于一体的地方科学建筑瑰宝！",
    "keyMetrics": [
      {
        "label": "始建历史纪年",
        "value": "唐元和十四年（819）"
      },
      {
        "label": "科技建筑定位",
        "value": "中国现存最古地方天文谯楼"
      },
      {
        "label": "核心报时仪器",
        "value": "四级恒温铜壶滴漏与铁鼓"
      }
    ],
    "deconstructCode": "arch_siheyuan_chuihua"
  },
  {
    "landmarkCode": "jx_pingxiang_anyuan",
    "scope": "JIANGXI",
    "sortOrder": 10,
    "name": "萍乡 · 安源张家大屋“十井二十四厅”防御庄园",
    "schoolBadge": "湘赣门户 · 十井庄园",
    "provinceOrCity": "萍乡市",
    "locationDetail": "萍乡安源镇张家湾 / 莲花县棋盘山客家赣派交融区",
    "climateZone": "罗霄山脉北段 · 湘赣山地多雨湿润区",
    "lat": 27.62,
    "lng": 113.85,
    "winterNoonSolarDeg": 38.94,
    "summerNoonSolarDeg": 85.82,
    "isJiangxi": true,
    "accentHex": "#6F98A8",
    "glbUrl": "/models/vernacular_hakka_weiwu_full.glb",
    "physicsMode": "NINE_WELLS_MATRIX",
    "painPoint": "扼守湘赣两省咽喉崇山峻岭，山雨绵密、林湿雾重，大家族合居既需严密防卫又忌深宅阴湿。",
    "architecturalSolution": "融合赣派高耸封火墙、客家多井矩阵与湘东穿斗木构：外围筑双层青砖防御高墙与转角望楼，内辟十口大小错落的红石采光天井串联二十四座厅堂（“十井二十四厅”），井底暗渠彼此连通直排山溪，确保百间大屋雨停地干、八面来风。",
    "culturalStory": "萍乡地处吴楚咽喉，既是近代安源工业遗产重镇，其乡土大屋更生动展现了赣派天井民居向西与湖湘建筑、向南与客家围屋交汇演进的地域过渡谱系。",
    "keyMetrics": [
      {
        "label": "复合院落矩阵",
        "value": "十井二十四厅棋盘网"
      },
      {
        "label": "湘赣交融特征",
        "value": "赣派封火墙+客家转角望楼"
      },
      {
        "label": "地下排洪工程",
        "value": "十井贯通红石暗渠网"
      }
    ],
    "deconstructCode": "arch_hakka_weiwu"
  },
  {
    "landmarkCode": "jx_xinyu_wannian",
    "scope": "JIANGXI",
    "sortOrder": 11,
    "name": "新余 · 分宜明代十一孔万年石拱桥与介桥祠宅",
    "schoolBadge": "天工开物著书地 · 明代石拱巨桥",
    "provinceOrCity": "新余市",
    "locationDetail": "新余分宜县袁河古渡（明嘉靖三十五年 · 1556）& 介桥古村",
    "climateZone": "袁河平原 · 赣西水网洪泛季风区",
    "lat": 27.81,
    "lng": 114.93,
    "winterNoonSolarDeg": 38.75,
    "summerNoonSolarDeg": 85.63,
    "isJiangxi": true,
    "accentHex": "#8FAEA8",
    "glbUrl": "/models/vernacular_xinyu_bridge_clan.glb",
    "physicsMode": "WATER_PAVILION",
    "painPoint": "袁河春夏山洪暴涨水流湍急，木浮桥屡建屡毁，两岸村镇商旅亟需可抵御百年洪峰的永久跨江通衢。",
    "architecturalSolution": "采千钧花岗麻石横向并列砌筑十一孔连拱巨桥（全长 384 米），每座桥墩迎水面皆精雕锐利三角形“分水金刚尖”劈开激流巨木，墩上悬挑石兽镇水，桥心曾设凌波桥亭供行人避雨纳凉，与北岸介桥古村严氏明代宗祠隔水相望。",
    "culturalStory": "新余分宜正是明代宋应星任教谕并撰写世界科技百科全书《天工开物》之地！万年桥的力学分水尖与古村砖木技艺，恰是《天工开物》江右工匠精神的实体见证。",
    "keyMetrics": [
      {
        "label": "明代石桥宏制",
        "value": "十一孔花岗石连拱（384m）"
      },
      {
        "label": "抗洪流体构造",
        "value": "迎水菱形分水金刚尖"
      },
      {
        "label": "江右科技文脉",
        "value": "宋应星《天工开物》成书地"
      }
    ],
    "deconstructCode": "arch_pavilion_section"
  },
  {
    "landmarkCode": "jx_jiujiang_yangshilei",
    "scope": "JIANGXI",
    "sortOrder": 12,
    "name": "九江永修 · 清代皇家掌案“样式雷”梅棠祖居烫样馆",
    "schoolBadge": "◆ 世界记忆遗产 · 样式雷桑梓",
    "provinceOrCity": "九江市",
    "locationDetail": "九江永修县梅棠镇新庄村雷氏宗祠与祖居群",
    "climateZone": "鄱阳湖西岸 · 修河平原水乡区",
    "lat": 29.02,
    "lng": 115.81,
    "winterNoonSolarDeg": 37.54,
    "summerNoonSolarDeg": 84.42,
    "isJiangxi": true,
    "accentHex": "#E2B45A",
    "glbUrl": "/models/vernacular_ganpai_compound.glb",
    "physicsMode": "STACK_SKYWELL",
    "painPoint": "修河下游平原水汽氤氲、夏暑蒸腾，工匠世家世代研习大木作与纸木模型，对居室采光防潮与木作精度要求极苛。",
    "architecturalSolution": "采用标准赣北素砖黛瓦三进天井堂屋，天井宽窄合度引入柔和北向天光以利精细绘算图档；堂内梁枋榫卯严丝合缝，一梁一柱皆是雷氏子弟北上京师执掌清廷工部样式房前的启蒙实训场。",
    "culturalStory": "自康熙二十二年雷发达（1619—1693）应募入京修缮太和殿起，永修雷氏八代掌管皇家设计两百年，留下两万件《样式雷图档》与可揭顶拆解的“立体烫样”——这正是《栖居华章》三维解构与微缩筑岛的直系文化母体！",
    "keyMetrics": [
      {
        "label": "世界遗产名录",
        "value": "UNESCO《世界记忆名录》"
      },
      {
        "label": "皇家掌案传承",
        "value": "永修雷氏一门八代两百年"
      },
      {
        "label": "传世核心绝技",
        "value": "1:100 楠木宣纸揭顶烫样"
      }
    ],
    "deconstructCode": "arch_ganpai_skywell"
  }
]
