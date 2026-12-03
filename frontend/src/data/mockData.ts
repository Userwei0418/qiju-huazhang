import type {
  ArtifactDto,
  ChronicleEraDto,
  InsightsDashboardDto,
  IslandDto,
  IslandSceneJson,
  MentorAskResponseDto,
  MentorInspectResponseDto,
  MentorPatchDto,
  UserDto,
} from '@/types/api'
import { DECONSTRUCT_SUBJECTS } from '@/constants/orientalTheme'

export const MOCK_USERS: Record<'zwww' | 'admin', UserDto> = {
  zwww: {
    id: 2,
    username: 'zwww',
    nickname: '守灯筑客·Zwww',
    role: 'USER',
    inviteCode: 'QIJU2026',
    unlockedCodes: ['ming_quanyi', 'mortise_luban_lock'],
  },
  admin: {
    id: 1,
    username: 'admin',
    nickname: '司南掌院·Admin',
    role: 'ADMIN',
    inviteCode: 'SINAN001',
    unlockedCodes: DECONSTRUCT_SUBJECTS.map((s) => s.artifactCode),
  },
}

// Convert the 12 frozen Deconstruct specimens directly into ArtifactDtos with full mortiseParts
const EXPLODABLE_ARTIFACTS: ArtifactDto[] = DECONSTRUCT_SUBJECTS.map((sub, idx) => {
  const [eraPart, schoolPart] = sub.era.split('/').map((s) => s.trim())
  const cat =
    sub.groupType === 'ARCH_SECTION'
      ? 'ARCH_SECTION'
      : sub.code === 'mortise_luban_lock'
        ? 'DECOR'
        : 'FURNITURE'
  return {
    id: idx + 1,
    code: sub.artifactCode,
    name: sub.name,
    category: cat,
    era: eraPart || '明清',
    school: schoolPart || '苏作',
    glbUrl: sub.glbUrl,
    bbox: sub.bbox,
    mountableWall: false,
    puzzleLocked: true,
    unlocked: sub.artifactCode === 'ming_quanyi' || sub.artifactCode === 'mortise_luban_lock',
    summary: sub.subtitle,
    craftDetail: sub.overviewDesc,
    ttsMonologue: sub.parts[0]?.tts || sub.overviewDesc,
    mortiseParts: sub.parts.map((p) => ({
      id: p.nodeName,
      name: p.title,
      order: p.order,
      delta: p.delta,
      desc: p.desc,
      badge: p.badge,
      tts: p.tts,
      labelOffset: p.labelOffset,
    })),
    tags: [sub.scaleBadge, schoolPart || '传世营造', '榫卯可拆解'],
    useCount: 340 - idx * 14,
  }
})

type CompactAssetTuple = [
  code: string,
  name: string,
  category: string,
  era: string,
  school: string,
  bbox: [number, number, number],
  mountableWall: boolean,
  summary: string,
  tags: string[],
  useCount: number,
]

