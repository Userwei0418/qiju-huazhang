import { DECONSTRUCT_SUBJECTS, type DeconstructSubjectMeta } from '@/constants/orientalTheme'
import type { EraMonumentDto, MonumentHotspotDto } from '@/types/api'

export type ExtractLayerKey = 'roof' | 'frame' | 'wall' | 'base'

export interface DetailInspectionSpec {
  id: string
  mode: 'SPECIMEN' | 'LAYER_EXTRACT'
  modeLabel: string
  badge: string
  title: string
  subtitle: string
  summary: string
  glbUrl: string
  /** If this detail maps to a multi-part explodable specimen in DECONSTRUCT_SUBJECTS */
  deconstructSubject?: DeconstructSubjectMeta
  /** When mode === 'LAYER_EXTRACT', which YZ_* structural layer to isolate */
  extractLayer?: ExtractLayerKey
  extractLayerLabel?: string
  /** Deep curatorial monograph fields */
  mechanicsTitle: string
  mechanicsNote: string
  treatiseQuote: string
  treatiseCite: string
  interiorEcho: string
  /** Optional jump code into /deconstruct Luban assembly studio */
  deconstructCode?: string
}

interface CuratedHotspotOverride {
  mode: 'SPECIMEN' | 'LAYER_EXTRACT'
  subjectCode?: string
  standaloneGlb?: string
  extractLayer?: ExtractLayerKey
  subtitle: string
  mechanicsTitle: string
  mechanicsNote: string
  treatiseQuote: string
  treatiseCite: string
  interiorEcho: string
  deconstructCode?: string
}

function findSubject(code?: string): DeconstructSubjectMeta | undefined {
  if (!code) return undefined
  return DECONSTRUCT_SUBJECTS.find((s) => s.code === code)
}

const LAYER_LABELS: Record<ExtractLayerKey, string> = {
  roof: '瓦作屋盖与举折冠冕层',
  frame: '大木柱梁与斗拱铺作层',
  wall: '墙垣隔扇与窗棂围护层',
  base: '崇台须弥与理水基座层',
}

/**
 * Curated per-hotspot craftsmanship monographs & isolated 3D specimens
 * covering flagship architectural details across all 8 chronological eras.
 */
