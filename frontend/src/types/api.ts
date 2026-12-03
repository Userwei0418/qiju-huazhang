export type OpeningType =
  | 'win_icecrack'
  | 'win_begonia'
  | 'win_song_lattice'
  | 'win_wanzi_fret'
  | 'win_turtle_hex'
  | 'win_moon_round'
  | 'win_guang_manzhou'
  | 'win_tang_pozi'
  | 'door_gefan_four'
  | 'door_open'

export interface WallOpening {
  wallIndex: number
  offset: number // 0.1..0.9 normalized along wall segment
  width: number  // meters, e.g. 1.92 for windows, 1.80 for gefan door, 0.95 for open door
  type: OpeningType
}

export interface IslandItemPlacement {
  uid: string
  code: string
  x: number
  z: number
  rotY: number // degrees
  y?: number
}

export interface IslandSceneJson {
  walls: [number, number][]
  openings: WallOpening[]
  palette: string
  solarTerm: string
  solarHour: number
  items: IslandItemPlacement[]
}

export interface ApiEnvelope<T> {
  code: number
  message: string
  data: T
}

export interface UserDto {
  id: number
  username: string
  nickname: string
  role: 'USER' | 'ADMIN' | string
  inviteCode?: string
  unlockedCodes: string[]
}

export interface LoginResponseDto {
  token: string
  user: UserDto
}

export interface ChronicleEraDto {
  id: number
  eraCode: string
  eraName: string
  periodSpan: string
  sortOrder: number
  archSummary: string
  interiorSummary: string
  postureMode: string
  signatureFeatures: string[]
  presetScene: IslandSceneJson
}

export interface MortisePartDto {
  id: string
  name: string
  order: number
  delta: [number, number, number]
  desc: string
  badge?: string
  tts?: string
  labelOffset?: [number, number, number]
}

export interface ArtifactDto {
  id: number
  code: string
  name: string
  category: string
  era: string
  school: string
  glbUrl: string
  bbox: [number, number, number] // [w, h, d]
  mountableWall?: boolean
  puzzleLocked: boolean
  unlocked: boolean
  summary: string
  craftDetail: string
  ttsMonologue: string
  mortiseParts: MortisePartDto[]
  tags: string[]
  useCount: number
}

export interface UnlockArtifactResponseDto {
  code: string
  unlocked: boolean
  useCount: number
}

export interface IslandDto {
  id: number
  authorId?: number
  authorName?: string
  title: string
  subtitle: string
  mode: string
  paletteCode: string
  solarTerm: string
  solarHour: number
  areaSqm: number
  scene: IslandSceneJson
  storyNote: string
  auditStatus: 'PUBLISHED' | 'PENDING' | 'REJECTED' | string
  likeCount: number
  forkCount: number
  createdAt?: string
}

export interface SaveIslandPayload {
  id?: number | null
  title: string
  subtitle: string
  mode: string
  paletteCode: string
  solarTerm: string
  solarHour: number
  areaSqm: number
  scene: IslandSceneJson
  storyNote: string
  publish: boolean
}

export interface ForkIslandPayload {
  targetWalls?: [number, number][]
  targetOpenings?: WallOpening[]
}

export interface ForkIslandResponseDto {
  forkedScene: IslandSceneJson
  sourceTitle: string
  forkCount: number
}

export interface Gen3dPayload {
  prompt: string
  styleTag: string
}

export interface Gen3dResponseDto {
  taskId: string
  status: string
  progress: number
  providerMode: string
  artifact: ArtifactDto
}

export interface MentorDefectDto {
  code: string
  severity: 'WARN' | 'INFO' | 'CRITICAL' | string
  title: string
  detail: string
}

export interface MentorCitationDto {
  bookTitle: string
  sectionTitle: string
  classicalText: string
  vernacularNote: string
  rrfScore: number
}

export interface KgNodeDto {
  id: string
  name: string
  type: string
  symbolSize?: number
}

export interface KgEdgeDto {
  source: string
  target: string
  label: string
}

export interface KgGraphDto {
  nodes: KgNodeDto[]
  edges: KgEdgeDto[]
}