const ADDITIONAL_ASSET_TUPLES: CompactAssetTuple[] = [
  // 2.1 Windows, Doors & Moon-Gate Partition (10)
  ['win_icecrack', '苏式冰裂纹木格漏窗', 'WINDOW', '明清', '苏作', [1.92, 1.56, 0.06], true, 'Voronoi 裂冰多边形格心拼榫，申时斜阳洒下碎玉光斑。', ['漏窗借景', '冰裂光影'], 356],
  ['win_begonia', '江南海棠步步锦花窗', 'WINDOW', '明清', '苏作', [1.92, 1.56, 0.06], true, '四瓣海棠开光配直横步步锦格条，曲直相映意趣盎然。', ['海棠开光', '步步生锦'], 268],
  ['win_song_lattice', '宋式密直棂上支摘窗', 'WINDOW', '两宋', '苏作', [1.92, 1.56, 0.28], true, '《营造法式》密直棂，上扇外支避雨纳风，投射琴弦日影。', ['营造法式', '上支下摘'], 284],
  ['win_wanzi_fret', '明清万字不到头吉祥花窗', 'WINDOW', '明清', '京作', [1.92, 1.56, 0.06], true, '连续卍字回旋几何木棂，寓意福寿绵延不断。', ['万字回纹', '京作吉庆'], 219],
  ['win_turtle_hex', '锦地龟背六角攒斗漏窗', 'WINDOW', '明清', '徽派', [1.92, 1.56, 0.06], true, '蜂巢正六边形三向榫精密攒接，刚度极高且寓意长寿安康。', ['龟背六角', '徽派攒斗'], 206],
  ['win_moon_round', '姑苏满月套梅花圆洞窗', 'WINDOW', '明清', '苏作', [1.92, 1.56, 0.08], true, '外方内圆月洞镶五瓣寒梅棂条，框取庭竹恰如宋人团扇小品。', ['满月团扇', '寒梅框景'], 248],
  ['win_guang_manzhou', '广作岭南五彩套色满洲窗', 'WINDOW', '明清', '广作', [1.92, 1.56, 0.07], true, '胭脂红、宝蓝、琥珀黄套色琉璃芯，日照时为室内染上斑斓五彩光韵！', ['五彩琉璃', '西关满洲窗'], 312],
  ['win_tang_pozi', '盛唐朱漆三棱破子直棂窗', 'WINDOW', '盛唐', '晋作', [1.92, 1.56, 0.08], true, '佛光寺唐代祖制三棱截面朱红木棂，雄浑疏朗、古意凛然。', ['佛光寺制', '破子直棂'], 194],
  ['door_gefan_four', '宋明四抹头绦环板隔扇门', 'WINDOW', '两宋', '苏作', [1.80, 2.20, 0.08], true, '四扇对开透光格心与浮雕裙板隔扇，贯通室内外庭院清风。', ['四抹隔扇', '通透轩敞'], 235],
  ['partition_moon_gate', '室内博古满月洞门框景隔断', 'WINDOW', '明清', '苏作', [2.20, 2.15, 0.32], false, '独立落地满月圆洞连两侧博古格，无需砌墙即可在大开间造出“移步换景”！', ['落地圆洞', '大开间造景'], 292],

  // 2.2 Qin-Han (5)
  ['era_han_low_mat', '秦汉蒲草编织筵席与朱黑漆案', 'FURNITURE', '秦汉', '楚汉漆器', [1.65, 0.44, 1.15], false, '还原中国早期席地跪坐起居形态：双层蒲草筵席配朱黑大漆矮案。', ['席地跪坐', '朱黑大漆'], 176],
  ['han_pingji_armrest', '战国秦汉三足弧形朱漆凭几', 'FURNITURE', '秦汉', '楚汉漆器', [0.78, 0.36, 0.28], false, '古人席地久坐时前凭或侧倚的弧形扶手几，“隐几而卧”典故原器。', ['隐几而卧', '三足弧几'], 148],
  ['han_boshan_censer', '西汉错金青铜仙山博山炉', 'DECOR', '秦汉', '汉代吉金', [0.26, 0.34, 0.26], false, '炉盖铸海上仙山层峦叠嶂，焚香时烟自山隙袅袅而出；支持自动登案。', ['错金博山', '案头仙雾'], 192],
  ['han_lianhe_drum', '楚汉漆绘虎座凤架悬鼓摆件', 'DECOR', '秦汉', '楚文化漆木', [0.68, 0.86, 0.32], false, '双虎伏地为座、双凤昂首背靠悬鼓，朱黑金彩浪漫瑰丽，镇厅重器。', ['虎座凤鼓', '楚风浪漫'], 162],
  ['han_eating_an', '汉代蹄足朱漆食案配羽觞耳杯', 'FURNITURE', '秦汉', '汉代漆作', [0.92, 0.26, 0.54], false, '“举案齐眉”典故中的承盘矮足朱漆食案，上陈双耳漆羽觞酒杯。', ['举案齐眉', '羽觞耳杯'], 154],

  // 2.3 Tang (5)
  ['tang_box_bed', '盛唐朱漆描金壶门箱形床榻', 'FURNITURE', '盛唐', '长安官作', [1.88, 0.52, 1.06], false, '正仓院与敦煌壁画同款唐代高型壶门箱床，见证跪坐向垂足过渡关键期。', ['壶门箱床', '正仓院遗风'], 184],
  ['tang_crescent_stool', '唐代螺钿宝相花月牙坐墩', 'FURNITURE', '盛唐', '长安螺钿', [0.52, 0.44, 0.40], false, '《宫乐图》仕女同款弧形月牙墩，黑漆嵌五彩夜光螺钿宝相团花。', ['宫乐图同款', '螺钿宝相'], 172],
  ['tang_sancai_camel', '唐三彩胡人载乐骆驼博古件', 'DECOR', '盛唐', '洛阳三彩窑', [0.42, 0.52, 0.22], false, '黄绿白三彩流釉淋漓，骆驼背负丝路乐舞胡俑；移至几案自动登台清供。', ['丝路气象', '案头博古'], 205],
  ['tang_pipa_stand', '盛唐螺钿五弦曲颈琵琶连立架', 'DECOR', '盛唐', '丝路乐器', [0.44, 1.08, 0.36], false, '捍拨饰迦陵频伽神鸟纹样的传世五弦琵琶斜倚红木立架，诗乐风流。', ['五弦琵琶', '霓裳羽衣'], 198],
  ['tang_bronze_mirror', '盛唐海兽葡萄铜镜连宝座镜台', 'DECOR', '盛唐', '扬州金工', [0.36, 0.48, 0.24], false, '高浮雕瑞兽葡萄白铜圆镜斜架于雕花镜台之上，可置于拔步床廊几或条案。', ['海兽葡萄镜', '梳妆清供'], 166],

  // 2.4 Song (7)
  ['song_guqin_table', '宋制仲尼式断纹古琴配琴砖卓', 'FURNITURE', '两宋', '宋代文人制', [1.48, 0.78, 0.54], false, '蛇腹断纹黑漆仲尼古琴安放于中空共鸣琴砖专用琴桌之上，清音绕梁。', ['仲尼古琴', '共鸣琴桌'], 262],
  ['song_rose_chair', '宋式细圆材横棂玫瑰文椅', 'FURNITURE', '两宋', '苏作', [0.58, 0.86, 0.48], false, '矮靠背直交细圆材如折枝玫瑰，轻巧通透不挡视线，最适现代小书房临窗设座。', ['玫瑰文椅', '小户型首选'], 244],
  ['song_tea_whisk_set', '宋代兔毫建盏汤瓶茶筅点茶席', 'DECOR', '两宋', '建窑/官作', [0.48, 0.24, 0.32], false, '《大观茶论》点茶全席：乌金兔毫盏、执壶汤瓶与百本竹茶筅；自动吸附登案！', ['宋韵点茶', '自动登案'], 276],
  ['song_incense_stand', '宋式五足梅花高香几配哥窑炉', 'FURNITURE', '两宋', '苏作/哥窑', [0.44, 0.92, 0.44], false, '参考宋徽宗《听琴图》修长五足香几，顶承金丝铁线哥窑双耳炉。', ['听琴图同款', '焚香雅事'], 228],
  ['song_scroll_rack', '宋代斑竹画斗与山水手卷缸', 'DECOR', '两宋', '江南竹作', [0.38, 0.68, 0.38], false, '湘妃斑竹攒接方形画斗，内插数轴绢本立轴画杆，置于书案之畔书卷盈室。', ['斑竹画斗', '书斋伴侣'], 188],
  ['celadon_vase', '汝窑天青釉胆瓶斜梅清供', 'DECOR', '两宋', '汝官窑', [0.28, 0.52, 0.22], false, '玛瑙入釉凝成雨过天青色，斜插疏影寒梅一枝；移至案面自动登案清供。', ['雨过天青', '自动登案'], 295],
  ['song_ding_lotus', '定窑白釉刻花荷口碗水培睡莲', 'DECOR', '两宋', '曲阳定窑', [0.34, 0.22, 0.34], false, '温润象牙白定瓷荷叶口浅盂浮养碗莲浮萍；移至茶台画案自动登案。', ['定窑白瓷', '一碗清荷'], 214],

  // 2.5 Ming-Qing Hardwood (8)
  ['qiaotou_table', '明式翘头长条供案', 'FURNITURE', '明清', '苏作', [1.56, 0.84, 0.44], false, '案面两端飞翘如古建翼角，一木连做抹头，最宜依墙承托胆瓶盆景与悬画呼应。', ['飞檐翘头', '玄关镇案'], 248],
  ['luohan_bed', '宋韵三屏风独板罗汉床', 'FURNITURE', '明清', '苏作', [1.92, 0.78, 0.92], false, '三面阶梯式黄花梨独板围子，中设小炕几，可待客对茗亦可曲肱听雨小憩。', ['三屏罗汉床', '坐卧两宜'], 232],
  ['duobaoge_shelf', '错落博古多宝格书架', 'FURNITURE', '明清', '京作/苏作', [1.08, 1.96, 0.32], false, '黄金比例错落分割格位，计白当黑、虚实相生，可贴墙收纳亦可作通透隔断。', ['计白当黑', '博古收纳'], 271],
  ['screen_silk', '三扇素绢青绿山水折屏', 'FURNITURE', '明清', '苏作', [1.32, 1.78, 0.28], false, '胡桃细框绷半透宣绢淡染青绿远山，《园冶》入户“障景”与座后靠山神器。', ['障景折屏', '半透素绢'], 288],
  ['ming_official_hat_chair', '明式黄花梨四出头官帽椅', 'FURNITURE', '明清', '苏作', [0.62, 1.12, 0.52], false, '搭脑与扶手四端出头舒展潇洒，高挑鹅颈与S形靠背尽显文人风骨。', ['四出头官帽', '端庄主座'], 239],
  ['ming_drum_stool', '明清紫檀海棠开光坐鼓绣墩', 'FURNITURE', '明清', '苏作', [0.40, 0.48, 0.40], false, '仿战鼓造型上下饰鼓钉，腰开四面海棠透光孔，灵巧移动不占动线。', ['坐鼓绣墩', '灵巧副座'], 196],
  ['ming_painting_cabinet', '明式万字纹亮格藏书立柜', 'FURNITURE', '明清', '苏作', [0.98, 1.88, 0.44], false, '上层三面万字纹透空亮格陈列古玩，下层对开实门藏纳典籍画卷，上虚下实。', ['亮格书柜', '上虚下实'], 212],
  ['qing_zitan_throne_screen', '京作紫檀嵌掐丝珐琅三折座屏', 'FURNITURE', '明清', '京作宫廷', [1.68, 1.62, 0.36], false, '紫檀须弥宝座式惇厚底座承托掐丝珐琅山水三扇屏心，中堂威仪庄重。', ['紫檀珐琅', '京作中堂'], 178],

  // 2.6 Heritage Lamps, Plants & Wall Scrolls (8)
  ['lantern_bamboo', '非遗东阳竹编落地宫灯', 'DECOR', '明清', '东阳竹编', [0.38, 1.52, 0.38], false, '三足木架托举细篾经纬灯笼，戌时入夜自动点亮 2700K 暖烛竹影。', ['非遗竹编', '入夜自亮'], 304],
  ['lamp_palace_hex', '明清朱穗六角流苏羊角高架宫灯', 'DECOR', '明清', '京作宫灯', [0.46, 1.76, 0.46], false, '六角攒尖飞檐木框垂挂六道朱砂丝穗，夜间绽放温润琥珀宫灯华彩。', ['六角朱穗', '入夜自亮'], 242],
  ['lamp_suzhou_silk', '苏绣团扇竹影护眼案头台灯', 'DECOR', '当代', '苏绣文创', [0.30, 0.46, 0.18], false, '真丝团扇绷面透出墨竹剪影，置于书案或边几之上自动登案点亮夜读暖光！', ['苏绣团扇', '案头夜读'], 256],
  ['taihu_bonsai', '太湖瘦石文人迎客松盆景', 'DECOR', '明清', '苏派盆景', [0.52, 0.62, 0.38], false, '白釉方盆内植瘦皱漏透太湖峰石与五针苍松；移至几案自动登案。', ['瘦皱漏透', '咫尺山林'], 236],
  ['plant_orchid_rock', '宜兴紫砂盆幽兰拳石案头清供', 'DECOR', '明清', '宜兴紫砂', [0.36, 0.44, 0.28], false, '栗色紫砂盆栽植春兰数叶配宣石一拳，室有兰香不言自芳；自动登案。', ['紫砂幽兰', '案头清芳'], 218],
  ['plant_bamboo_trough', '室内青石水钵菖蒲与潇湘竹景槽', 'DECOR', '当代', '江南造园', [1.15, 1.85, 0.36], false, '长条凿纹青石槽内植翠竹数竿与水石菖蒲，将外院竹林直接引入客厅墙隅。', ['室内竹景', '空气净化'], 249],
  ['wall_landscape_scroll', '北宋《千里江山图》青绿横披画卷', 'DECOR', '两宋', '宫廷院体', [1.56, 0.68, 0.05], true, '王希孟石青石绿山水长卷装裱横披，置入房间后自动吸附于内墙 1.72m 视平线！', ['千里江山', '自动挂墙'], 316],
  ['wall_calligraphy_plaque', '明代文徵明“室雅何须大”漆金匾联', 'DECOR', '明清', '吴门书派', [1.42, 1.28, 0.06], true, '黑漆洒金横匾配两侧行书楹联，自动贴合实墙内壁悬挂而不占地面动线！', ['室雅何须大', '自动挂墙'], 278],

  // 2.7 Modern Neo-Chinese & AI Cultural Crafts (9)
  ['modern_lounge', '当代极简亚麻休闲单椅', 'FURNITURE', '当代', '新现代东方', [0.72, 0.72, 0.70], false, '宋式侧脚圆木底座托起宽厚燕麦亚麻软包，验证古器今居零违和混搭。', ['棉麻肌理', '古今混搭'], 258],
  ['modern_cloud_sofa', '当代“云岫”燕麦棉麻三人主沙发', 'FURNITURE', '当代', '新现代东方', [2.16, 0.76, 0.92], false, '低矮宽阔云朵羽绒坐感配胡桃木挑空底框，当代年轻客厅主核心。', ['云岫主沙发', '客厅C位'], 274],
  ['modern_tea_island', '当代青石岩板配黑胡桃整木功夫茶桌', 'FURNITURE', '当代', '东方茶空间', [1.82, 0.75, 0.78], false, '微凿面青石内嵌排水茶盘与整板黑胡桃交融，可承托全套建盏点茶席与睡莲。', ['现代茶岛', '岩木共生'], 266],
  ['modern_floor_rug_ink', '水墨远山渐变羊毛编织大圆毯', 'DECOR', '当代', '织造美学', [2.20, 0.02, 2.20], false, '晕染水墨远山层叠肌理，平铺于地板 (y=0.082m) 承托沙发茶几而不触发碰撞！', ['水墨圆毯', '无碰撞平铺'], 282],
  ['ai_dunhuang_lamp', 'AI文创·敦煌藻井流光落地灯', 'AI_CRAFT', '当代', 'AI 造物工坊', [0.42, 1.50, 0.42], false, '莫高窟八角斗四藻井几何化为青绿丝绸灯罩，入夜投射藻井暖光。', ['AI造物', '敦煌藻井'], 234],
  ['ai_bronze_table', 'AI文创·青铜云雷纹胡桃木边几', 'AI_CRAFT', '当代', 'AI 造物工坊', [0.52, 0.54, 0.52], false, '黑胡桃圆几腰嵌拉丝黄铜吉金云雷回纹环，可自动承托音响或台灯。', ['AI造物', '青铜云雷'], 215],
  ['ai_sanxingdui_lamp', 'AI文创·三星堆青铜神树分形氛围灯', 'AI_CRAFT', '当代', 'AI 造物工坊', [0.48, 1.38, 0.48], false, '汲取古蜀一号青铜神树三层九枝金乌造型，枝端悬浮暖金光珠，奇幻瑰丽！', ['AI造物', '古蜀神树'], 264],
  ['ai_bluewhite_speaker', 'AI文创·元青花缠枝莲陶瓷声学音箱', 'AI_CRAFT', '当代', 'AI 造物工坊', [0.32, 0.42, 0.32], false, '景德镇高白泥苏麻离青钴料烧制共振腔体配黄铜高音号角；支持自动登案！', ['AI造物', '元青花声学'], 246],
  ['ai_mortise_cat_tree', 'AI文创·鲁班斗拱榫卯原木猫爬架', 'AI_CRAFT', '当代', 'AI 造物工坊', [0.78, 1.56, 0.68], false, '将宋代出跳斗拱化作猫咪层层跃升的剑麻跳台，全木榫卯无胶水零甲醛！', ['AI造物', '萌宠斗拱'], 289],
]