const CURATED_HOTSPOTS: Record<string, CuratedHotspotOverride> = {
  // ── 盛唐 · 佛光寺东大殿 & 南禅寺 ──
  tang_dougong: {
    mode: 'SPECIMEN',
    subjectCode: 'arch_tang_dougong',
    subtitle: '盛唐大中十一年 · 柱头七铺作双抄双下昂全木杠杆体系',
    mechanicsTitle: '双下昂「跷跷板」力学悬挑',
    mechanicsNote:
      '全组铺作高达 2.5 米（约占柱身一半），完全不借寸铁。两道斜穿的「下昂」后尾压入殿内草栿梁底，借屋盖内侧自重反向压住昂尾，前端「批竹昂嘴」顺势将近四米深檐稳稳撬起，遇震则借层层榫卯摩擦耗能。',
    treatiseQuote: '「凡铺作自柱头栌斗出跳，华拱承托、下昂斜穿，四两拨千钧而飞檐如翼。」',
    treatiseCite: '合参梁思成《记五台山佛光寺建筑》· 北宋李诫《营造法式》',
    interiorEcho:
      '大木梁柱间的「柱头夹托」力学直接缩小入室，演化为宋式夹头榫平头画案——腿足顶端开槽夹持牙条，以极简线条撑起宽阔书案。',
    deconstructCode: 'arch_tang_dougong',
  },
  tang_column: {
    mode: 'SPECIMEN',
    standaloneGlb: '/models/win_tang_pozi.glb',
    subtitle: '盛唐外檐朱漆三棱破子直棂窗 · 与侧脚生起柱网共生',
    mechanicsTitle: '侧脚内倾 10‰ 与三棱破子采光',
    mechanicsNote:
      '佛光寺外檐柱脚向外微挓、柱头向殿心内倾千分之十（侧脚），令整座大殿在重力作用下向心咬合自稳；前檐墙嵌朱漆三棱「破子直棂窗」，窗棂横断面削成三角棱脊，既增刚度又将刺眼日光柔化为舒朗光带。',
    treatiseQuote: '「凡立柱之制，外檐柱皆微向内倾，谓之侧脚；自当心间向角柱渐升，谓之生起。」',
    treatiseCite: '北宋李诫《营造法式 · 大木作制度》',
    interiorEcho:
      '朱漆直棂窗在「方寸筑屿」中化作盛唐缃叶书斋之西窗：午后斜阳穿过三棱木棂，在地面投下疏朗而有节奏的琴弦光影。',
    deconstructCode: 'arch_tang_dougong',
  },
  tang_roof: {
    mode: 'LAYER_EXTRACT',
    extractLayer: 'roof',
    subtitle: '唐制举高约 1/5 舒缓四阿庑殿顶 · 平梁人字大叉手',
    mechanicsTitle: '舒展反宇与无蜀柱三角桁架',
    mechanicsNote:
      '不同于明清官式高耸陡峻的九举大顶，盛唐屋面总举高仅约进深五分之一，出檐深远平缓；屋盖内平梁之上绝不设竖直蜀柱，仅以两根粗壮斜木「大叉手」直接夹抵脊槫，构成极为纯粹的稳定三角形桁架。',
    treatiseQuote: '「平梁之上，施人字大叉手以承脊槫，不立侏儒柱，唐构古法之最醇者也。」',
    treatiseCite: '潘谷西《中国建筑史 · 隋唐木构章》',
    interiorEcho:
      '舒缓开阔的屋面比例对应唐代高朗的室内层高，启发当代新中式空间在吊顶中克制繁饰、以折面斜顶放大呼吸感。',
    deconstructCode: 'arch_tang_dougong',
  },
  nc_dg: {
    mode: 'SPECIMEN',
    subjectCode: 'arch_tang_dougong',
    subtitle: '唐建中三年（782）· 现存最古原构木殿五铺作双抄偷心造',
    mechanicsTitle: '偷心双抄 · 极简直率之唐风原点',
    mechanicsNote:
      '南禅寺大殿柱头仅施五铺作双抄（两跳华拱），跳头之上绝不加设横向令拱或瓜子拱，学界称「偷心造」——构件数量极省而传力路径毫不含糊，为中国现存地面木构最古老的力学孤证。',
    treatiseQuote: '「跳头不施横拱者，谓之偷心造；南禅大殿建中三年旧构，犹存初盛唐古朴遗意。」',
    treatiseCite: '国家文物局全国重点文物保护单位档案 · 祁英涛《南禅寺大殿修复》',
    interiorEcho:
      '「少即是多」的偷心造思维延续至宋明文人家具，成就了无一丝多余雕花的宋式素面画案与明式圈椅。',
    deconstructCode: 'arch_tang_dougong',
  },
  nc_roof: {
    mode: 'LAYER_EXTRACT',
    extractLayer: 'roof',
    subtitle: '唐建中三年 · 平缓九脊歇山顶与古朴灰陶鸱尾',
    mechanicsTitle: '殿内彻上无柱与轻盈举折',
    mechanicsNote:
      '南禅寺面阔仅三间却因无内柱显得无比豁朗：四椽栿通搭前后檐柱，上承平梁与人字叉手，托起平缓秀挺的九脊歇山灰瓦顶，正脊两端翘立雄健陶质鸱尾。',
    treatiseQuote: '「凡构屋三间，四椽栿直贯前后檐，殿中彻上明造，无一内柱遮蔽视线。」',
    treatiseCite: '潘谷西《中国建筑史 · 唐代早期木构》',
    interiorEcho:
      '「无内柱大通间」的建筑理想正是现代城市横厅与开放式书斋的核心诉求，仅以一架博古屏风柔和分区。',
  },

  // ── 五代 · 福州华林寺 ──
  hl_dg: {
    mode: 'SPECIMEN',
    subjectCode: 'arch_tang_dougong',
    subtitle: '五代吴越（964）· 长江以南最古木构 · 东传日本「大佛样」之源',
    mechanicsTitle: '插昂穿柱 · 闽地大木刚健孤例',
    mechanicsNote:
      '华林寺大殿采用雄硕的七铺作双杪双下昂，昂身浑厚如剑，部分华拱直接穿透圆浑梭柱出挑，突破北方官式叠架成规，后世经海上丝路远播日本奈良东大寺南大门，演为赫赫有名的「大佛样（天竺样）」。',
    treatiseQuote: '「闽中五代华林大殿，铺作雄肆穿柱而出，实为江南古构之冠、东瀛大佛样之祖。」',
    treatiseCite: '傅熹年《中国古代建筑史 · 宋辽金西夏卷》',
    interiorEcho:
      '江南湿热多台风，穿柱咬合式节点极大提升了抗风拔力，也孕育出江右、闽浙民居「墙倒屋不塌」的穿斗体系。',
    deconstructCode: 'arch_tang_dougong',
  },
  hl_col: {
    mode: 'LAYER_EXTRACT',
    extractLayer: 'frame',
    subtitle: '五代南方原构 · 卷杀圆浑梭形巨柱与云形驼峰',
    mechanicsTitle: '两头微敛梭柱与柔韧穿枋',
    mechanicsNote:
      '柱身上下两端施柔和卷杀呈纺锤「梭柱」轮廓，不仅在视觉上消解巨木呆板感，更符合受压细长杆件中段弯矩最大的材料力学分布，历经千年台风与湿润气候依然挺拔。',
    treatiseQuote: '「梭柱上下卷杀，中腹饱满，非独美其形，实应压杆受力之自然也。」',
    treatiseCite: '《中国现存宋元及以前木构古建筑权威索引 · 五代篇》',
    interiorEcho:
      '梭柱微弧的触感美学演化为明式圆包圆家具腿足，手掌拂过温润如玉，毫无锋棱之气。',
  },

  // ── 北宋 · 正定摩尼殿 / 滕王阁 / 晋祠 ──
  mn_baosha: {
    mode: 'LAYER_EXTRACT',
    extractLayer: 'roof',
    subtitle: '北宋皇祐四年（1052）· 海内孤品十字四面山花向前龟头屋抱厦',
    mechanicsTitle: '十字抱厦穿插与宋代屋顶组合巅峰',
    mechanicsNote:
      '摩尼殿在正方形重檐歇山主殿四面正中，各探出一座「山花向前」的歇山抱厦（宋称龟头屋），屋顶脊线纵横交错如绽放莲华，既极大地丰富了建筑轮廓，又在殿内创造出层次深邃的礼佛绕行空间——梁思成先生誉为「唯宋画中曾见，实物仅此孤例」。',
    treatiseQuote: '「四面各出山花向前之抱厦，如宋人界画中天宫楼阁，历览海内，仅正定摩尼一殿而已。」',
    treatiseCite: '梁思成《正定调查纪略》·《中国建筑史》',
    interiorEcho:
      '四向伸展的「十字中心轴 + 端景框景」手法，启发当代大横厅以中轴茶案为核心，四面分别借景花窗、挂画、博古与屏风。',
    deconstructCode: 'arch_pavilion_section',
  },
  mn_glaze: {
    mode: 'LAYER_EXTRACT',
    extractLayer: 'roof',
    subtitle: '北宋官式 · 青灰布瓦心配孔雀绿琉璃剪边',
    mechanicsTitle: '宋代「剪边」釉色美学与脊部防渗',
    mechanicsNote:
      '北宋尚未如明清皇宫般通体铺满金黄琉璃，而是以质朴青灰筒板瓦铺就屋坡主体，仅在正脊、垂脊、戗脊及檐口滴水处镶嵌翠绿琉璃瓦「剪边」——既重点防水护脊，又显宋代克制清雅的青绿设色格调。',
    treatiseQuote: '「瓦心尚素青，唯脊兽檐口施绿琉璃剪边，清润如汝窑出窑，不流于奢靡。」',
    treatiseCite: '北宋李诫《营造法式 · 瓦作制度》',
    interiorEcho:
      '「大面素雅 + 细部青绿点睛」正是《栖居华章》「雨过天青」居室设色谱的直接母体。',
  },
  song_roof: {
    mode: 'SPECIMEN',
    subjectCode: 'arch_pavilion_section',
    subtitle: '两宋《营造法式》· 自上而下「举折之制」反宇凹曲屋盖',
    mechanicsTitle: '1/10 · 1/20 · 1/40 逐缝折屋流体曲线',
    mechanicsNote:
      '宋代匠人先定脊槫总举高，再自脊槫向下按 1/10、1/20、1/40 逐缝压低檩位，自然折出一条上陡下缓的抛物反宇曲线：屋顶高处陡峭加速排泄江南急雨，檐口平缓微翘则将更多天光反射入室。',
    treatiseQuote: '「举屋之法，如殿阁楼台，先量前后橑檐方心相去远近，分为三分……自脊以下逐缝折屋。」',
    treatiseCite: '北宋李诫《营造法式 · 卷五 · 大木作》',
    interiorEcho:
      '反宇翘角引天光入室的光学思维，与江南支摘窗、苏式冰裂漏窗共同塑造出宋代书斋明亮柔和的漫射光环境。',
    deconstructCode: 'arch_pavilion_section',
  },
  song_frame: {
    mode: 'SPECIMEN',
    subjectCode: 'song_pingtouan',
    subtitle: '八等材分模数制 · 由大木厅堂减柱造化入宋式书斋画案',
    mechanicsTitle: '以材为祖 · 大木小木同宗模数',
    mechanicsNote:
      '《营造法式》将木构构件全部统一到「材（15分°）与栔（6分°）」模数体系下，实现了古代建筑的标准化预制；同时大胆推行「减柱造」释放厅堂空间，而大木梁柱的夹头榫节点更原样缩微成为宋式平头画案之骨格。',
    treatiseQuote: '「凡构屋之制，皆以材为祖。材有八等，度屋之大小，因而用之。」',
    treatiseCite: '北宋李诫《营造法式 · 卷四 · 材分》',
    interiorEcho:
      '您此刻眼前旋转的正是脱胎于北宋大木绰幕方的「宋式夹头榫平头画案」——可拖动左侧离合滑轨逐层透视暗骨鸠尾穿带。',
    deconstructCode: 'song_pingtouan',
  },
  jc_bridge: {
    mode: 'LAYER_EXTRACT',
    extractLayer: 'base',
    subtitle: '北宋太原晋祠 · 天下孤例十字水上石桥「鱼沼飞梁」',
    mechanicsTitle: '三十四根八角石柱架起十字立体立交',
    mechanicsNote:
      '在圣母殿前的方形古泉鱼沼之上，北宋匠人立三十四根八角小石柱，柱顶施普拍枋与斗拱托起东西宽、南北窄的十字形桥面，如大鸟振翼凌水欲飞，堪称中国古代立交桥梁与园林理水之鼻祖。',
    treatiseQuote: '「沼上飞梁，十字跨水，如大鹏展翅凌波，海内古构桥制仅此一例。」',
    treatiseCite: '梁思成《晋祠古建调查记》',
    interiorEcho:
      '「临水而筑、十字通幽」的景观秩序，转化为中式庭院水榭与室内借景步道的灵动动线。',
  },

  // ── 辽金 · 应县木塔 / 独乐寺观音阁 ──
  yx_anchen: {
    mode: 'LAYER_EXTRACT',
    extractLayer: 'frame',
    subtitle: '辽清宁二年（1056）· 外观五层内藏四暗层 · 筒中筒抗震神技',
    mechanicsTitle: '双环八角筒体 × 隐蔽斜撑剪力环',
    mechanicsNote:
      '高达 67.31 米的纯木塔何以历经九百七十年多次七级强震而不倒？奥秘藏在四层外观不可见的「平坐暗层」之中——每座暗层内部密布径向与环向斜撑木枋，构成四道刚度极高的「环形结构桁架」，与现代超高层摩天楼的「筒中筒 + 加强层」原理如出一辙！',
    treatiseQuote: '「明五暗四，实为九层；暗层中遍施斜戗梁枋，结成八角巨筒，历九百年强震而不倾。」',
    treatiseCite: '陈明达《应县木塔》· 国家文物局木塔测绘档案',
    interiorEcho:
      '「外显简静、内藏暗撑」的东方力学哲学，亦见于明式霸王枨高香几——正面空无横枨，几底暗藏四道 S 形斜撑稳如泰山。',
    deconstructCode: 'arch_tang_dougong',
  },
  yx_dougong: {
    mode: 'SPECIMEN',
    subjectCode: 'arch_tang_dougong',
    subtitle: '应县佛宫寺释迦塔 · 一塔汇聚 54 种宋辽铺作「中国斗拱博物馆」',
    mechanicsTitle: '三杪无昂 · 柔性阻尼耗能群阵',
    mechanicsNote:
      '全塔内外槽、平坐、暗层共用五十四种不同组合的斗拱逾四百攒，外檐多用辽代典型「三杪无昂」或双抄下昂，数万个木榫卯节点在地震横波来袭时允许微幅错动摩擦，将毁灭性动能转化为热能消散。',
    treatiseQuote: '「一塔之中，斗拱凡五十四种，各随承重转角而变，诚华夏木构之百科全书也。」',
    treatiseCite: '梁思成《山西应县佛宫寺辽代木塔》',
    interiorEcho:
      '您可将此经典七铺作斗拱标本滑开 100% 拆解，直观体察栌斗、华拱与斜昂的立体咬合。',
    deconstructCode: 'arch_tang_dougong',
  },
  dl_chazhu: {
    mode: 'LAYER_EXTRACT',
    extractLayer: 'frame',
    subtitle: '辽统和二年（984）· 蓟州独乐寺观音阁「明二暗三」叉柱造孤例',
    mechanicsTitle: '叉柱造逐层内收与十六米塑像通高井',
    mechanicsNote:
      '观音阁外观两层，实则中间夹藏一层暗平坐（明二暗三）。上层立柱并不落地，而是将柱脚精准刻槽「骑叉」在下层斗拱铺作端头（「叉柱造」），逐层内收形成稳定的收分金字塔结构，并在阁心留出贯穿三层的六角天井仰观十六米十一面观音立像。',
    treatiseQuote: '「上层檐柱叉立于下层平坐铺作之上，谓之叉柱造；阁心通高直贯平棋，瞻仰肃然。」',
    treatiseCite: '梁思成《蓟县独乐寺观音阁山门考》（1932）',
    interiorEcho:
      '中空挑高天井与四周回廊的「围合—挑空」空间对话，正是赣派天井走马楼与当代复式挑空书阁的共同原型。',
  },

  // ── 蒙元 · 芮城永乐宫三清殿 ──
  yl_ridge: {
    mode: 'LAYER_EXTRACT',
    extractLayer: 'roof',
    subtitle: '元中统三年（1262）· 孔雀蓝绿釉琉璃正脊与三米巨型鸱吻',
    mechanicsTitle: '元代晋南琉璃烧造极品与雄浑庑殿顶',
    mechanicsNote:
      '永乐宫三清殿为元代道教官式殿堂最高范本，屋顶为宏阔七间单檐庑殿，正脊通施元代晋南独步天下的孔雀蓝绿釉与黄绿釉琉璃，两端高矗近三米的巨型龙形琉璃鸱吻，在苍茫黄土高原蓝天下熠熠生辉。',
    treatiseQuote: '「三清正殿七间庑殿，脊饰孔雀蓝琉璃巨吻，高逾三米，元代琉璃之冠绝者也。」',
    treatiseCite: '山西芮城永乐宫迁移复原档案 ·《中国现存宋元及以前木构双索引》',
    interiorEcho:
      '孔雀蓝釉与松烟黛瓦的冷暖对比，赋予当代东方空间一抹沉静而高贵的宝石色点缀。',
  },
  yl_beam: {
    mode: 'SPECIMEN',
    subjectCode: 'arch_tang_dougong',
    subtitle: '元代大木剧变 · 粗犷大额枋、减柱造与补间斜拱',
    mechanicsTitle: '以大额代繁柱 · 由结构向张力演进',
    mechanicsNote:
      '元代木构（尤以山西占全国八成以上遗存为代表）普遍推行「大额减柱造」，用跨度惊人的粗壮大阑额替代密集内柱，并在柱间大胆斜向伸出 45°「补间斜拱」，以豪迈直率的结构逻辑开启明清官式先声。',
    treatiseQuote: '「元构尚减柱而用大额，补间多施斜拱，虽变宋法之谨严，亦别具雄肆畅达之趣。」',
    treatiseCite: '潘谷西《中国建筑史 · 元代木构特征》',
    interiorEcho:
      '大跨度无柱通梁解放了室内墙面，让永乐宫得以绘就逾四百平米的《朝元图》鸿篇巨制，亦启迪当代书房整墙展画布局。',
    deconstructCode: 'arch_tang_dougong',
  },

  // ── 明清 · 紫禁太和 / 天坛祈年 / 西安钟楼 ──
  mq_yangshilei: {
    mode: 'SPECIMEN',
    subjectCode: 'arch_ganpai_skywell',
    subtitle: '江西永修「样式雷」世家 · 八代掌案皇家烫样与江右母体',
    mechanicsTitle: '可层层揭顶之百一立体「烫样」',
    mechanicsNote:
      '自康熙至光绪，籍贯江西永修的雷氏家族八代执掌清代皇家样式房，主持紫禁城三大殿、天坛、圆明园、颐和园设计。其独创以硬纸、高粱秸与寸木黏合而成的「立体烫样」，屋顶与梁架皆可层层掀开呈御览——这正是本平台五层三维剖解交互的千年匠魂之源！',
    treatiseQuote: '「一家样式雷，半部古建史。凡大工兴作，必先进呈可揭顶视内之立体烫样。」',
    treatiseCite: '国家图书馆《样式雷图档》（世界记忆名录）· 清工部《工程做法则例》',
    interiorEcho:
      '此处同步呈览样式雷桑梓江西的「流坑红石天井五层剖面烫样」，拖动离合滑轨即可亲手体会逐层揭顶之妙。',
    deconstructCode: 'arch_ganpai_skywell',
  },
  qn_tangyang: {
    mode: 'SPECIMEN',
    subjectCode: 'arch_ganpai_skywell',
    subtitle: '样式雷天坛祈年殿烫样 · 复刻二十八宿四龙井柱网',
    mechanicsTitle: '纯木构三重圆檐无大梁悬空奇迹',
    mechanicsNote:
      '光绪年间祈年殿雷火焚毁后，正是由样式雷家族据祖传烫样与秘档主持原貌重建：全殿不用一根钢筋水泥与长跨大梁，仅凭 4 根龙井柱、12 根金柱、12 根檐柱层层收分交圈，稳托高达 38 米的三重蓝琉璃圆殿。',
    treatiseQuote: '「内四柱象四时，中十二柱象十二月，外十二柱象十二时辰，合二十八宿周天之数。」',
    treatiseCite: '《钦定大清会典》· 样式雷祈年殿烫样图档',
    interiorEcho:
      '「圆融天象、节气入室」的时空观贯穿至「方寸筑屿」底座的二十四节气铜盘罗经。',
    deconstructCode: 'arch_ganpai_skywell',
  },
  mq_roof: {
    mode: 'LAYER_EXTRACT',
    extractLayer: 'roof',
    subtitle: '清工部《工程做法则例》· 十一间重檐黄琉璃庑殿与九举曲线',
    mechanicsTitle: '自下而上「举架制」铸就巍峨天际线',
    mechanicsNote:
      '清代官式摒弃宋代自上而下折屋法，改由檐步起依次按五举、六五举、七五举、九举逐层抬升屋坡，使重檐庑殿正脊巍峨高耸、气势迫人，再覆明黄官窑琉璃筒瓦与十尊脊兽，登皇权礼制之巅。',
    treatiseQuote: '「凡大式殿宇，檐步五举、金步七举、脊步九举，重檐庑殿以明礼序之极。」',
    treatiseCite: '清工部《工程做法则例》（雍正十二年 · 1734）',
    interiorEcho:
      '官式大木虽然日趋繁密，但其严谨的模数对称与明清黄花梨硬木家具共同构筑了厅堂庄雅气度。',
    deconstructCode: 'ming_quanyi',
  },
  qn_top: {
    mode: 'LAYER_EXTRACT',
    extractLayer: 'roof',
    subtitle: '北京天坛祈年殿 · 三重青蓝琉璃攒尖圆檐与鎏金铜顶',
    mechanicsTitle: '三重圆形叠檐逐层内收与向心受力',
    mechanicsNote:
      '三层圆形飞檐由大及小逐层收束，檐椽沿圆心呈放射状排布，如张开的巨型青蓝华盖；上端以鎏金铜宝顶收束全殿几何中心，体现古代「天圆地方」宇宙观的最高三维表达。',
    treatiseQuote: '「上覆青琉璃瓦三重，象征苍穹无极，下承三层汉白玉圆坛，以应天道。」',
    treatiseCite: '潘谷西《中国建筑史 · 明清坛庙建筑》',
    interiorEcho:
      '「天圆地方」的几何母题进入室内，化为明式黄花梨五接圈椅「上圆扶手、下方座框」的永恒经典。',
    deconstructCode: 'ming_quanyi',
  },

  // ── 秦汉 & 当代特色细部 ──
  han_dougong: {
    mode: 'SPECIMEN',
    subjectCode: 'arch_tang_dougong',
    subtitle: '两汉《考工记》时代 · 柱头一斗二升 / 一斗三升悬挑萌芽',
    mechanicsTitle: '由直柱平梁迈向出跳斗拱之关键跃迁',
    mechanicsNote:
      '秦汉大型宫殿多建于夯土高台之上，为护夯土不受暴雨冲蚀，急需深远出檐；匠人在柱端加设方形栌斗与横拱三升托起挑檐檩，虽未成唐宋多跳铺作，却奠定了两千年斗拱体系的基因起点。',
    treatiseQuote: '「周人明堂，度九尺之筵……柱顶施斗以承栋宇，出檐深广而庇崇台。」',
    treatiseCite: '先秦《周礼·冬官考工记·匠人》',
    interiorEcho:
      '秦汉席地跽坐视高仅 0.55m，高台深檐之下，室内以低矮凭几、漆案与博山香炉营造低视点辽阔气场。',
    deconstructCode: 'arch_tang_dougong',
  },
  gq_dougong: {
    mode: 'SPECIMEN',
    subjectCode: 'arch_tang_dougong',
    subtitle: '东汉建安十四年（209）· 四川雅安高颐石阙仿木斗拱真迹',
    mechanicsTitle: '以丹霞红砂石凝固两千年前木构节点',
    mechanicsNote:
      '由于两汉木构皆已湮灭，高颐石阙上逐层刻画的纵横交互出跳斗拱、重拱、檐椽与瓦当，成为验证汉代木构力学与《考工记》制度无可替代的立体实物档案。',
    treatiseQuote: '「汉木无存，唯赖蜀中石阙摹木作于坚石，栌斗重拱历历可辨。」',
    treatiseCite: '梁思成《中国建筑史 · 两汉石阙考》',
    interiorEcho:
      '石阙浑朴的丹霞红砂岩质感，与江西赣派红石门框遥相呼应，构成华夏红石营造的千年脉络。',
  },
  mod_water: {
    mode: 'SPECIMEN',
    subjectCode: 'arch_moon_gate_wall',
    subtitle: '当代东方地域转译 · 计成《园冶》月洞框景与片石水院',
    mechanicsTitle: '前实后虚 · 一轮月洞裁自然入室',
    mechanicsNote:
      '现代东方美术馆摒弃盲目仿古大屋顶，提取苏州园林「粉墙月洞 + 门后峰石修竹」的空间句法，以极简清水墙与圆洞框取四时天光云影，令观者未入其室先得一幅活态宋画。',
    treatiseQuote: '「巧于因借，精在体宜……窗棂月洞，裁天地山水为团扇清供。」',
    treatiseCite: '明 · 计成《园冶 · 兴造论》',
    interiorEcho:
      '拖动左侧离合滑轨即可将这面「苏式云墙满月洞门」逐层拆解，细观花街铺地、砖券月洞与门后瘦石竹影。',
    deconstructCode: 'arch_moon_gate_wall',
  },
  mod_curtain: {
    mode: 'SPECIMEN',
    standaloneGlb: '/models/win_icecrack.glb',
    subtitle: '当代双层 Low-E 玻璃 × 苏式岁寒冰裂纹木格花窗',
    mechanicsTitle: '节能幕墙与传统冰裂散射光影融合',
    mechanicsNote:
      '将传统手工艺拼榫的冰裂纹花窗作为内遮阳格栅嵌入现代断桥隔热幕墙之中，夏季削减逾 40% 太阳直射得热，同时在极简白墙与实木地面上洒下碎玉般的诗意日影。',
    treatiseQuote: '「冰裂纹窗，岁寒裂冰之象也；不求方正规整，而自有天然疏朗之韵。」',
    treatiseCite: '明 · 计成《园冶 · 装折》',
    interiorEcho:
      '同一扇苏式冰裂纹花窗已内置于「方寸筑屿」，可一键镶入你的当代小户型西墙实时推演二十四节气日影。',
  },
  jd_vault: {
    mode: 'LAYER_EXTRACT',
    extractLayer: 'roof',
    subtitle: '江西景德镇御窑博物馆 · 朱锫以八座景德镇传统蛋形柴窑为原型',
    mechanicsTitle: '双曲抛物线薄壳红砖拱筒自承重体系',
    mechanicsNote:
      '灵感源自江西景德镇独步世界的「镇窑（蛋形柴窑）」薄壳拱体：不用外部梁柱，双曲红砖拱壳借纯粹轴向受压将荷载导至地基，拱下以半埋地空间自然形成恒温阴凉微气候，与明清御窑考古探方共生。',
    treatiseQuote: '「借景德千年蛋形柴窑之弧，以老窑残砖叠砌双曲巨拱，令当代建筑生长于古窑遗址之上。」',
    treatiseCite: '景德镇御窑博物馆建筑档案（普利兹克入围 / 亚洲建筑师协会金奖）',
    interiorEcho:
      '「拱影映水、半阴纳凉」的空间诗学，代表了江西营造基因在当代国际建筑舞台的最高绽放。',
  },
}

