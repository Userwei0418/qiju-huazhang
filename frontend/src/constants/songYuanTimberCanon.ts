/**
 * 《中国现存宋元及以前木构古建筑权威双索引》× 明清样式雷江右传承语料库
 * 依据国家文物局重点文保定级档案、潘谷西《中国建筑史》（第七版）、陈明达古建体系、
 * 东南大学《唐宋辽金木构遗存谱系研究》及岭南/山西古建普查成果编制。
 */

export interface CanonTimberEntry {
  name: string
  location: string
  yearLabel: string
  highlight: string
  province: string
  glbUrl?: string
}

export interface PopUpModelOption {
  code: string
  shortName: string
  fullName: string
  yearLabel: string
  location: string
  structuralTag: string
  glbUrl: string
  roofSpec: string
  dougongSpec: string
  planSpec: string
}

export interface BookDynastySpread {
  id: string
  pageNo: string
  folioTitle: string
  bookmarkLabel: string
  watermark: string
  eraSpan: string
  survivingStat: string
  headline: string
  academicLaw: string
  canonQuote: string
  canonCite: string
  dougongRatioPct: number
  overhangMeters: number
  pitchPct: number
  accentHex: string
  models: PopUpModelOption[]
  catalogEntries: CanonTimberEntry[]
}

export interface ProvinceTimberCluster {
  province: string
  badge: string
  shareNote: string
  isCoreNorth: boolean
  erasSummary: { era: string; buildings: string }[]
}