export const MOCK_ARTIFACTS: ArtifactDto[] = [
  ...EXPLODABLE_ARTIFACTS,
  ...ADDITIONAL_ASSET_TUPLES.map(([code, name, category, era, school, bbox, mountableWall, summary, tags, useCount], idx) => ({
    id: 100 + idx,
    code,
    name,
    category,
    era,
    school,
    glbUrl: `/models/${code}.glb`,
    bbox,
    mountableWall,
    puzzleLocked: false,
    unlocked: true,
    summary,
    craftDetail: summary,
    ttsMonologue: `我是${name}，源自${era}${school}工艺，愿在方寸居室中伴君朝夕。`,
    mortiseParts: [],
    tags,
    useCount,
  })),
]

export const MOCK_CHRONICLE_ERAS: ChronicleEraDto[] = [
  {
    id: 1,
    eraCode: 'QIN_HAN',
    eraName: '秦汉 · 席居高台',
    periodSpan: '公元前 221 — 公元 220 年',
    sortOrder: 1,
    archSummary: '夯土高台与抬梁木构初兴，深远直檐配朱漆梁柱、破子直棂低窗，一切尺度围绕跪坐低视点展开。',
    interiorSummary: '「席地跪坐」时代：满铺蒲草筵席，前设朱黑漆食案与羽觞耳杯，侧倚三足弧形凭几，焚错金博山炉，立虎座凤鼓。',
    postureMode: '席地跪坐（视点高度 ~0.45m）',
    signatureFeatures: ['蒲草筵席双层铺设', '三足朱漆凭几隐几而坐', '错金博山炉仙山出烟', '楚汉虎座凤架悬鼓镇室'],
    presetScene: {
      walls: [[-2.4, -2.05], [-2.4, 2.05], [2.3, 2.05], [2.3, -2.05]],
      openings: [
        { wallIndex: 0, offset: 0.5, width: 1.92, type: 'win_tang_pozi' },
        { wallIndex: 2, offset: 0.72, width: 0.95, type: 'door_open' },
      ],
      palette: 'qinhan_zhu',
      solarTerm: '秋分',
      solarHour: 15.2,
      items: [
        { uid: 'qh_1', code: 'era_han_low_mat', x: -0.35, z: -0.15, rotY: 0 },
        { uid: 'qh_2', code: 'han_boshan_censer', x: -0.12, z: -0.22, rotY: 0 },
        { uid: 'qh_3', code: 'han_pingji_armrest', x: -0.35, z: 0.65, rotY: 0 },
        { uid: 'qh_4', code: 'han_eating_an', x: 0.95, z: -0.25, rotY: -90 },
        { uid: 'qh_5', code: 'han_lianhe_drum', x: -1.35, z: -1.42, rotY: 28 },
      ],
    },
  },
  {
    id: 2,
    eraCode: 'TANG',
    eraName: '盛唐 · 宏阔壶门',
    periodSpan: '公元 618 — 907 年',
    sortOrder: 2,
    archSummary: '七铺作双下昂斗拱雄大豪迈（达柱高之半），出檐深远四米，朱漆破子直棂窗映衬盛世气象。',
    interiorSummary: '「高下并存、胡床入华」大转型：朱漆描金壶门箱床与螺钿月牙坐墩盛行，五弦琵琶与三彩载乐驼尽显丝路交融。',
    postureMode: '高榻盘坐向垂足过渡（重心 ~0.62m）',
    signatureFeatures: ['佛光寺七铺作双下昂斗拱', '朱漆描金壶门箱形床榻', '螺钿宝相花月牙坐墩', '五弦琵琶与唐三彩载乐驼'],
    presetScene: {
      walls: [[-2.45, -2.1], [-2.45, 2.1], [2.35, 2.1], [2.35, -2.1]],
      openings: [
        { wallIndex: 0, offset: 0.5, width: 1.92, type: 'win_tang_pozi' },
        { wallIndex: 2, offset: 0.72, width: 1.75, type: 'door_gefan_four' },
      ],
      palette: 'tang_jin',
      solarTerm: '春分',
      solarHour: 16.0,
      items: [
        { uid: 'tg_1', code: 'tang_box_bed', x: -0.35, z: -1.12, rotY: 0 },
        { uid: 'tg_2', code: 'tang_bronze_mirror', x: 0.18, z: -1.12, rotY: -15 },
        { uid: 'tg_3', code: 'tang_crescent_stool', x: -0.65, z: 0.32, rotY: 25 },
        { uid: 'tg_4', code: 'tang_crescent_stool', x: 0.35, z: 0.38, rotY: -30 },
        { uid: 'tg_5', code: 'tang_pipa_stand', x: 1.25, z: -1.25, rotY: -28 },
        { uid: 'tg_6', code: 'qiaotou_table', x: -1.45, z: 0.95, rotY: 90 },
        { uid: 'tg_7', code: 'tang_sancai_camel', x: -1.45, z: 0.95, rotY: 90 },
      ],
    },
  },
  {
    id: 3,
    eraCode: 'SONG',
    eraName: '两宋 · 素雅理学',
    periodSpan: '公元 960 — 1279 年',
    sortOrder: 3,
    archSummary: '李诫修《营造法式》确立材分模数，密直棂支摘窗上支下摘，粉墙竹影清疏隽永。',
    interiorSummary: '「垂足高坐」全面定型！焚香、点茶、挂画、插花「四般闲事」入室：平头画案配玫瑰文椅、仲尼古琴桌与《千里江山图》。',
    postureMode: '垂足端坐全面定型（案高 0.80m）',
    signatureFeatures: ['夹头榫平头案与霸王枨香几', '建盏汤瓶兔毫点茶全席', '仲尼断纹古琴共鸣琴桌', '北宋《千里江山图》青绿挂画'],
    presetScene: {
      walls: [[-2.35, -2.05], [-2.35, 2.05], [2.25, 2.05], [2.25, -2.05]],
      openings: [
        { wallIndex: 0, offset: 0.5, width: 1.92, type: 'win_song_lattice' },
        { wallIndex: 2, offset: 0.75, width: 0.95, type: 'door_open' },
      ],
      palette: 'tianqing',
      solarTerm: '春分',
      solarHour: 15.5,
      items: [
        { uid: 'sg_1', code: 'song_pingtouan', x: -0.55, z: -0.15, rotY: 0 },
        { uid: 'sg_2', code: 'song_tea_whisk_set', x: -0.35, z: -0.15, rotY: 0 },
        { uid: 'sg_3', code: 'celadon_vase', x: -1.02, z: -0.15, rotY: 12 },
        { uid: 'sg_4', code: 'song_rose_chair', x: -0.55, z: -0.92, rotY: 0 },
        { uid: 'sg_5', code: 'song_guqin_table', x: 0.82, z: 0.72, rotY: -90 },
        { uid: 'sg_6', code: 'song_incense_stand', x: -1.62, z: -1.42, rotY: 0 },
        { uid: 'sg_7', code: 'wall_landscape_scroll', x: -0.2, z: -1.96, rotY: 0 },
      ],
    },
  },
  {
    id: 4,
    eraCode: 'MING_QING',
    eraName: '明清 · 硬木造极',
    periodSpan: '公元 1368 — 1911 年',
    sortOrder: 4,
    archSummary: '苏式冰裂漏窗、徽派马头墙、京派垂花门与岭南五彩满洲窗百花齐放，计成《园冶》造景登峰造极。',
    interiorSummary: '黄花梨与紫檀精密榫卯臻于化境：五接圈椅、四出头官帽椅、木轴圆角柜与文徵明“室雅何须大”匾联共筑文人华堂。',
    postureMode: '苏作京作广作硬木全盛期',
    signatureFeatures: ['黄花梨圈椅与四出头官帽椅', '木轴门枢自动微倾圆角柜', '文徵明“室雅何须大”漆金匾联', '朱穗六角羊角高架宫灯'],
    presetScene: {
      walls: [[-2.45, -2.1], [-2.45, 2.1], [2.35, 2.1], [2.35, -2.1]],
      openings: [
        { wallIndex: 0, offset: 0.5, width: 1.92, type: 'win_icecrack' },
        { wallIndex: 2, offset: 0.75, width: 1.75, type: 'door_gefan_four' },
      ],
      palette: 'qiuxiang',
      solarTerm: '秋分',
      solarHour: 16.2,
      items: [
        { uid: 'mq_1', code: 'qiaotou_table', x: -0.15, z: -1.65, rotY: 0 },
        { uid: 'mq_2', code: 'taihu_bonsai', x: 0.22, z: -1.65, rotY: -8 },
        { uid: 'mq_3', code: 'wall_calligraphy_plaque', x: -0.15, z: -2.01, rotY: 0 },
        { uid: 'mq_4', code: 'ming_quanyi', x: -0.95, z: -0.45, rotY: 35 },
        { uid: 'mq_5', code: 'ming_official_hat_chair', x: 0.65, z: -0.45, rotY: -35 },
        { uid: 'mq_6', code: 'mortise_fangjiao_stand', x: -0.15, z: -0.45, rotY: 0 },
        { uid: 'mq_7', code: 'mortise_guantou_cabinet', x: 1.48, z: -1.58, rotY: 0 },
        { uid: 'mq_8', code: 'lamp_palace_hex', x: -1.78, z: -1.48, rotY: 15 },
      ],
    },
  },
  {
    id: 5,
    eraCode: 'MODERN',
    eraName: '当代 · 咫尺新中式',
    periodSpan: '21 世纪 · 古器今居活化',
    sortOrder: 5,
    archSummary: '城市紧凑户型引入五彩满洲花窗或满月框景隔断，以《中国传统色》与水墨圆毯重塑东方呼吸感。',
    interiorSummary: '云岫亚麻主沙发与青石功夫茶桌，混搭宋明单椅、三星堆青铜神树灯、元青花音箱与鲁班斗拱猫爬架，鲜活年轻！',
    postureMode: '古今无界混搭 · 人宠共居雅室',
    signatureFeatures: ['五彩满洲窗斑斓琉璃光影', '云岫棉麻沙发配水墨远山圆毯', 'AI三星堆神树灯与元青花音箱', '鲁班斗拱榫卯原木猫爬架'],
    presetScene: {
      walls: [[-2.5, -2.15], [-2.5, 2.15], [2.4, 2.15], [2.4, -2.15]],
      openings: [
        { wallIndex: 0, offset: 0.5, width: 1.92, type: 'win_guang_manzhou' },
        { wallIndex: 2, offset: 0.75, width: 0.95, type: 'door_open' },
      ],
      palette: 'mushan',
      solarTerm: '冬至',
      solarHour: 16.4,
      items: [
        { uid: 'md_1', code: 'modern_floor_rug_ink', x: -0.15, z: 0.05, rotY: 0 },
        { uid: 'md_2', code: 'modern_cloud_sofa', x: -0.15, z: -1.25, rotY: 0 },
        { uid: 'md_3', code: 'modern_tea_island', x: -0.15, z: 0.15, rotY: 0 },
        { uid: 'md_4', code: 'song_tea_whisk_set', x: -0.35, z: 0.15, rotY: 0 },
        { uid: 'md_5', code: 'ai_bluewhite_speaker', x: 0.38, z: 0.15, rotY: -20 },
        { uid: 'md_6', code: 'ming_quanyi', x: -1.45, z: 0.45, rotY: 65 },
        { uid: 'md_7', code: 'ai_sanxingdui_lamp', x: -1.68, z: -1.35, rotY: 20 },
        { uid: 'md_8', code: 'ai_mortise_cat_tree', x: 1.48, z: -1.38, rotY: -25 },
        { uid: 'md_9', code: 'wall_landscape_scroll', x: -0.15, z: -2.06, rotY: 0 },
      ],
    },
  },
]