/**
 * Infer which YZ_* structural layer a hotspot belongs to when no explicit override exists.
 */
function inferLayerFromHotspot(hp: MonumentHotspotDto): ExtractLayerKey {
  const txt = `${hp.id} ${hp.badge} ${hp.title} ${hp.detail}`
  if (/(roof|spire|ridge|crown|eave|top|glaze|baosha|瓦|顶|檐|脊|刹|拱壳|抱厦|三滴水)/i.test(txt)) {
    return 'roof'
  }
  if (/(dg|dougong|frame|beam|pillar|col|anchen|chazhu|balcony|corridor|dragon|斗拱|铺作|柱|梁|叉手|暗层|廊|钢骨)/i.test(txt)) {
    return 'frame'
  }
  if (/(wall|niche|gate|window|curtain|brick|red|shade|墙|门|窗|龛|砖|遮阳|华红)/i.test(txt)) {
    return 'wall'
  }
  if (hp.y >= 2.05) return 'roof'
  if (hp.y >= 1.25) return 'frame'
  if (hp.y >= 0.72) return 'wall'
  return 'base'
}

/**
 * Resolve any monument + hotspot pair into a complete, museum-grade
 * isolated 3D inspection specification (never returns null!).
 */
export function resolveDetailInspection(
  monument: EraMonumentDto,
  hotspot: MonumentHotspotDto,
): DetailInspectionSpec {
  const override = CURATED_HOTSPOTS[hotspot.id]

  if (override) {
    const subj = findSubject(override.subjectCode)
    const glbUrl =
      override.mode === 'SPECIMEN'
        ? subj?.glbUrl || override.standaloneGlb || monument.glbUrl
        : monument.glbUrl

    const layer = override.extractLayer
    return {
      id: `${monument.monumentCode}::${hotspot.id}`,
      mode: override.mode,
      modeLabel:
        override.mode === 'SPECIMEN'
          ? subj
            ? '专器五层拆解独览'
            : '独立构件三维独览'
          : '整殿局部剥离独览',
      badge: hotspot.badge,
      title: hotspot.title,
      subtitle: override.subtitle,
      summary: hotspot.detail,
      glbUrl,
      deconstructSubject: subj,
      extractLayer: layer,
      extractLayerLabel: layer ? LAYER_LABELS[layer] : undefined,
      mechanicsTitle: override.mechanicsTitle,
      mechanicsNote: override.mechanicsNote,
      treatiseQuote: override.treatiseQuote,
      treatiseCite: override.treatiseCite,
      interiorEcho: override.interiorEcho,
      deconstructCode: override.deconstructCode || monument.deconstructCode || undefined,
    }
  }

  // Smart fallback: extract the exact matching YZ_* structural layer from this monument's 3D GLB!
  const inferredLayer = inferLayerFromHotspot(hotspot)
  const fallbackSubj =
    inferredLayer === 'frame' && /(斗拱|铺作|悬挑)/.test(`${hotspot.title}${hotspot.detail}`)
      ? findSubject('arch_tang_dougong')
      : undefined

  if (fallbackSubj) {
    return {
      id: `${monument.monumentCode}::${hotspot.id}`,
      mode: 'SPECIMEN',
      modeLabel: '专器五层拆解独览',
      badge: hotspot.badge,
      title: hotspot.title,
      subtitle: `${monument.eraName} · ${monument.monumentName.split('（')[0]}`,
      summary: hotspot.detail,
      glbUrl: fallbackSubj.glbUrl,
      deconstructSubject: fallbackSubj,
      mechanicsTitle: '大木铺作受力与悬挑逻辑',
      mechanicsNote: `${hotspot.detail} 借助栌斗、华拱与昂梁层层咬合，在无一钉一铆的前提下完成大跨度屋檐悬挑与柔性减震。`,
      treatiseQuote: '「凡构屋之制，皆以材为祖；柱头铺作承上启下，刚柔并济。」',
      treatiseCite: '北宋李诫《营造法式》· 潘谷西《中国建筑史》',
      interiorEcho: `此殿所体现的「${monument.dougongBadge}」法则，可同源于本平台「格物解构」台进行五层悬浮拼装体悟。`,
      deconstructCode: fallbackSubj.code,
    }
  }

  return {
    id: `${monument.monumentCode}::${hotspot.id}`,
    mode: 'LAYER_EXTRACT',
    modeLabel: '整殿局部剥离独览',
    badge: hotspot.badge,
    title: hotspot.title,
    subtitle: `${monument.eraName} · 剥离「${LAYER_LABELS[inferredLayer]}」独立观摩`,
    summary: hotspot.detail,
    glbUrl: monument.glbUrl,
    extractLayer: inferredLayer,
    extractLayerLabel: LAYER_LABELS[inferredLayer],
    mechanicsTitle: `${LAYER_LABELS[inferredLayer]} · 构造法要`,
    mechanicsNote: `${hotspot.detail} 本模型严格依「台基—墙垣—大木梁架—举折屋盖」四层规范构建，已为您单独剥离「${LAYER_LABELS[inferredLayer]}」，并可随时切换整殿金线虚影对照空间定位。`,
    treatiseQuote: `「${monument.tagline}」`,
    treatiseCite: `${monument.monumentName.split('（')[0]} · ${monument.locationLabel}`,
    interiorEcho: `承袭「${monument.materialsStruct}」之材美工巧，为当代东方空间提供尺度、光影与材质转译范本。`,
    deconstructCode: monument.deconstructCode || undefined,
  }
}