export const SONG_YUAN_BOOK_SPREADS: BookDynastySpread[] = [
  {
    id: 'tang',
    pageNo: '第壹卷',
    folioTitle: '大唐木构 · 殿堂祖型',
    bookmarkLabel: '壹 · 唐构三绝',
    watermark: '唐',
    eraSpan: '公元 782 — 857 年',
    survivingStat: '全国现存原构大殿仅 3 座 · 尽在山西',
    headline: '斗拱雄大如翼 · 出檐四米凌空',
    academicLaw:
      '唐代木构全国现存殿堂仅存山西三绝：斗拱高度可逾柱高之半，柱头施批竹昂与偷心造华拱，出檐深远雄健、无繁琐雕饰，确立华夏木构殿堂原始范本。',
    canonQuote: '“斗拱雄大，出檐深远，柱高与铺作几成二比一，诚我国第一国宝也。”',
    canonCite: '梁思成《记五台山佛光寺建筑》· 潘谷西《中国建筑史》',
    dougongRatioPct: 50,
    overhangMeters: 3.96,
    pitchPct: 22,
    accentHex: '#9E2A22',
    models: [
      {
        code: 'tang_foguang',
        shortName: '佛光寺东大殿 (857)',
        fullName: '山西五台 · 佛光寺东大殿（唐大中十一年）',
        yearLabel: '857 年',
        location: '山西忻州五台县',
        structuralTag: '唐代官式最高标准 · 金箱斗底槽殿堂范本',
        glbUrl: '/models/monument_tang_foguang.glb',
        roofSpec: '七间单檐庑殿 · 平缓举折',
        dougongSpec: '七铺作双杪双下昂 · 批竹昂',
        planSpec: '面阔七间进深四间 · 金箱斗底槽',
      },
      {
        code: 'tang_nanchan',
        shortName: '南禅寺大殿 (782)',
        fullName: '山西五台 · 南禅寺大殿（唐建中三年 · 现存最古木构）',
        yearLabel: '782 年',
        location: '山西忻州五台县',
        structuralTag: '中国现存最古老原构木建筑 · 无内柱无补间铺作',
        glbUrl: '/models/monument_tang_nanchan.glb',
        roofSpec: '三间单檐歇山 · 唐式劲健鸱吻',
        dougongSpec: '五铺作双抄偷心造 · 无普拍枋',
        planSpec: '三间方殿十二檐柱 · 殿内彻上无柱',
      },
    ],
    catalogEntries: [
      {
        name: '南禅寺大殿',
        location: '山西忻州五台县',
        yearLabel: '唐建中三年 (782)',
        highlight: '中国现存最古老原构木建筑，极简唐风，五铺作双抄偷心造',
        province: '山西',
        glbUrl: '/models/monument_tang_nanchan.glb',
      },
      {
        name: '广仁王庙正殿',
        location: '山西运城芮城县',
        yearLabel: '唐大和五年 (831)',
        highlight: '现存唯一唐代道教木构孤例，五间单檐歇山，古朴劲健',
        province: '山西',
      },
      {
        name: '佛光寺东大殿',
        location: '山西忻州五台县',
        yearLabel: '唐大中十一年 (857)',
        highlight: '唐代官式殿堂最高标准范本，唐塑、唐画、唐书、唐构四绝合一',
        province: '山西',
        glbUrl: '/models/monument_tang_foguang.glb',
      },
    ],
  },
  {
    id: 'wudai',
    pageNo: '第贰卷',
    folioTitle: '五代遗珍 · 承唐启宋',
    bookmarkLabel: '贰 · 五代孤品',
    watermark: '五代',
    eraSpan: '公元 912 — 963 年',
    survivingStat: '全国现存原构仅 5 座 · 山西 4 座 / 福建 1 座',
    headline: '南北各存孤响 · 大佛样远播东瀛',
    academicLaw:
      '五代十国短短五十余载，恰处唐宋营造转型枢纽：北方平遥镇国寺、平顺龙门寺延续晚唐七铺作巨拱；南方福州华林寺以梭柱巨昂适应闽地台风梅雨，更成为日本镰仓「大佛样」祖源。',
    canonQuote: '“长江以南千年木构之冠冕，圆浑梭柱承七铺作双杪双下昂，唐宋枢机尽在于斯。”',
    canonCite: '陈明达古建断代体系 · 文物局国保定级档案',
    dougongRatioPct: 54,
    overhangMeters: 3.45,
    pitchPct: 27,
    accentHex: '#A84828',
    models: [
      {
        code: 'wudai_hualin',
        shortName: '福州华林寺大殿 (五代)',
        fullName: '福建福州 · 华林寺大殿（江南现存最早原构木殿）',
        yearLabel: '912 / 964 年',
        location: '福建福州市鼓楼区',
        structuralTag: '长江以南唯一五代木构 · 影响日本镰仓大佛样',
        glbUrl: '/models/monument_wudai_hualin.glb',
        roofSpec: '三间九脊歇山 · 高峻排水举折',
        dougongSpec: '七铺作双杪双下昂 · 云形驼峰',
        planSpec: '三间四架椽通檐 · 圆浑梭形巨柱',
      },
    ],
    catalogEntries: [
      {
        name: '华林寺大殿',
        location: '福建福州市鼓楼区',
        yearLabel: '五代 (912/964)',
        highlight: '长江以南最早木构殿堂孤例，深刻影响日本大佛样形制',
        province: '福建',
        glbUrl: '/models/monument_wudai_hualin.glb',
      },
      {
        name: '龙门寺西配殿',
        location: '山西长治平顺县',
        yearLabel: '后唐同光三年 (925)',
        highlight: '全国现存最早五代木构，国内罕见五代悬山顶实例',
        province: '山西',
      },
      {
        name: '大云院弥陀殿',
        location: '山西长治平顺县',
        yearLabel: '后晋天福三年 (938)',
        highlight: '保存五代壁画与原构梁架双绝',
        province: '山西',
      },
      {
        name: '淳化寺正殿',
        location: '山西长治平顺县',
        yearLabel: '后晋天福年间',
        highlight: '晋东南五代木构群代表遗存',
        province: '山西',
      },
      {
        name: '镇国寺万佛殿',
        location: '山西晋中平遥县',
        yearLabel: '北汉天会七年 (963)',
        highlight: '五代殿堂标准形制，斗拱总高逾柱高三分之二',
        province: '山西',
      },
    ],
  },
  {
    id: 'song',
    pageNo: '第叁卷',
    folioTitle: '北宋官式 · 材分法典',
    bookmarkLabel: '叁 · 北宋摩尼',
    watermark: '宋',
    eraSpan: '公元 996 — 1103 年',
    survivingStat: '正定宋构集群 · 山西晋祠 · 宁波保国寺 · 岭南八铺作孤例',
    headline: '双杪下昂制衡 · 四面抱厦飞甍',
    academicLaw:
      '北宋《营造法式》确立「材分八等」模数体系：正统大殿外檐严格双杪封顶、以下昂杠杆平衡深檐荷载；河北正定摩尼殿创十字四面龟头屋抱厦奇观，而中原失传的八铺作双杪三下昂高阶古制则奇迹独存于广东佛山祖庙。',
    canonQuote: '“四面正中各出山花向前之歇山抱厦，重檐流转，绿琉璃剪边，非画所能及也。”',
    canonCite: '北宋李诫《营造法式》· 河北正定隆兴寺普查实录',
    dougongRatioPct: 36,
    overhangMeters: 3.15,
    pitchPct: 28,
    accentHex: '#286659',
    models: [
      {
        code: 'song_monidian',
        shortName: '正定隆兴寺摩尼殿 (1052)',
        fullName: '河北正定 · 隆兴寺摩尼殿（北宋皇祐四年官式标杆）',
        yearLabel: '1052 年',
        location: '河北石家庄正定县',
        structuralTag: '十字四面龟头屋抱厦 · 五铺作单杪单下昂偷心造',
        glbUrl: '/models/monument_song_monidian.glb',
        roofSpec: '重檐歇山绿琉璃剪边 + 四面歇山抱厦',
        dougongSpec: '五铺作单杪单下昂 · 偷心与计心并施',
        planSpec: '七间方形副阶周匝 · 十字对称礼佛动线',
      },
      {
        code: 'song_jinci_hall',
        shortName: '太原晋祠圣母殿 (1023)',
        fullName: '山西太原 · 晋祠圣母殿与鱼沼飞梁（北宋天圣年间）',
        yearLabel: '1023 年',
        location: '山西太原晋源区',
        structuralTag: '北宋减柱造典范 · 前廊八根木雕盘龙柱孤例',
        glbUrl: '/models/monument_song_jinci_hall.glb',
        roofSpec: '重檐歇山黄绿琉璃剪边',
        dougongSpec: '上檐六铺作单杪双下昂 · 下檐五铺作',
        planSpec: '副阶周匝前廊深敞 · 十字鱼沼石飞梁',
      },
      {
        code: 'song_tengwang',
        shortName: '宋画复原南昌滕王阁',
        fullName: '江西南昌 · 宋画《滕王阁图》复原多檐重楼',
        yearLabel: '北宋界画规制',
        location: '江西南昌赣江东岸',
        structuralTag: '江右名楼法脉 · 十字脊重檐平坐楼阁体系',
        glbUrl: '/models/monument_song_tengwang.glb',
        roofSpec: '三重檐十字歇山顶 · 翼角高挑',
        dougongSpec: '平坐多跳计心造 · 永定柱与叉柱结合',
        planSpec: '崇台重楼 · 凭栏俯瞰赣江秋水',
      },
    ],
    catalogEntries: [
      {
        name: '隆兴寺摩尼殿 / 慈氏阁 / 转轮藏殿',
        location: '河北石家庄正定县',
        yearLabel: '北宋皇祐四年 (1052)',
        highlight: '北宋官式教科书集群：十字抱厦、全国唯一永定柱造慈氏阁、叉柱造转轮藏殿',
        province: '河北',
        glbUrl: '/models/monument_song_monidian.glb',
      },
      {
        name: '佛山祖庙正殿 & 肇庆梅庵大殿',
        location: '广东佛山 / 肇庆',
        yearLabel: '北宋至道二年 (996) 等',
        highlight: '岭南宋构双绝：全国唯一八铺作双杪三下昂宋构、早于《营造法式》的梅庵原构',
        province: '广东',
      },
      {
        name: '晋祠圣母殿 / 龙门寺大殿 / 稷王庙',
        location: '山西太原 / 平顺 / 万荣',
        yearLabel: '北宋天圣至绍圣年间',
        highlight: '山西北宋核心集群，减柱造与早期宋构标准范式',
        province: '山西',
        glbUrl: '/models/monument_song_jinci_hall.glb',
      },
      {
        name: '宁波保国寺大殿',
        location: '浙江宁波江北区',
        yearLabel: '北宋大中祥符六年 (1013)',
        highlight: '江南第一宋构，瓜棱拼合柱与小斗拱藻井「无梁殿」体系标杆',
        province: '浙江',
      },
    ],
  },
  {
    id: 'liaojin',
    pageNo: '第肆卷',
    folioTitle: '辽金巨构 · 豪放塔阁',
    bookmarkLabel: '肆 · 辽金木塔',
    watermark: '辽金',
    eraSpan: '公元 984 — 1143 年',
    survivingStat: '全国八大辽构全覆盖（晋冀津辽）+ 金代三大减柱殿堂',
    headline: '三杪无昂擎天 · 减柱移柱腾空',
    academicLaw:
      '辽代继承晚唐雄风，高层塔阁普遍突破宋制采用「三杪无昂」刚劲出跳，造就 67.31 米应县木塔与 984 年蓟州独乐寺观音阁；金代承宋而趋豪放，五台佛光寺文殊殿以 14 米人字柁墩减去内柱，将空间跨度推向极致。',
    canonQuote: '“好到令人吃惊之纯木浮屠，五明四暗九层，集五十四种斗拱于一身，千年大震而不倾。”',
    canonCite: '《全国八大辽构古建筑技艺展》· 东南大学唐宋辽金谱系研究',
    dougongRatioPct: 44,
    overhangMeters: 3.6,
    pitchPct: 26,
    accentHex: '#9A6B16',
    models: [
      {
        code: 'song_yingxian_pagoda',
        shortName: '朔州应县木塔 (1056)',
        fullName: '山西朔州应县 · 佛宫寺释迦塔（辽清宁二年 · 世界最高纯木塔）',
        yearLabel: '1056 年',
        location: '山西朔州应县',
        structuralTag: '通高 67.31m 全国最高古木塔 · 三杪无昂塔阁实证 · 54 种斗拱',
        glbUrl: '/models/monument_song_yingxian_pagoda.glb',
        roofSpec: '八角五明四暗六重檐攒尖顶',
        dougongSpec: '外檐七铺作三杪无昂 · 五十四种铺作奇观',
        planSpec: '内外双槽八角筒体刚性暗层剪力架',
      },
      {
        code: 'liao_dulesi',
        shortName: '蓟州独乐寺观音阁 (984)',
        fullName: '天津蓟州 · 独乐寺观音阁（辽统和二年 · 现存最古高层木阁）',
        yearLabel: '984 年',
        location: '天津市蓟州区',
        structuralTag: '八大辽构楼阁魁首 · 明二暗三叉柱造 · 承托十六米观音巨塑',
        glbUrl: '/models/monument_liao_dulesi.glb',
        roofSpec: '五间九脊重檐歇山巨顶',
        dougongSpec: '上檐七铺作双杪双下昂 · 腰檐平坐斗拱',
        planSpec: '五间四进深 · 中央六角空井贯通三层',
      },
    ],
    catalogEntries: [
      {
        name: '应县木塔 / 善化寺 / 华严寺薄伽教藏殿',
        location: '山西应县 / 大同平城区',
        yearLabel: '辽重熙至清宁年间 (1038–1056)',
        highlight: '晋北辽构三绝：世界最高木塔、辽金完整寺院格局、天宫楼阁壁藏',
        province: '山西',
        glbUrl: '/models/monument_song_yingxian_pagoda.glb',
      },
      {
        name: '独乐寺观音阁 & 独乐寺山门',
        location: '天津市蓟州区',
        yearLabel: '辽统和二年 (984)',
        highlight: '现存最古老高层木楼阁（叉柱造典范）与现存最早庑殿顶山门',
        province: '天津',
        glbUrl: '/models/monument_liao_dulesi.glb',
      },
      {
        name: '义县开善寺 / 涞源阁院寺 / 高碑店开善寺',
        location: '辽宁义县 / 河北涞源 & 高碑店',
        yearLabel: '辽重熙二年 (1033) 等',
        highlight: '辽西唯一辽构与冀北经典八大辽构遗存',
        province: '河北/辽宁',
      },
      {
        name: '佛光寺文殊殿 / 崇福寺弥陀殿 / 九天圣母庙',
        location: '山西五台 / 朔州 / 平顺',
        yearLabel: '金天会至皇统年间 (1137–1143)',
        highlight: '金代减柱造巅峰（十四米内额）与金代巨殿琉璃脊兽原物',
        province: '山西',
      },
    ],
  },
  {
    id: 'yuan',
    pageNo: '第伍卷',
    folioTitle: '元代巨构 · 减柱大额',
    bookmarkLabel: '伍 · 元代永乐',
    watermark: '元',
    eraSpan: '公元 1262 — 1368 年',
    survivingStat: '全国存量宏富 · 山西独占全国元代木构 80% 以上',
    headline: '大额斜梁纵横 · 琉璃孔雀擎脊',
    academicLaw:
      '元代全面打破宋式严格模数束缚，普遍采用粗壮原木大内额、斜梁与减柱移柱造，空间开敞自由；山西芮城永乐宫三清殿、河北曲阳北岳庙德宁殿立北方官式巨构标杆，广东德庆学宫则创「四柱不顶」抗震奇制。',
    canonQuote: '“殿宇宏阔，施粗壮大额承托补间斜拱，正脊孔雀蓝琉璃三米鸱吻辉映河东。”',
    canonCite: '潘谷西《中国建筑史》· 山西元代木构普查报告',
    dougongRatioPct: 28,
    overhangMeters: 2.75,
    pitchPct: 31,
    accentHex: '#1D6475',
    models: [
      {
        code: 'yuan_yonglegong',
        shortName: '芮城永乐宫三清殿 (1262)',
        fullName: '山西运城芮城 · 永乐宫三清殿（元中统三年顶级道教巨殿）',
        yearLabel: '1262 年',
        location: '山西运城芮城县',
        structuralTag: '七间单檐庑殿巨构 · 孔雀蓝琉璃脊 · 殿内满绘《朝元图》',
        glbUrl: '/models/monument_yuan_yonglegong.glb',
        roofSpec: '七间单檐庑殿 · 孔雀蓝琉璃三米鸱吻',
        dougongSpec: '六铺作单抄双下昂 · 补间施 45° 斜拱',
        planSpec: '工字形崇高月台 · 减柱大额阔朗内堂',
      },
    ],
    catalogEntries: [
      {
        name: '永乐宫三清殿',
        location: '山西运城芮城县',
        yearLabel: '元中统三年 (1262)',
        highlight: '元代全真教祖庭顶级殿堂，山西占全国八成以上元构之魁首代表',
        province: '山西',
        glbUrl: '/models/monument_yuan_yonglegong.glb',
      },
      {
        name: '曲阳北岳庙德宁殿',
        location: '河北保定曲阳县',
        yearLabel: '元至正七年 (1347)',
        highlight: '元代现存最高规格重檐庑殿顶皇家祭祀巨构，九间副阶周匝',
        province: '河北',
      },
      {
        name: '德庆学宫大成殿',
        location: '广东肇庆德庆县',
        yearLabel: '元大德元年 (1297)',
        highlight: '岭南元代承袭宋构孤例，独创四根金柱不顶大梁之减荷奇制',
        province: '广东',
      },
    ],
  },
  {
    id: 'mingqing_jiangxi',
    pageNo: '第陆卷',
    folioTitle: '明清官式 × 江右烫样今传',
    bookmarkLabel: '陆 · 样式雷今传',
    watermark: '今传',
    eraSpan: '公元 1406 年 — 当代转译',
    survivingStat: '清工部斗口十一等 × 江西永修样式雷世家 × 赣鄱十一市风土',
    headline: '斗口精严入微 · 样式雷一脉承今',
    academicLaw:
      '明清斗拱趋于攒密纤巧，屋面举架陡峻巍峨；执掌紫禁城、天坛、圆明园设计二百余年的江西永修「样式雷」家族，更以可逐层开启之立体烫样将东方营造推向精密工程巅峰，并泽被今日景德镇御窑双曲拱馆与当代东方居室。',
    canonQuote: '“一家样式雷，半部古建史；烫样开合之间，庙堂礼序与民间烟火一脉相通。”',
    canonCite: '世界记忆遗产《清代样式雷图档》· 江右营造传承谱系',
    dougongRatioPct: 19,
    overhangMeters: 2.15,
    pitchPct: 36,
    accentHex: '#8F241F',
    models: [
      {
        code: 'mingqing_taihe',
        shortName: '紫禁城太和金殿 (明清)',
        fullName: '北京紫禁城 · 三台重檐庑殿太和殿（清官式斗口模数极则）',
        yearLabel: '明永乐始建 / 清康熙重修',
        location: '北京中轴线紫禁城',
        structuralTag: '汉白玉三台须弥座 · 十一间重檐庑殿 · 永修样式雷详勘图档',
        glbUrl: '/models/monument_mingqing_palace.glb',
        roofSpec: '十一间重檐庑殿黄琉璃瓦 · 十脊兽',
        dougongSpec: '溜金斗拱九踩 · 平身科密布攒列',
        planSpec: '三层汉白玉崇台 · 七十二金丝楠/松木巨柱',
      },
      {
        code: 'modern_jingdezhen_vault',
        shortName: '景德镇御窑红砖拱馆 (当代)',
        fullName: '江西景德镇 · 御窑博物馆双曲红砖拱壳群（古法当代转译）',
        yearLabel: '当代地域营造标杆',
        location: '江西景德镇珠山区',
        structuralTag: '师法景德镇千年柴窑双曲拱 · 回收老窑砖砌筑当代文化圣殿',
        glbUrl: '/models/monument_modern_jingdezhen_vault.glb',
        roofSpec: '多筒错落双曲抛物线红砖拱壳',
        dougongSpec: '无梁自承重双层空心砖壳力学转译',
        planSpec: '与明清御窑遗址地层共生穿插',
      },
    ],
    catalogEntries: [
      {
        name: '北京紫禁城太和殿 & 天坛祈年殿',
        location: '北京市东城区',
        yearLabel: '明清官式最高等级',
        highlight: '清工部《工程做法》斗口模数巅峰，存世大量永修样式雷烫样原件',
        province: '北京',
        glbUrl: '/models/monument_mingqing_palace.glb',
      },
      {
        name: '永修样式雷祖地 / 流坑赣派天井 / 赣南围屋',
        location: '江西九江 / 抚州 / 赣州等十一市',
        yearLabel: '宋明至清代世系',
        highlight: '江右匠帮摇篮，马头望火墙四水归堂与九井十八厅风土双绝',
        province: '江西',
      },
      {
        name: '景德镇御窑红砖双曲拱博物馆',
        location: '江西景德镇市',
        yearLabel: '当代东方转译代表',
        highlight: '让千年窑拱构造重生为当代公共与居住美学语言',
        province: '江西',
        glbUrl: '/models/monument_modern_jingdezhen_vault.glb',
      },
    ],
  },
]