export const DEFAULT_STUDIO_SCENE: IslandSceneJson = {
  walls: [
    [-2.35, -2.05],
    [-2.35, 2.05],
    [2.25, 2.05],
    [2.25, -2.05],
  ],
  openings: [
    { wallIndex: 0, offset: 0.5, width: 1.92, type: 'win_icecrack' },
    { wallIndex: 2, offset: 0.75, width: 0.95, type: 'door_open' },
  ],
  palette: 'tianqing',
  solarTerm: '春分',
  solarHour: 15.5,
  items: [
    { uid: 'it_1', code: 'song_pingtouan', x: -0.45, z: -0.05, rotY: 0 },
    { uid: 'it_2', code: 'ming_quanyi', x: 0.48, z: -0.82, rotY: -18 },
    { uid: 'it_3', code: 'celadon_vase', x: -0.92, z: -0.05, rotY: 15 },
    { uid: 'it_4', code: 'song_tea_whisk_set', x: -0.22, z: -0.05, rotY: 0 },
    { uid: 'it_5', code: 'lantern_bamboo', x: -1.72, z: -1.42, rotY: 12 },
    { uid: 'it_6', code: 'duobaoge_shelf', x: 0.95, z: -1.72, rotY: 0 },
    { uid: 'it_7', code: 'wall_landscape_scroll', x: -0.35, z: -1.96, rotY: 0 },
  ],
}