/**
 * Build a DetailInspectionSpec directly from a DECONSTRUCT_SUBJECTS code
 * (used when launching the detail inspector from RegionalAtlasView!).
 */
export function buildSpecimenInspectionByCode(
  code: string,
  parentLabel?: string,
): DetailInspectionSpec | null {
  const subj = findSubject(code)
  if (!subj) return null
  return {
    id: `specimen::${subj.code}`,
    mode: 'SPECIMEN',
    modeLabel: '专器五层拆解独览',
    badge: subj.scaleBadge,
    title: subj.name,
    subtitle: parentLabel ? `${parentLabel} · ${subj.subtitle}` : subj.subtitle,
    summary: subj.overviewDesc,
    glbUrl: subj.glbUrl,
    deconstructSubject: subj,
    mechanicsTitle: '样式雷立体烫样 · 五层榫卯法度',
    mechanicsNote: subj.overviewDesc,
    treatiseQuote: '「三分匠，七分主人；一榫一卯皆应自然水土与人间尺度。」',
    treatiseCite: `${subj.era} · 样式雷立体烫样数字馆藏`,
    interiorEcho: '拖动左侧「榫卯离合」滑轨即可逐层拆解木骨，悬停或点选各层可单独点亮对应构件并阅读法要。',
    deconstructCode: subj.code,
  }
}