export interface MentorPatchDto {
  actionType: 'UPSERT_ITEM' | 'MOVE_ITEM' | 'ROTATE_ITEM' | 'REMOVE_ITEM' | 'CHANGE_PALETTE' | 'CHANGE_WINDOW' | string
  uid?: string
  code?: string
  label: string
  targetX?: number
  targetZ?: number
  targetRotY?: number
  value?: string
}

export interface MentorInspectResponseDto {
  score: number
  providerMode: string
  sceneSummary: string
  mentorCommentary: string
  defects: MentorDefectDto[]
  citations: MentorCitationDto[]
  kgGraph: KgGraphDto
  patches: MentorPatchDto[]
}

export interface MentorAskResponseDto {
  answer: string
  providerMode: string
  citations: MentorCitationDto[]
  kgGraph: KgGraphDto
}

export interface RegionalSchoolDto {
  regionName: string
  province: string
  lng: number
  lat: number
  schoolName: string
  heritageCount: number
  representativeCraft: string
  featureDesc: string
}

export interface PaletteRankDto {
  code: string
  name: string
  hex: string
  count: number
}

export interface TopArtifactDto {
  code: string
  name: string
  era: string
  school: string
  count: number
}

export interface EraTectonicDto {
  eraCode: string
  eraName: string
  periodSpan: string
  sortOrder: number
  modularSystem: string
  representativeMonument: string
  classicTreatise: string
  dougongHeightRatio: number
  eaveOverhangM: number
  roofPitchRatio: number
  roofCurveAlgorithm: string
  roofCurveWeights: number[]
  columnLeanPermille: number
  cornerRiseMm: number
  intercolumnarSets: number
  beamSystem: string
  postureLabel: string
  eyeHeightM: number
  windowSillM: number
  windowStyle: string
  tectonicSummary: string
}

export interface VernacularRegionDto {
  regionCode: string
  name: string
  subtitle: string
  province: string
  latitude: number
  longitude: number
  winterNoonSolarDeg: number
  summerNoonSolarDeg: number
  annualRainfallMm: number
  summerWinterDeltaC: number
  courtyardDhRatio: number
  roofSlopeDeg: number
  wallThicknessCm: number
  thermalInertiaIndex: number
  eaveOverhangM: number
  structureType: string
  wallMaterial: string
  physicsMode: string
  isJiangxiFeatured: boolean
  sortOrder: number
  accentHex: string
  linkedArtifactCode?: string | null
  climateWisdom: string
  jiangxiCulturalLink: string
}

export interface MonumentHotspotDto {
  id: string
  x: number
  y: number
  z: number
  badge: string
  title: string
  detail: string
}

export interface EraMonumentDto {
  monumentCode: string
  eraCode: string
  eraName: string
  periodSpan: string
  sortOrder: number
  subOrder: number
  buildingType: string
  monumentName: string
  locationLabel: string
  scaleSpec: string
  glbUrl: string
  bbox: [number, number, number]
  tagline: string
  archEssence: string
  materialsStruct: string
  roofBadge: string
  dougongBadge: string
  courtyardBadge: string
  deconstructCode?: string | null
  hotspots: MonumentHotspotDto[]
}

export interface KeyMetricDto {
  label: string
  value: string
}

export interface AtlasLandmarkDto {
  landmarkCode: string
  scope: 'CHINA' | 'JIANGXI' | string
  sortOrder: number
  name: string
  schoolBadge: string
  provinceOrCity: string
  locationDetail: string
  climateZone: string
  lat: number
  lng: number
  winterNoonSolarDeg: number
  summerNoonSolarDeg: number
  isJiangxi: boolean
  accentHex: string
  glbUrl: string
  physicsMode: string
  painPoint: string
  architecturalSolution: string
  culturalStory: string
  keyMetrics: KeyMetricDto[]
  deconstructCode?: string | null
}

export interface InsightsDashboardDto {
  totals: {
    islands: number
    artifacts: number
    ragChunks: number
    kgEdges: number
    inspections: number
  }
  regionalSchools: RegionalSchoolDto[]
  paletteRanks: PaletteRankDto[]
  topArtifacts: TopArtifactDto[]
  kgOverview: KgGraphDto
  eraTectonics?: EraTectonicDto[]
  vernacularRegions?: VernacularRegionDto[]
}