// 8 Curated Showcase Islands + 1 Pending Audit Island
export const MOCK_ISLANDS: IslandDto[] = [
  {
    id: 101,
    authorId: 2,
    authorName: '守灯筑客·Zwww',
    title: '89㎡次卧改造 · 宋韵点茶千里江山斋',
    subtitle: '西窗冰裂筛斜阳，北壁悬《千里江山图》，一案点茶安顿清欢',
    mode: 'FLOORPLAN_CUSTOM',
    paletteCode: 'tianqing',
    solarTerm: '春分',
    solarHour: 15.6,
    areaSqm: 18.8,
    storyNote: '18㎡北次卧改造：西侧换苏式冰裂纹花窗借竹入画，北墙悬王希孟《千里江山图》，宋式平头案上摆兔毫建盏点茶席与汝窑胆瓶。',
    auditStatus: 'PUBLISHED',
    likeCount: 286,
    forkCount: 74,
    createdAt: '2026-11-28 19:20',
    scene: {
      walls: [[-2.35, -2.0], [-2.35, 2.0], [2.35, 2.0], [2.35, -2.0]],
      openings: [
        { wallIndex: 0, offset: 0.5, width: 1.92, type: 'win_icecrack' },
        { wallIndex: 2, offset: 0.75, width: 0.95, type: 'door_open' },
      ],
      palette: 'tianqing',
      solarTerm: '春分',
      solarHour: 15.6,
      items: [
        { uid: 'i1_1', code: 'song_pingtouan', x: -0.45, z: -0.05, rotY: 0 },
        { uid: 'i1_2', code: 'ming_quanyi', x: -0.45, z: -0.88, rotY: -4 },
        { uid: 'i1_3', code: 'screen_silk', x: 1.22, z: 0.65, rotY: -36 },
        { uid: 'i1_4', code: 'celadon_vase', x: -0.92, z: -0.05, rotY: 10 },
        { uid: 'i1_5', code: 'song_tea_whisk_set', x: -0.2, z: -0.05, rotY: 0 },
        { uid: 'i1_6', code: 'lantern_bamboo', x: -1.75, z: -1.42, rotY: 0 },
        { uid: 'i1_7', code: 'wall_landscape_scroll', x: -0.25, z: -1.91, rotY: 0 },
      ],
    },
  },
  {
    id: 102,
    authorId: 3,
    authorName: '西关茗客·陈粤',
    title: '岭南西关风情 · 五彩满洲窗功夫茶厅',
    subtitle: '胭脂琥珀宝蓝琉璃洒满岩板茶岛，元青花音响低吟粤韵',
    mode: 'FLOORPLAN_CUSTOM',
    paletteCode: 'qiuxiang',
    solarTerm: '小满',
    solarHour: 16.1,
    areaSqm: 20.6,
    storyNote: '把广州老西关大屋最迷人的五彩套色满洲窗引入现代茶厅！午后阳光穿过彩色玻璃，落在青石黑胡桃茶岛与定窑睡莲碗上。',
    auditStatus: 'PUBLISHED',
    likeCount: 319,
    forkCount: 89,
    createdAt: '2026-11-29 15:40',
    scene: {
      walls: [[-2.5, -2.05], [-2.5, 2.05], [2.5, 2.05], [2.5, -2.05]],
      openings: [
        { wallIndex: 0, offset: 0.5, width: 1.92, type: 'win_guang_manzhou' },
        { wallIndex: 2, offset: 0.72, width: 1.80, type: 'door_gefan_four' },
      ],
      palette: 'qiuxiang',
      solarTerm: '小满',
      solarHour: 16.1,
      items: [
        { uid: 'i2_1', code: 'modern_tea_island', x: -0.25, z: 0.0, rotY: 0 },
        { uid: 'i2_2', code: 'song_ding_lotus', x: -0.62, z: 0.0, rotY: 0 },
        { uid: 'i2_3', code: 'ai_bluewhite_speaker', x: 0.35, z: 0.0, rotY: -20 },
        { uid: 'i2_4', code: 'ming_official_hat_chair', x: -0.25, z: -0.92, rotY: 0 },
        { uid: 'i2_5', code: 'ming_drum_stool', x: -0.65, z: 0.85, rotY: 0 },
        { uid: 'i2_6', code: 'ming_drum_stool', x: 0.25, z: 0.85, rotY: 0 },
        { uid: 'i2_7', code: 'plant_bamboo_trough', x: -1.65, z: -1.58, rotY: 0 },
        { uid: 'i2_8', code: 'wall_calligraphy_plaque', x: 0.35, z: -1.96, rotY: 0 },
      ],
    },
  },
  {
    id: 103,
    authorId: 4,
    authorName: '姑苏绣娘·沈清欢',
    title: '屋中之屋 · 明代江南千工拔步床雅寝',
    subtitle: '重现传世嫁妆千工拔步床与木轴圆角柜，羊角宫灯映海棠窗',
    mode: 'FLOORPLAN_CUSTOM',
    paletteCode: 'mushan',
    solarTerm: '霜降',
    solarHour: 19.6,
    areaSqm: 22.8,
    storyNote: '主卧采用暮山凝紫墙面，安置格物解构中亲手拼合的明代千工拔步床与木轴门圆角柜，夜晚六角流苏宫灯亮起时温暖如梦。',
    auditStatus: 'PUBLISHED',
    likeCount: 264,
    forkCount: 62,
    createdAt: '2026-11-30 20:15',
    scene: {
      walls: [[-2.65, -2.15], [-2.65, 2.15], [2.65, 2.15], [2.65, -2.15]],
      openings: [
        { wallIndex: 0, offset: 0.5, width: 1.92, type: 'win_begonia' },
        { wallIndex: 2, offset: 0.72, width: 1.80, type: 'door_gefan_four' },
      ],
      palette: 'mushan',
      solarTerm: '霜降',
      solarHour: 19.6,
      items: [
        { uid: 'i3_1', code: 'mortise_babu_bed', x: -0.45, z: -0.82, rotY: 0 },
        { uid: 'i3_2', code: 'mortise_guantou_cabinet', x: 1.55, z: -1.58, rotY: 0 },
        { uid: 'i3_3', code: 'qiaotou_table', x: 0.95, z: 1.45, rotY: 180 },
        { uid: 'i3_4', code: 'tang_bronze_mirror', x: 0.95, z: 1.45, rotY: 180 },
        { uid: 'i3_5', code: 'ming_drum_stool', x: 0.95, z: 0.78, rotY: 0 },
        { uid: 'i3_6', code: 'lamp_palace_hex', x: -1.92, z: 0.95, rotY: 25 },
      ],
    },
  },
  {
    id: 104,
    authorId: 5,
    authorName: '有猫青年·陆离',
    title: 'L形横厅 · 满月洞门框景与斗拱猫爬架之家',
    subtitle: '博古圆洞门划分玄关与云岫客厅，人坐明椅、猫跃宋代斗拱！',
    mode: 'FLOORPLAN_LSHAPE',
    paletteCode: 'tianqing',
    solarTerm: '秋分',
    solarHour: 16.3,
    areaSqm: 24.6,
    storyNote: '用室内独立博古满月洞门代替死板玄关柜，客厅铺水墨远山大圆毯，云岫棉麻沙发配AI生成的三星堆神树灯和鲁班斗拱猫爬架！',
    auditStatus: 'PUBLISHED',
    likeCount: 342,
    forkCount: 105,
    createdAt: '2026-12-01 13:20',
    scene: {
      walls: [[-2.8, -2.2], [-2.8, 2.2], [1.4, 2.2], [1.4, 0.4], [2.8, 0.4], [2.8, -2.2]],
      openings: [
        { wallIndex: 0, offset: 0.48, width: 1.92, type: 'win_moon_round' },
        { wallIndex: 1, offset: 0.52, width: 1.85, type: 'win_icecrack' },
        { wallIndex: 4, offset: 0.5, width: 0.95, type: 'door_open' },
      ],
      palette: 'tianqing',
      solarTerm: '秋分',
      solarHour: 16.3,
      items: [
        { uid: 'i4_1', code: 'partition_moon_gate', x: 1.18, z: -0.82, rotY: -90 },
        { uid: 'i4_2', code: 'modern_floor_rug_ink', x: -0.95, z: -0.15, rotY: 0 },
        { uid: 'i4_3', code: 'modern_cloud_sofa', x: -0.95, z: -1.35, rotY: 0 },
        { uid: 'i4_4', code: 'ai_bronze_table', x: -0.95, z: -0.12, rotY: 0 },
        { uid: 'i4_5', code: 'lamp_suzhou_silk', x: -0.95, z: -0.12, rotY: 15 },
        { uid: 'i4_6', code: 'modern_lounge', x: -1.85, z: 0.85, rotY: 145 },
        { uid: 'i4_7', code: 'ai_mortise_cat_tree', x: 0.25, z: 1.35, rotY: -150 },
        { uid: 'i4_8', code: 'ai_sanxingdui_lamp', x: -2.18, z: -1.45, rotY: 30 },
      ],
    },
  },
  {
    id: 105,
    authorId: 6,
    authorName: '松风琴馆·顾弦',
    title: '14㎡ 松烟丹砂 · 仲尼断纹古琴听雨寮',
    subtitle: '宋式支摘窗纳竹风，五足香几哥窑袅袅，抚琴一曲万虑皆空',
    mode: 'FLOORPLAN_TEA',
    paletteCode: 'songyan',
    solarTerm: '谷雨',
    solarHour: 14.8,
    areaSqm: 14.1,
    storyNote: '复刻宋徽宗《听琴图》极简清雅意境：一桌仲尼古琴配玫瑰文椅，侧立五足梅花高香几与斑竹画斗，悬“室雅何须大”匾联。',
    auditStatus: 'PUBLISHED',
    likeCount: 215,
    forkCount: 54,
    createdAt: '2026-12-01 18:45',
    scene: {
      walls: [[-1.95, -1.8], [-1.95, 1.8], [1.95, 1.8], [1.95, -1.8]],
      openings: [
        { wallIndex: 0, offset: 0.5, width: 1.85, type: 'win_song_lattice' },
        { wallIndex: 2, offset: 0.72, width: 0.92, type: 'door_open' },
      ],
      palette: 'songyan',
      solarTerm: '谷雨',
      solarHour: 14.8,
      items: [
        { uid: 'i5_1', code: 'song_guqin_table', x: -0.25, z: 0.05, rotY: 0 },
        { uid: 'i5_2', code: 'song_rose_chair', x: -0.25, z: -0.68, rotY: 0 },
        { uid: 'i5_3', code: 'song_incense_stand', x: -1.32, z: -1.18, rotY: 0 },
        { uid: 'i5_4', code: 'song_scroll_rack', x: 0.78, z: -1.25, rotY: -20 },
        { uid: 'i5_5', code: 'mortise_fangjiao_stand', x: 1.15, z: 0.85, rotY: 0 },
        { uid: 'i5_6', code: 'plant_orchid_rock', x: 1.15, z: 0.85, rotY: 0 },
        { uid: 'i5_7', code: 'wall_calligraphy_plaque', x: -0.15, z: -1.71, rotY: 0 },
      ],
    },
  },
  {
    id: 106,
    authorId: 7,
    authorName: '曲江词客·裴行',
    title: '盛唐缃叶 · 五弦琵琶螺钿月牙雅集轩',
    subtitle: '朱漆三棱破子窗透斜阳，壶门箱床与唐三彩载乐驼梦回长安',
    mode: 'FLOORPLAN_CUSTOM',
    paletteCode: 'tang_jin',
    solarTerm: '白露',
    solarHour: 16.8,
    areaSqm: 19.4,
    storyNote: '以敦煌壁画盛唐缃叶与赭红为主调，重现《宫乐图》螺钿月牙坐墩围坐品茗、五弦曲颈琵琶斜立的烂漫大唐气象。',
    auditStatus: 'PUBLISHED',
    likeCount: 198,
    forkCount: 41,
    createdAt: '2026-12-02 09:30',
    scene: {
      walls: [[-2.3, -2.1], [-2.3, 2.1], [2.3, 2.1], [2.3, -2.1]],
      openings: [
        { wallIndex: 0, offset: 0.5, width: 1.92, type: 'win_tang_pozi' },
        { wallIndex: 2, offset: 0.72, width: 0.95, type: 'door_open' },
      ],
      palette: 'tang_jin',
      solarTerm: '白露',
      solarHour: 16.8,
      items: [
        { uid: 'i6_1', code: 'tang_box_bed', x: -0.25, z: -1.15, rotY: 0 },
        { uid: 'i6_2', code: 'tang_crescent_stool', x: -0.75, z: 0.25, rotY: 30 },
        { uid: 'i6_3', code: 'tang_crescent_stool', x: 0.35, z: 0.25, rotY: -30 },
        { uid: 'i6_4', code: 'tang_pipa_stand', x: 1.28, z: -1.25, rotY: -35 },
        { uid: 'i6_5', code: 'qiaotou_table', x: -1.45, z: 0.85, rotY: 90 },
        { uid: 'i6_6', code: 'tang_sancai_camel', x: -1.45, z: 0.85, rotY: 90 },
        { uid: 'i6_7', code: 'lamp_palace_hex', x: 1.45, z: 1.25, rotY: 0 },
      ],
    },
  },
  {
    id: 107,
    authorId: 8,
    authorName: '新安山人·程徽',
    title: '徽州儒堂 · 龟背锦窗紫檀座屏正厅',
    subtitle: '六角攒斗龟背漏窗纳吉光，紫檀珐琅座屏前设第一把交椅',
    mode: 'FLOORPLAN_CUSTOM',
    paletteCode: 'qiuxiang',
    solarTerm: '清明',
    solarHour: 15.0,
    areaSqm: 21.2,
    storyNote: '参照皖南绩溪书香门第堂屋礼序：中堂立紫檀嵌掐丝珐琅三折座屏，前设明代黄花梨折叠交椅与万字纹亮格书柜。',
    auditStatus: 'PUBLISHED',
    likeCount: 187,
    forkCount: 38,
    createdAt: '2026-12-02 14:10',
    scene: {
      walls: [[-2.45, -2.15], [-2.45, 2.15], [2.45, 2.15], [2.45, -2.15]],
      openings: [
        { wallIndex: 0, offset: 0.5, width: 1.92, type: 'win_turtle_hex' },
        { wallIndex: 2, offset: 0.72, width: 1.80, type: 'door_gefan_four' },
      ],
      palette: 'qiuxiang',
      solarTerm: '清明',
      solarHour: 15.0,
      items: [
        { uid: 'i7_1', code: 'qing_zitan_throne_screen', x: -0.1, z: -1.55, rotY: 0 },
        { uid: 'i7_2', code: 'mortise_jiaoyi_chair', x: -0.1, z: -0.68, rotY: 0 },
        { uid: 'i7_3', code: 'mortise_fangjiao_stand', x: -0.95, z: -0.68, rotY: 0 },
        { uid: 'i7_4', code: 'taihu_bonsai', x: -0.95, z: -0.68, rotY: 0 },
        { uid: 'i7_5', code: 'ming_painting_cabinet', x: 1.48, z: -1.55, rotY: 0 },
        { uid: 'i7_6', code: 'duobaoge_shelf', x: -1.48, z: 1.45, rotY: 180 },
      ],
    },
  },
  {
    id: 108,
    authorId: 9,
    authorName: '云梦泽客·屈云',
    title: '未央漆韵 · 秦汉筵席博山焚香静思室',
    subtitle: '低视点榻榻米冥想茶室，朱黑大漆凭几与虎座凤鼓遥想汉风',
    mode: 'FLOORPLAN_TEA',
    paletteCode: 'qinhan_zhu',
    solarTerm: '冬至',
    solarHour: 15.8,
    areaSqm: 15.6,
    storyNote: '在现代日式/中式地台房间里复兴两千年前中国正统“席居”文化：卸掉高腿桌椅，席地凭几焚博山炉，空间骤显高敞宁静。',
    auditStatus: 'PUBLISHED',
    likeCount: 176,
    forkCount: 33,
    createdAt: '2026-12-02 19:50',
    scene: {
      walls: [[-2.05, -1.9], [-2.05, 1.9], [2.05, 1.9], [2.05, -1.9]],
      openings: [
        { wallIndex: 0, offset: 0.5, width: 1.88, type: 'win_wanzi_fret' },
        { wallIndex: 2, offset: 0.72, width: 0.95, type: 'door_open' },
      ],
      palette: 'qinhan_zhu',
      solarTerm: '冬至',
      solarHour: 15.8,
      items: [
        { uid: 'i8_1', code: 'era_han_low_mat', x: -0.25, z: -0.1, rotY: 0 },
        { uid: 'i8_2', code: 'han_boshan_censer', x: -0.05, z: -0.15, rotY: 0 },
        { uid: 'i8_3', code: 'han_pingji_armrest', x: -0.25, z: 0.65, rotY: 0 },
        { uid: 'i8_4', code: 'han_eating_an', x: 0.95, z: -0.2, rotY: -90 },
        { uid: 'i8_5', code: 'han_lianhe_drum', x: -1.25, z: -1.28, rotY: 25 },
      ],
    },
  },
  {
    id: 109,
    authorId: 10,
    authorName: '西湖小筑·苏白',
    title: '待审投稿 · 敦煌藻井夜读与鲁班锁研习斋',
    subtitle: '平头画案陈列六根鲁班锁，敦煌藻井落地灯伴读寒夜',
    mode: 'FLOORPLAN_CUSTOM',
    paletteCode: 'mushan',
    solarTerm: '小寒',
    solarHour: 20.2,
    areaSqm: 17.2,
    storyNote: '新设计的夜读研习书房，案头放置刚解锁的六根鲁班锁，申请入驻万家雅集群岛。',
    auditStatus: 'PENDING',
    likeCount: 24,
    forkCount: 5,
    createdAt: '2026-12-03 08:30',
    scene: {
      walls: [[-2.2, -2.0], [-2.2, 2.0], [2.1, 2.0], [2.1, -2.0]],
      openings: [
        { wallIndex: 0, offset: 0.5, width: 1.92, type: 'win_icecrack' },
        { wallIndex: 2, offset: 0.75, width: 0.95, type: 'door_open' },
      ],
      palette: 'mushan',
      solarTerm: '小寒',
      solarHour: 20.2,
      items: [
        { uid: 'i9_1', code: 'song_pingtouan', x: -0.35, z: 0.0, rotY: 0 },
        { uid: 'i9_2', code: 'mortise_luban_lock', x: -0.35, z: 0.0, rotY: 25 },
        { uid: 'i9_3', code: 'ming_quanyi', x: -0.35, z: -0.85, rotY: 5 },
        { uid: 'i9_4', code: 'ai_dunhuang_lamp', x: -1.45, z: -1.15, rotY: 15 },
      ],
    },
  },
]