export const PROVINCE_TIMBER_CLUSTERS: ProvinceTimberCluster[] = [
  {
    province: '山西省',
    badge: '华北核心 · 独占早期原构 70%+',
    shareNote: '全国仅存 3 座唐构尽在山西；元代木构独占全国 80% 以上',
    isCoreNorth: true,
    erasSummary: [
      { era: '唐代 (3)', buildings: '五台南禅寺大殿 (782) · 芮城广仁王庙 (831) · 五台佛光寺东大殿 (857)' },
      { era: '五代 (4)', buildings: '平顺龙门寺西配殿 · 大云院弥陀殿 · 淳化寺正殿 · 平遥镇国寺万佛殿' },
      { era: '北宋 (3)', buildings: '太原晋祠圣母殿 · 平顺龙门寺大雄宝殿 · 万荣稷王庙正殿' },
      { era: '辽金元 (7)', buildings: '应县木塔 · 善化寺 · 华严寺 · 佛光寺文殊殿 · 崇福寺 · 永乐宫三清殿' },
    ],
  },
  {
    province: '河北省',
    badge: '宋式官式 · 辽元巨构重镇',
    shareNote: '正定北宋官式教科书集群 + 冀北八大辽构 + 曲阳元代顶级官殿',
    isCoreNorth: true,
    erasSummary: [
      { era: '北宋 (3)', buildings: '正定隆兴寺摩尼殿 (1052) · 慈氏阁 (永定柱孤例) · 转轮藏殿 (叉柱造)' },
      { era: '辽代 (2)', buildings: '涞源阁院寺文殊殿 · 高碑店开善寺大殿 (1033)' },
      { era: '元代 (1)', buildings: '曲阳北岳庙德宁殿 (元代最高规格重檐庑殿)' },
    ],
  },
  {
    province: '天津 & 辽宁',
    badge: '八大辽构 · 边疆楼阁双星',
    shareNote: '蓟州独乐寺双辽构与辽西义县奉国/开善寺大殿',
    isCoreNorth: true,
    erasSummary: [
      { era: '天津蓟州', buildings: '独乐寺观音阁 (984 最古高层木阁) · 独乐寺山门 (最早庑殿山门)' },
      { era: '辽宁义县', buildings: '义县开善寺大雄宝殿 (辽西唯一早期辽构)' },
    ],
  },
  {
    province: '闽 · 浙 · 粤南方孤点',
    badge: '江南与岭南宋元高阶活化石',
    shareNote: '五代大佛样之源、江南无梁藻井宋构与中原失传的北宋八铺作',
    isCoreNorth: false,
    erasSummary: [
      { era: '福建福州', buildings: '华林寺大殿 (长江以南唯一五代木构)' },
      { era: '浙江宁波', buildings: '保国寺大殿 (1013 江南第一宋构无梁殿体系)' },
      { era: '广东佛山/肇庆', buildings: '佛山祖庙正殿 (唯一宋代八铺作) · 肇庆梅庵 (996) · 德庆学宫 (1297)' },
    ],
  },
  {
    province: '江西省（江右专题）',
    badge: '样式雷故里 · 十一市风土全覆盖',
    shareNote: '永修样式雷烫样世家 + 赣派四水归堂天井 + 赣南客家九井十八厅',
    isCoreNorth: false,
    erasSummary: [
      { era: '皇家匠脉', buildings: '九江永修样式雷世家（执掌清代皇家大木烫样二百余年）' },
      { era: '赣鄱十一市', buildings: '南昌滕王阁 · 抚州流坑 · 赣州关西围屋 · 九江白鹿洞 · 景德镇御窑拱馆' },
    ],
  },
]

export const AUTHORITATIVE_REFERENCES = [
  '潘谷西《中国建筑史》（第七版）宋元木构普查名录',
  '国家文物局全国重点文物保护单位古建定级档案',
  '东南大学建筑学院《唐宋辽金木构遗存谱系研究》',
  '岭南古建筑研究中心《岭南宋元木构遗存考证》',
  '山西省文物局《全国八大辽构古建筑技艺展》普查资料',
  '世界记忆名录《清代江西永修样式雷建筑图档》',
]