export const MOCK_INSIGHTS_DASHBOARD: InsightsDashboardDto = {
  totals: {
    islands: 9,
    artifacts: 66,
    ragChunks: 86,
    kgEdges: 115,
    inspections: 582,
  },
  regionalSchools: [
    {
      regionName: '抚州流坑 · 永修',
      province: '江西',
      lng: 115.89,
      lat: 27.95,
      schoolName: '江右赣派营造与永修样式雷烫样',
      heritageCount: 298,
      representativeCraft: '丹霞红石门框 / 桐油冬瓜梁 / 清宫立体烫样',
      featureDesc: '素面青砖高耸望火墙配赣抚铁红砂石包角，孕育执掌清代皇家古建两百年的江西永修雷氏“样式雷”立体烫样绝技。',
    },
    {
      regionName: '赣州龙南 · 虔南区',
      province: '江西',
      lng: 114.79,
      lat: 24.91,
      schoolName: '赣南九井十八厅客家围屋',
      heritageCount: 226,
      representativeCraft: '糯米三合土夯墙 / 四角炮楼 / 九井十八厅',
      featureDesc: '以龙南关西新围为巅峰，外筑三合土青砖炮楼防御巨堡，内藏棋盘九井采光拔风与中轴三进宗祠。',
    },
    {
      regionName: '景德镇 · 千年瓷都',
      province: '江西',
      lng: 117.21,
      lat: 29.27,
      schoolName: '景德镇御窑雅瓷与孪生柴窑',
      heritageCount: 240,
      representativeCraft: '蛋形镇窑双曲砖拱 / 青白釉与元青花陈设器',
      featureDesc: '不用一铁一钉砌筑世界陶瓷建筑奇观蛋形柴窑，雅瓷入室点亮千年文人案头清供。',
    },
    {
      regionName: '江南太湖产区 · 苏州',
      province: '江苏',
      lng: 120.58,
      lat: 31.30,
      schoolName: '苏作家具与香山帮木作',
      heritageCount: 412,
      representativeCraft: '楔钉榫 / 千工拔步床 / 木轴圆角柜 / 冰裂满月窗',
      featureDesc: '惜木如金、格调文雅空灵，讲究线脚流转与《长物志》书卷气韵，为明式家具与园林小木作之冠。',
    },
    {
      regionName: '京畿宫廷产区 · 北京',
      province: '北京',
      lng: 116.40,
      lat: 39.90,
      schoolName: '京作造办处与四合院官式木作',
      heritageCount: 338,
      representativeCraft: '一殿一卷垂花门 / 折叠交椅 / 紫檀掐丝珐琅座屏',
      featureDesc: '气度皇家庄重、用料宽绰厚实，融汇礼制中轴与宫廷造办处金木镶嵌绝艺。',
    },
    {
      regionName: '岭南西关产区 · 广州',
      province: '广东',
      lng: 113.26,
      lat: 23.13,
      schoolName: '广作硬木与五彩满洲窗流派',
      heritageCount: 286,
      representativeCraft: '五彩套色琉璃满洲窗 / 一木连做 / 螺钿云石镶嵌',
      featureDesc: '中西海贸交汇催生五彩套色玻璃蚀刻花窗与浑厚酸枝家具，适应南国炎夏湿热气候。',
    },
    {
      regionName: '三晋五台产区 · 山西',
      province: '山西',
      lng: 112.75,
      lat: 37.68,
      schoolName: '晋作大木斗拱与鲁班暗榫流派',
      heritageCount: 315,
      representativeCraft: '佛光寺七铺作双下昂 / 六根鲁班锁 / 破子直棂窗',
      featureDesc: '完好保存中国70%以上宋辽金唐早期木构遗存，大木杠杆与家具暗榫一脉相承。',
    },
    {
      regionName: '皖南新安产区 · 徽州',
      province: '安徽',
      lng: 118.33,
      lat: 29.71,
      schoolName: '徽派四水归堂与徽州三雕',
      heritageCount: 294,
      representativeCraft: '五岳朝天马头墙 / 冬瓜梁雀替 / 龟背六角攒斗窗',
      featureDesc: '高墙窄天井热压拔风纳凉，四水归堂聚水蓄财，木雕砖雕石雕精妙绝伦。',
    },
    {
      regionName: '浙中竹木产区 · 东阳',
      province: '浙江',
      lng: 120.24,
      lat: 29.29,
      schoolName: '东阳木雕与非遗细篾宫灯',
      heritageCount: 218,
      representativeCraft: '镂空冰裂挂落花罩 / 经纬细篾落地宫灯',
      featureDesc: '白木多层叠雕玲珑剔透，竹丝细如发缕，赋予传统花罩与灯具温润呼吸感。',
    },
  ],
  paletteRanks: [
    { code: 'tianqing', name: '雨过天青 · 汝窑素白', hex: '#8FAEA8', count: 68 },
    { code: 'qiuxiang', name: '秋香竹月 · 书卷晴窗', hex: '#9BA376', count: 44 },
    { code: 'mushan', name: '暮山凝紫 · 寒潭静夜', hex: '#8D8799', count: 34 },
    { code: 'songyan', name: '松烟丹砂 · 金石沉稳', hex: '#4A5862', count: 22 },
  ],
  topArtifacts: [
    { code: 'win_icecrack', name: '苏式冰裂纹木格漏窗', era: '明清', school: '苏作', count: 356 },
    { code: 'song_pingtouan', name: '宋式夹头榫平头画案', era: '两宋', school: '苏作', count: 340 },
    { code: 'ming_quanyi', name: '明式黄花梨五接圈椅', era: '明清', school: '苏作', count: 326 },
    { code: 'wall_landscape_scroll', name: '北宋《千里江山图》横披', era: '两宋', school: '院体', count: 316 },
    { code: 'win_guang_manzhou', name: '广作岭南五彩套色满洲窗', era: '明清', school: '广作', count: 312 },
    { code: 'lantern_bamboo', name: '非遗东阳竹编落地宫灯', era: '明清', school: '浙派', count: 304 },
    { code: 'partition_moon_gate', name: '室内博古满月洞门隔断', era: '明清', school: '苏作', count: 292 },
    { code: 'ai_mortise_cat_tree', name: 'AI·鲁班斗拱榫卯猫爬架', era: '当代', school: 'AI文创', count: 289 },
  ],
  kgOverview: {
    nodes: [
      { id: 'b_cwz', name: '《长物志》· 文震亨', type: '古籍典籍', symbolSize: 48 },
      { id: 'b_yy', name: '《园冶》· 计成', type: '古籍典籍', symbolSize: 48 },
      { id: 'b_yzfs', name: '《营造法式》· 李诫', type: '古籍典籍', symbolSize: 48 },
      { id: 'a_table', name: '宋式平头画案', type: '传世器物', symbolSize: 38 },
      { id: 'a_chair', name: '明式黄花梨圈椅', type: '传世器物', symbolSize: 38 },
      { id: 'a_babu', name: '江南千工拔步床', type: '传世器物', symbolSize: 36 },
      { id: 'a_cab', name: '明式木轴圆角柜', type: '传世器物', symbolSize: 34 },
      { id: 'a_dg', name: '佛光寺七铺作斗拱', type: '传世器物', symbolSize: 38 },
      { id: 'a_hui', name: '徽派四水归堂天井', type: '传世器物', symbolSize: 36 },
      { id: 'a_manzhou', name: '岭南五彩满洲窗', type: '传世器物', symbolSize: 34 },
      { id: 'c_jts', name: '开口夹头榫', type: '榫卯工艺', symbolSize: 30 },
      { id: 'c_xds', name: '五接楔钉榫', type: '榫卯工艺', symbolSize: 30 },
      { id: 'c_bwc', name: 'S形霸王枨暗撑', type: '榫卯工艺', symbolSize: 30 },
      { id: 'c_ang', name: '双下昂跷跷板杠杆', type: '榫卯工艺', symbolSize: 32 },
      { id: 'c_luban', name: '六根鲁班十字暗榫', type: '榫卯工艺', symbolSize: 32 },
      { id: 'p_jj', name: '满月花窗 · 借景框景', type: '造景法则', symbolSize: 34 },
      { id: 'p_zj', name: '素屏月门 · 入户障景', type: '造景法则', symbolSize: 34 },
      { id: 'p_sy', name: '室雅何须大 · 留白', type: '造景法则', symbolSize: 32 },
    ],
    edges: [
      { source: 'b_cwz', target: 'p_sy', label: '卷一·室庐总论' },
      { source: 'b_cwz', target: 'a_table', label: '卷七·几榻定式' },
      { source: 'b_cwz', target: 'a_chair', label: '推崇苏作圆材' },
      { source: 'b_cwz', target: 'a_cab', label: '侧脚木枢自闭' },
      { source: 'b_yy', target: 'p_jj', label: '卷十·巧于因借' },
      { source: 'b_yy', target: 'p_zj', label: '忌开门直览' },
      { source: 'b_yy', target: 'a_hui', label: '高墙天井蓄凉' },
      { source: 'b_yzfs', target: 'a_dg', label: '材分八等铺作' },
      { source: 'b_yzfs', target: 'c_jts', label: '绰幕方入室为案' },
      { source: 'a_dg', target: 'c_ang', label: '挑出四米深檐' },
      { source: 'a_dg', target: 'c_luban', label: '十字暗卯同源' },
      { source: 'a_table', target: 'c_jts', label: '核心梁柱节点' },
      { source: 'a_chair', target: 'c_xds', label: '天圆椅圈锁合' },
      { source: 'a_babu', target: 'c_bwc', label: '屋中之屋攒接' },
      { source: 'a_manzhou', target: 'p_jj', label: '五彩琉璃染光' },
    ],
  },
}

// Dynamic geometry-aware local fallback for POST /api/mentor/inspect
export function buildLocalMentorInspect(scene: IslandSceneJson, question?: string): MentorInspectResponseDto {
  const items = scene.items || []
  const hasScreen = items.some(
    (i) => i.code === 'screen_silk' || i.code === 'partition_moon_gate' || i.code === 'qing_zitan_throne_screen',
  )
  const table = items.find(
    (i) =>
      i.code === 'song_pingtouan' ||
      i.code === 'qiaotou_table' ||
      i.code === 'song_guqin_table' ||
      i.code === 'modern_tea_island',
  )
  const chair = items.find(
    (i) =>
      i.code === 'ming_quanyi' ||
      i.code === 'song_rose_chair' ||
      i.code === 'ming_official_hat_chair' ||
      i.code === 'mortise_jiaoyi_chair' ||
      i.code === 'modern_lounge',
  )
  const hasWallArt = items.some(
    (i) => i.code === 'wall_landscape_scroll' || i.code === 'wall_calligraphy_plaque',
  )
  const hasWindow = (scene.openings || []).some((o) => o.type.startsWith('win_'))
  const hasDoor = (scene.openings || []).some((o) => o.type.startsWith('door_'))

  const defects: MentorInspectResponseDto['defects'] = []
  const patches: MentorPatchDto[] = []
  let score = 89

  if (hasDoor && !hasScreen) {
    score -= 6
    defects.push({
      code: 'DOOR_DIRECT_SIGHTLINE',
      severity: 'WARN',
      title: '入户门洞直览无遮，宜添「折屏或满月隔断」障景',
      detail: '当前入户门可一眼望穿居室纵深，依计成《园冶》造园入室之法，宜在门内斜设三扇素绢折屏或博古满月隔断，藏风聚气。',
    })
    patches.push({
      actionType: 'UPSERT_ITEM',
      uid: 'mentor_screen',
      code: 'screen_silk',
      label: '于入户内侧斜置【三扇素绢青绿山水折屏】(x=1.12, z=0.62, -32°) 成曲折障景',
      targetX: 1.12,
      targetZ: 0.62,
      targetRotY: -32,
    })
  }

  if (table && chair) {
    const dx = Math.abs(chair.x - table.x)
    const dz = Math.abs(chair.z - table.z)
    if (dx > 0.36 || dz < 0.55 || dz > 1.25) {
      score -= 5
      defects.push({
        code: 'CHAIR_TABLE_ALIGNMENT',
        severity: 'INFO',
        title: '主座与案几中轴微偏，容膝与借光角度可更从容',
        detail: `检测到主坐具与几案横向偏移 ${dx.toFixed(2)}m，宜对正案心留出 0.84m 容膝间距，使读书抚琴者左侧迎受花窗天光。`,
      })
      patches.push({
        actionType: 'UPSERT_ITEM',
        uid: chair.uid,
        code: chair.code,
        label: `将主座平滑移位归中至几案正后方（x=${table.x.toFixed(2)}, z=${(table.z - 0.84).toFixed(2)}）`,
        targetX: Number(table.x.toFixed(2)),
        targetZ: Number((table.z - 0.84).toFixed(2)),
        targetRotY: 0,
      })
    }
  }

  if (!hasWallArt) {
    patches.push({
      actionType: 'UPSERT_ITEM',
      uid: 'mentor_scroll',
      code: 'wall_landscape_scroll',
      label: '依宋人「挂画」雅事于北壁视平线 (y=1.72m) 悬置《千里江山图》青绿横披',
      targetX: 0.0,
      targetZ: -1.95,
      targetRotY: 0,
    })
  }

  const winOp = (scene.openings || []).find((o) => o.type.startsWith('win_'))
  const winDesc =
    winOp?.type === 'win_guang_manzhou'
      ? '已镶广作五彩套色满洲窗染琉璃斑斓光韵'
      : hasWindow
        ? '已设古典花窗借庭竹奇石入画'
        : '尚未开启借景花窗'

  return {
    score: Math.min(98, Math.max(74, score)),
    providerMode: 'LOCAL_HYBRID_RAG',
    sceneSummary: `已解析微缩岛拓扑：共 ${scene.walls.length} 段围合墙体 · 器物 ${items.length} 件 · ${winDesc} · 节气【${scene.solarTerm} · ${scene.solarHour.toFixed(1)}h】`,
    mentorCommentary: question
      ? `就先生所询「${question}」观之：此室古今器物尺度谐和，若依《长物志》与宋人四般闲事补足入户障景与壁上青绿挂画，则气韵贯通、神完气足。`
      : '观君所营小岛，深契文震亨《长物志》“室雅何须大”之旨。花窗纳四时日影，木器温润不躁；采纳下方微调指令即可一键驱动 3D 陈设归位！',
    defects,
    citations: [
      {
        bookTitle: '《长物志 · 卷一 · 室庐》',
        sectionTitle: '明 · 文震亨 撰',
        classicalText: '吾侪纵不能栖岩止谷，而城市之中，门庭雅洁，室庐清靓，亭台具旷士之怀，斋阁有幽人之致，皆可寄傲。',
        vernacularNote: '纵居现代城市高层公寓，只要窗明几净、留白得宜，方寸次卧亦可寄托山林旷达情怀。',
        rrfScore: 0.96,
      },
      {
        bookTitle: '《长物志 · 卷五 · 书画》',
        sectionTitle: '悬画视平与四时更替法',
        classicalText: '室中悬画，止可一轴，或横披一帧，高下合目视之平，忌满壁张挂反伤清气。',
        vernacularNote: '室内挂画贵精不贵多，于主墙 1.7m 左右视平线悬《千里江山图》或“室雅何须大”匾联一帧即境界全出。',
        rrfScore: 0.94,
      },
      {
        bookTitle: '《园冶 · 卷十 · 借景》',
        sectionTitle: '明 · 计成 撰',
        classicalText: '构园无格，借景有因……俗则屏之，嘉则收之。入门忌直览无遗，设屏借竹，虽咫尺而具千里之势。',
        vernacularNote: '以满月洞门或漏窗「收嘉景」，以素绢折屏遮挡开门直冲「屏俗视线」，先抑后扬倍增空间纵深。',
        rrfScore: 0.92,
      },
    ],
    kgGraph: {
      nodes: [
        { id: 'cur_room', name: '当前微缩雅居', type: '当前空间', symbolSize: 38 },
        { id: 'cwz', name: '《长物志·室庐书画》', type: '古籍典籍', symbolSize: 34 },
        { id: 'yuanye', name: '《园冶·借景》', type: '古籍典籍', symbolSize: 34 },
        { id: 'screen', name: '素绢折屏·障景', type: '造景法则', symbolSize: 30 },
        { id: 'scroll', name: '千里江山·壁挂', type: '传世器物', symbolSize: 30 },
        { id: 'table_chair', name: '主案正座借光', type: '传世器物', symbolSize: 30 },
      ],
      edges: [
        { source: 'cur_room', target: 'table_chair', label: '核心动线' },
        { source: 'cwz', target: 'scroll', label: '高下合目视之平' },
        { source: 'yuanye', target: 'screen', label: '入门忌直览' },
        { source: 'screen', target: 'cur_room', label: '生成调改Patch' },
        { source: 'scroll', target: 'cur_room', label: '北壁点睛' },
      ],
    },
    patches,
  }
}

export function buildLocalMentorAsk(question: string): MentorAskResponseDto {
  const q = question.trim()
  if (
    q.includes('江西') ||
    q.includes('赣') ||
    q.includes('样式雷') ||
    q.includes('烫样') ||
    q.includes('流坑') ||
    q.includes('围屋') ||
    q.includes('九井') ||
    q.includes('白鹿洞') ||
    q.includes('滕王阁')
  ) {
    return {
      answer:
        '江右（江西）传统营造在中国建筑史上兼具「民间微气候智慧」与「皇室顶层设计」双重传奇：\n1. 永修样式雷与立体烫样：九江永修雷氏八代掌案执掌清代皇家建筑逾两百年，以寸木宣纸制成可层层揭顶查验梁架斗口的「百一烫样」，正是《栖居华章》三维可拆解微缩岛的文化鼻祖；\n2. 赣派流坑红石天井院：素面水磨青砖高耸望火墙配抚吉丹霞红砂石凹肚门，窄天井（D/H≈0.42）触发热压拔风排湿，梁架施桐油本色硕大冬瓜梁；\n3. 赣南关西新围九井十八厅：1.35m 糯米红糖三合土外堡墙配四角炮楼，内辟 3×3 九口天井联动穿堂风，集家、祠、堡于一体。',
      providerMode: 'LOCAL_HYBRID_RAG',
      citations: [
        {
          bookTitle: '《样式雷图档 · 内务府烫样做法》',
          sectionTitle: '清 · 江西永修雷氏世家',
          classicalText: '凡呈览殿宇园庭，永修雷氏必依寸幅裁楠木、宣纸，自台基、柱网、梁枋至藻井逐层活榫套合，揭顶即见内里陈设毫厘不爽。',
          vernacularNote: '“一个样式雷，半部中国古建史”，古代原生立体 BIM 沙盘的巅峰之作。',
          rrfScore: 0.99,
        },
        {
          bookTitle: '《流坑董氏族谱 · 建宅营造记》',
          sectionTitle: '江右赣派民居法式',
          classicalText: '外砌素色青砖高耸望火墙，八字凹肚门框皆琢抚吉丹霞红石；堂上架硕大杉木冬瓜梁，堂前辟狭深天井凿龙虎暗渠，四水归堂而暑气自拔。',
          vernacularNote: '以被动式热压拔风与红石理水应对江西盆地酷夏梅雨。',
          rrfScore: 0.96,
        },
      ],
      kgGraph: {
        nodes: [
          { id: 'ysl', name: '永修样式雷·立体烫样', type: '造景法则', symbolSize: 38 },
          { id: 'gp', name: '赣派流坑红石天井院', type: '传世器物', symbolSize: 36 },
          { id: 'ww', name: '赣南关西新围九井十八厅', type: '传世器物', symbolSize: 36 },
          { id: 'dgl', name: '桐油硕大冬瓜梁', type: '榫卯工艺', symbolSize: 32 },
          { id: 'doc_ysl', name: '《样式雷图档》', type: '古籍典籍', symbolSize: 36 },
        ],
        edges: [
          { source: 'ysl', target: 'doc_ysl', label: '世界记忆遗产' },
          { source: 'gp', target: 'dgl', label: '江右大木本色' },
          { source: 'ww', target: 'ysl', label: '五层烫样剖解' },
        ],
      },
    }
  }
  if (q.includes('斗拱') || q.includes('下昂') || q.includes('鲁班') || q.includes('夹头榫') || q.includes('步步高') || q.includes('榫')) {
    return {
      answer:
        '中华传统大木作与小木作家具实为同源共生的力学双璧：\n1. 大木尺度：如佛光寺盛唐「七铺作双抄双下昂」，利用斜穿的「下昂」以内梁自重压住昂尾，如跷跷板杠杆般挑出四米深檐，万千卯口在地震中摩擦耗能；\n2. 家具尺度：宋式平头案的「开口夹头榫」即微缩版柱头绰幕方；明式香几的「S形霸王枨」隐于桌面之下勾挂腿腹，实现四面无横枨的空灵视觉；而明式圆角柜利用 1.5° 侧脚微倾配合纯木门轴，松手即可借重力静谧自闭！',
      providerMode: 'LOCAL_HYBRID_RAG',
      citations: [
        {
          bookTitle: '《营造法式 · 卷四 · 大木作制度》',
          sectionTitle: '宋 · 李诫 撰',
          classicalText: '凡铺作自柱头栌斗出华拱曰抄，斜施出跳下昂以挑撩檐槫，材分八等而广狭皆中规矩。',
          vernacularNote: '华拱悬挑与下昂斜向杠杆配合，构成中国古建筑屹立千年不倒的核心柔性减震骨架。',
          rrfScore: 0.98,
        },
        {
          bookTitle: '《明式家具研究 · 结构篇》',
          sectionTitle: '王世襄 著',
          classicalText: '霸王枨上托穿带、下挂腿足挂销，隐而不露；圆角柜门枢随侧脚内倾而自阖，诚千古巧思。',
          vernacularNote: '不用一颗铁钉与金属合页，纯靠三维几何互补与重力力矩解决承重与开合。',
          rrfScore: 0.95,
        },
      ],
      kgGraph: {
        nodes: [
          { id: 'yzfs', name: '《营造法式》', type: '古籍典籍', symbolSize: 36 },
          { id: 'dg', name: '七铺作双下昂', type: '榫卯工艺', symbolSize: 34 },
          { id: 'jts', name: '夹头榫与霸王枨', type: '榫卯工艺', symbolSize: 34 },
          { id: 'cab', name: '木轴自闭圆角柜', type: '传世器物', symbolSize: 32 },
          { id: 'luban', name: '六根鲁班暗榫', type: '传世器物', symbolSize: 32 },
        ],
        edges: [
          { source: 'yzfs', target: 'dg', label: '大木杠杆出跳' },
          { source: 'yzfs', target: 'jts', label: '大木入室为几案' },
          { source: 'jts', target: 'cab', label: '明式精密演化' },
          { source: 'dg', target: 'luban', label: '十字互锁原型' },
        ],
      },
    }
  }

  return {
    answer: `承蒙垂询「${q}」。依《长物志》与《园冶》法度，当代 60 件古今器物混搭切忌“满屋堆砌猪肝红”，而宜遵循「一室一主器、留白引色光」：\n• 书斋茶室可选宋式平头案或仲尼古琴桌配玫瑰文椅，壁悬《千里江山图》；\n• 年轻客厅可用云岫棉麻主沙发配水墨圆毯，点缀一把明式圈椅、一扇博古满月隔断或一盏广作五彩满洲花窗，既有现代舒适包裹，又具咫尺山林清气。`,
    providerMode: 'LOCAL_HYBRID_RAG',
    citations: [
      {
        bookTitle: '《长物志 · 卷七 · 几榻》',
        sectionTitle: '明 · 文震亨 撰',
        classicalText: '古人制几榻，虽长短广狭不齐，置之斋室，必古雅可爱……宁古无时，宁朴无巧，宁俭无俗。',
        vernacularNote: '简练隽永的比例与真实木石肌理，超越朝代与中西风格边界，与当代极简主义高度共鸣。',
        rrfScore: 0.94,
      },
      {
        bookTitle: '《园冶 · 卷一 · 兴造论》',
        sectionTitle: '明 · 计成 撰',
        classicalText: '三分匠、七分主人……巧于因借，精在体宜。',
        vernacularNote: '依据房间大小与采光方位选择花窗与主器，方为“精在体宜”。',
        rrfScore: 0.92,
      },
    ],
    kgGraph: {
      nodes: [
        { id: 'cwz', name: '《长物志》', type: '古籍典籍', symbolSize: 36 },
        { id: 'yy', name: '《园冶》', type: '古籍典籍', symbolSize: 36 },
        { id: 'jbdh', name: '一室一主器·留白', type: '造景法则', symbolSize: 32 },
        { id: 'manzhou', name: '花窗琉璃因借', type: '造景法则', symbolSize: 32 },
        { id: 'mix', name: '60器古今混搭', type: '传世器物', symbolSize: 34 },
      ],
      edges: [
        { source: 'cwz', target: 'jbdh', label: '宁朴无巧' },
        { source: 'yy', target: 'manzhou', label: '巧于因借' },
        { source: 'jbdh', target: 'mix', label: '赋能当代小家' },
        { source: 'manzhou', target: 'mix', label: '节气光影叙事' },
      ],
    },
  }
}
