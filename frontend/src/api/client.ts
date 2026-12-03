import { ref } from 'vue'
import type {
  ArtifactDto,
  AtlasLandmarkDto,
  ChronicleEraDto,
  EraMonumentDto,
  EraTectonicDto,
  ForkIslandPayload,
  ForkIslandResponseDto,
  Gen3dPayload,
  Gen3dResponseDto,
  InsightsDashboardDto,
  IslandDto,
  IslandSceneJson,
  LoginResponseDto,
  MentorAskResponseDto,
  MentorInspectResponseDto,
  SaveIslandPayload,
  UnlockArtifactResponseDto,
  UserDto,
  VernacularRegionDto,
} from '@/types/api'
import {
  ATLAS_LANDMARKS_FALLBACK,
  ERA_MONUMENTS_FALLBACK,
} from '@/constants/monumentsAndAtlasData'
import {
  ERA_TECTONICS_FALLBACK,
  VERNACULAR_REGIONS_FALLBACK,
} from '@/constants/orientalTheme'
import {
  buildLocalMentorAsk,
  buildLocalMentorInspect,
  DEFAULT_STUDIO_SCENE,
  MOCK_ARTIFACTS,
  MOCK_CHRONICLE_ERAS,
  MOCK_INSIGHTS_DASHBOARD,
  MOCK_ISLANDS,
  MOCK_USERS,
} from '@/data/mockData'

export const backendReachable = ref<boolean | null>(null)
const TOKEN_KEY = 'qiju_jwt_token'

export function getStoredToken(): string {
  return localStorage.getItem(TOKEN_KEY) || ''
}

export function setStoredToken(token: string): void {
  if (token) localStorage.setItem(TOKEN_KEY, token)
  else localStorage.removeItem(TOKEN_KEY)
}

function safeParseJson<T>(val: unknown, fallback: T): T {
  if (val === null || val === undefined) return fallback
  if (typeof val === 'string') {
    try {
      return JSON.parse(val) as T
    } catch {
      return fallback
    }
  }
  return val as T
}

function normalizeArtifact(raw: Partial<ArtifactDto> & Record<string, unknown>): ArtifactDto {
  return {
    id: Number(raw.id ?? Date.now()),
    code: String(raw.code ?? 'song_pingtouan'),
    name: String(raw.name ?? '东方传世器物'),
    category: String(raw.category ?? '屏架陈设'),
    era: String(raw.era ?? '宋明'),
    school: String(raw.school ?? '苏作'),
    glbUrl: String(raw.glbUrl ?? `/models/${raw.code}.glb`),
    bbox: safeParseJson<[number, number, number]>(raw.bbox, [0.8, 0.8, 0.6]),
    mountableWall: Boolean(raw.mountableWall ?? false),
    puzzleLocked: Boolean(raw.puzzleLocked ?? false),
    unlocked: Boolean(raw.unlocked ?? true),
    summary: String(raw.summary ?? ''),
    craftDetail: String(raw.craftDetail ?? ''),
    ttsMonologue: String(raw.ttsMonologue ?? ''),
    mortiseParts: safeParseJson(raw.mortiseParts, []),
    tags: safeParseJson<string[]>(raw.tags, []),
    useCount: Number(raw.useCount ?? 100),
  }
}

function normalizeScene(raw: unknown): IslandSceneJson {
  const parsed = safeParseJson<Partial<IslandSceneJson>>(raw, DEFAULT_STUDIO_SCENE)
  return {
    walls: Array.isArray(parsed.walls) && parsed.walls.length >= 3 ? parsed.walls : DEFAULT_STUDIO_SCENE.walls,
    openings: Array.isArray(parsed.openings) ? parsed.openings : DEFAULT_STUDIO_SCENE.openings,
    palette: parsed.palette || 'tianqing',
    solarTerm: parsed.solarTerm || '春分',
    solarHour: typeof parsed.solarHour === 'number' ? parsed.solarHour : 15.5,
    items: Array.isArray(parsed.items) ? parsed.items : [],
  }
}

function normalizeIsland(raw: Partial<IslandDto> & Record<string, unknown>): IslandDto {
  const scene = normalizeScene(raw.scene ?? raw.sceneJson)
  return {
    id: Number(raw.id ?? Date.now()),
    authorId: raw.authorId ? Number(raw.authorId) : 2,
    authorName: String(raw.authorName ?? raw.nickname ?? '守灯筑客·Zwww'),
    title: String(raw.title ?? '未命名微缩雅居'),
    subtitle: String(raw.subtitle ?? '咫尺方寸，可纳山林清风'),
    mode: String(raw.mode ?? 'FLOORPLAN_CUSTOM'),
    paletteCode: String(raw.paletteCode ?? scene.palette ?? 'tianqing'),
    solarTerm: String(raw.solarTerm ?? scene.solarTerm ?? '春分'),
    solarHour: Number(raw.solarHour ?? scene.solarHour ?? 15.5),
    areaSqm: Number(raw.areaSqm ?? 17.2),
    scene,
    storyNote: String(raw.storyNote ?? ''),
    auditStatus: String(raw.auditStatus ?? raw.status ?? 'PUBLISHED'),
    likeCount: Number(raw.likeCount ?? 0),
    forkCount: Number(raw.forkCount ?? 0),
    createdAt: String(raw.createdAt ?? '2026-12-03'),
  }
}

function normalizeEra(raw: Partial<ChronicleEraDto> & Record<string, unknown>): ChronicleEraDto {
  return {
    id: Number(raw.id ?? 1),
    eraCode: String(raw.eraCode ?? 'SONG'),
    eraName: String(raw.eraName ?? '两宋'),
    periodSpan: String(raw.periodSpan ?? ''),
    sortOrder: Number(raw.sortOrder ?? 1),
    archSummary: String(raw.archSummary ?? ''),
    interiorSummary: String(raw.interiorSummary ?? ''),
    postureMode: String(raw.postureMode ?? ''),
    signatureFeatures: safeParseJson<string[]>(raw.signatureFeatures, []),
    presetScene: normalizeScene(raw.presetScene ?? raw.presetSceneJson),
  }
}

// Local stateful copies for seamless isolated preview if backend isn't running
const localArtifacts: ArtifactDto[] = MOCK_ARTIFACTS.map((a) => ({ ...a }))
const localIslands: IslandDto[] = MOCK_ISLANDS.map((isl) => JSON.parse(JSON.stringify(isl)) as IslandDto)

async function requestApi<T>(
  path: string,
  options: RequestInit = {},
  fallbackFn: () => T | Promise<T>,
  timeoutMs = 5500,
): Promise<T> {
  const controller = new AbortController()
  const timer = window.setTimeout(() => controller.abort(), timeoutMs)

  try {
    const headers = new Headers(options.headers || {})
    if (!headers.has('Content-Type') && options.body) {
      headers.set('Content-Type', 'application/json')
    }
    const token = getStoredToken()
    if (token && !headers.has('Authorization')) {
      headers.set('Authorization', `Bearer ${token}`)
    }

    const resp = await fetch(path, {
      ...options,
      headers,
      signal: controller.signal,
    })
    window.clearTimeout(timer)

    if (!resp.ok) {
      throw new Error(`HTTP ${resp.status}`)
    }

    const json = await resp.json()
    backendReachable.value = true

    if (json && typeof json === 'object' && 'code' in json) {
      if (json.code === 200 || json.code === 0) {
        return json.data as T
      }
      throw new Error(json.message || `API code ${json.code}`)
    }
    return json as T
  } catch {
    window.clearTimeout(timer)
    if (backendReachable.value === null) {
      backendReachable.value = false
    }
    return await fallbackFn()
  }
}

export const apiClient = {
  async login(username: string, password = '123456'): Promise<LoginResponseDto> {
    return requestApi<LoginResponseDto>(
      '/api/auth/login',
      {
        method: 'POST',
        body: JSON.stringify({ username, password }),
      },
      () => {
        const key = username.toLowerCase().includes('admin') ? 'admin' : 'zwww'
        const user = { ...MOCK_USERS[key], unlockedCodes: [...MOCK_USERS[key].unlockedCodes] }
        return {
          token: `mock_jwt_${key}_2026`,
          user,
        }
      },
    )
  },

  async getMe(): Promise<UserDto> {
    return requestApi<UserDto>('/api/auth/me', { method: 'GET' }, () => {
      const token = getStoredToken()
      const key = token.includes('admin') ? 'admin' : 'zwww'
      return { ...MOCK_USERS[key], unlockedCodes: [...MOCK_USERS[key].unlockedCodes] }
    })
  },

  async getChronicleEras(): Promise<ChronicleEraDto[]> {
    const raw = await requestApi<ChronicleEraDto[]>(
      '/api/chronicle/eras',
      { method: 'GET' },
      () => MOCK_CHRONICLE_ERAS,
    )
    return (Array.isArray(raw) ? raw : MOCK_CHRONICLE_ERAS)
      .map((item) => normalizeEra(item as unknown as Partial<ChronicleEraDto> & Record<string, unknown>))
      .sort((a, b) => a.sortOrder - b.sortOrder)
  },

  async getArtifacts(params?: { category?: string; era?: string; keyword?: string }): Promise<ArtifactDto[]> {
    const qs = new URLSearchParams()
    if (params?.category && params.category !== '全部') qs.set('category', params.category)
    if (params?.era) qs.set('era', params.era)
    if (params?.keyword) qs.set('keyword', params.keyword)
    const url = `/api/artifacts${qs.toString() ? `?${qs.toString()}` : ''}`

    const raw = await requestApi<ArtifactDto[]>(url, { method: 'GET' }, () => {
      return localArtifacts.filter((a) => {
        if (params?.category && params.category !== '全部' && a.category !== params.category) return false
        if (params?.era && a.era !== params.era) return false
        if (params?.keyword) {
          const kw = params.keyword.toLowerCase()
          const match =
            a.name.toLowerCase().includes(kw) ||
            a.summary.toLowerCase().includes(kw) ||
            a.tags.some((t) => t.toLowerCase().includes(kw))
          if (!match) return false
        }
        return true
      })
    })
    return (Array.isArray(raw) ? raw : localArtifacts).map((a) =>
      normalizeArtifact(a as unknown as Partial<ArtifactDto> & Record<string, unknown>),
    )
  },

  async unlockArtifact(code: string): Promise<UnlockArtifactResponseDto> {
    return requestApi<UnlockArtifactResponseDto>(
      `/api/artifacts/${encodeURIComponent(code)}/unlock`,
      { method: 'POST' },
      () => {
        const found = localArtifacts.find((a) => a.code === code)
        if (found) {
          found.unlocked = true
          found.useCount += 1
        }
        if (!MOCK_USERS.zwww.unlockedCodes.includes(code)) {
          MOCK_USERS.zwww.unlockedCodes.push(code)
        }
        return {
          code,
          unlocked: true,
          useCount: found ? found.useCount : 216,
        }
      },
    )
  },

  async getIslands(status?: string): Promise<IslandDto[]> {
    const url = status ? `/api/islands?status=${encodeURIComponent(status)}` : '/api/islands'
    const raw = await requestApi<IslandDto[]>(url, { method: 'GET' }, () => {
      if (!status) return localIslands.filter((i) => i.auditStatus === 'PUBLISHED')
      return localIslands.filter((i) => i.auditStatus === status)
    })
    return (Array.isArray(raw) ? raw : localIslands).map((i) =>
      normalizeIsland(i as unknown as Partial<IslandDto> & Record<string, unknown>),
    )
  },

  async getIslandById(id: number): Promise<IslandDto> {
    const raw = await requestApi<IslandDto>(`/api/islands/${id}`, { method: 'GET' }, () => {
      return localIslands.find((i) => i.id === id) || localIslands[0]
    })
    return normalizeIsland(raw as unknown as Partial<IslandDto> & Record<string, unknown>)
  },

  async saveIsland(payload: SaveIslandPayload): Promise<IslandDto> {
    const raw = await requestApi<IslandDto>(
      '/api/islands',
      {
        method: 'POST',
        body: JSON.stringify(payload),
      },
      () => {
        const existingIdx = payload.id ? localIslands.findIndex((i) => i.id === payload.id) : -1
        const dto: IslandDto = {
          id: existingIdx >= 0 ? localIslands[existingIdx].id : Math.floor(200 + Math.random() * 800),
          authorName: getStoredToken().includes('admin') ? '司南掌院·Admin' : '守灯筑客·Zwww',
          title: payload.title || '方寸东方雅室',
          subtitle: payload.subtitle || '引天光竹影入室，与古器朝夕相对',
          mode: payload.mode || 'FLOORPLAN_CUSTOM',
          paletteCode: payload.paletteCode,
          solarTerm: payload.solarTerm,
          solarHour: payload.solarHour,
          areaSqm: payload.areaSqm,
          scene: JSON.parse(JSON.stringify(payload.scene)) as IslandSceneJson,
          storyNote: payload.storyNote || '',
          auditStatus: payload.publish ? 'PUBLISHED' : 'PENDING',
          likeCount: existingIdx >= 0 ? localIslands[existingIdx].likeCount : 1,
          forkCount: existingIdx >= 0 ? localIslands[existingIdx].forkCount : 0,
          createdAt: new Date().toISOString().slice(0, 16).replace('T', ' '),
        }
        if (existingIdx >= 0) {
          localIslands[existingIdx] = dto
        } else {
          localIslands.unshift(dto)
        }
        return dto
      },
    )
    return normalizeIsland(raw as unknown as Partial<IslandDto> & Record<string, unknown>)
  },

  async likeIsland(id: number): Promise<{ id: number; likeCount: number }> {
    return requestApi<{ id: number; likeCount: number }>(
      `/api/islands/${id}/like`,
      { method: 'POST' },
      () => {
        const found = localIslands.find((i) => i.id === id)
        if (found) found.likeCount += 1
        return { id, likeCount: found ? found.likeCount : 130 }
      },
    )
  },

  async forkIsland(id: number, payload: ForkIslandPayload): Promise<ForkIslandResponseDto> {
    const raw = await requestApi<ForkIslandResponseDto>(
      `/api/islands/${id}/fork`,
      {
        method: 'POST',
        body: JSON.stringify(payload),
      },
      () => {
        const src = localIslands.find((i) => i.id === id) || localIslands[0]
        src.forkCount += 1
        const walls =
          payload.targetWalls && payload.targetWalls.length >= 3
            ? payload.targetWalls
            : src.scene.walls
        const openings =
          payload.targetOpenings && payload.targetOpenings.length > 0
            ? payload.targetOpenings
            : src.scene.openings

        // Compute bounding boxes to proportionally adapt furniture into user's room
        const bounds = (pts: [number, number][]) => {
          const xs = pts.map((p) => p[0])
          const zs = pts.map((p) => p[1])
          const minX = Math.min(...xs)
          const maxX = Math.max(...xs)
          const minZ = Math.min(...zs)
          const maxZ = Math.max(...zs)
          return {
            cx: (minX + maxX) * 0.5,
            cz: (minZ + maxZ) * 0.5,
            hw: Math.max(0.8, (maxX - minX) * 0.5 - 0.45),
            hd: Math.max(0.8, (maxZ - minZ) * 0.5 - 0.45),
          }
        }
        const sb = bounds(src.scene.walls)
        const tb = bounds(walls)

        const forkedItems = src.scene.items.map((it, idx) => {
          const nx = (it.x - sb.cx) / sb.hw
          const nz = (it.z - sb.cz) / sb.hd
          return {
            ...it,
            uid: `fork_${Date.now()}_${idx}`,
            x: Number(Math.max(tb.cx - tb.hw, Math.min(tb.cx + tb.hw, tb.cx + nx * tb.hw)).toFixed(2)),
            z: Number(Math.max(tb.cz - tb.hd, Math.min(tb.cz + tb.hd, tb.cz + nz * tb.hd)).toFixed(2)),
          }
        })

        return {
          forkedScene: {
            walls: JSON.parse(JSON.stringify(walls)),
            openings: JSON.parse(JSON.stringify(openings)),
            palette: src.scene.palette,
            solarTerm: src.scene.solarTerm,
            solarHour: src.scene.solarHour,
            items: forkedItems,
          },
          sourceTitle: src.title,
          forkCount: src.forkCount,
        }
      },
    )
    return {
      ...raw,
      forkedScene: normalizeScene(raw.forkedScene),
    }
  },

  async generate3dArtifact(payload: Gen3dPayload): Promise<Gen3dResponseDto> {
    const raw = await requestApi<Gen3dResponseDto>(
      '/api/islands/gen3d',
      {
        method: 'POST',
        body: JSON.stringify(payload),
      },
      async () => {
        await new Promise((r) => setTimeout(r, 750))
        const p = payload.prompt
        let matchedCode = 'ai_dunhuang_lamp'
        if (p.includes('三星堆') || p.includes('神树')) {
          matchedCode = 'ai_sanxingdui_lamp'
        } else if (p.includes('猫') || p.includes('斗拱') || p.includes('爬架')) {
          matchedCode = 'ai_mortise_cat_tree'
        } else if (p.includes('青花') || p.includes('音箱') || p.includes('音响') || p.includes('瓷')) {
          matchedCode = 'ai_bluewhite_speaker'
        } else if (p.includes('几') || p.includes('桌') || p.includes('案') || p.includes('铜') || p.includes('回纹')) {
          matchedCode = 'ai_bronze_table'
        }
        const base =
          localArtifacts.find((a) => a.code === matchedCode) ||
          localArtifacts.find((a) => a.code === 'ai_dunhuang_lamp')!

        const customArtifact: ArtifactDto = {
          ...base,
          id: Date.now(),
          name: `AI造物 · ${payload.prompt.slice(0, 14)}`,
          summary: `依「${payload.styleTag}」美学语义生成的专属新中式三维器物（${payload.prompt}），已完成米制尺度归一化。`,
          tags: ['AI文创', payload.styleTag],
        }
        return {
          taskId: `gen3d_${Date.now()}`,
          status: 'SUCCEEDED',
          progress: 100,
          providerMode: 'PREWARM_CACHE',
          artifact: customArtifact,
        }
      },
      12000,
    )
    return {
      ...raw,
      artifact: normalizeArtifact(raw.artifact as unknown as Partial<ArtifactDto> & Record<string, unknown>),
    }
  },

  async inspectScene(scene: IslandSceneJson, question?: string): Promise<MentorInspectResponseDto> {
    return requestApi<MentorInspectResponseDto>(
      '/api/mentor/inspect',
      {
        method: 'POST',
        body: JSON.stringify({ scene, question }),
      },
      () => buildLocalMentorInspect(scene, question),
      12000,
    )
  },

  async askMentor(question: string, scene?: IslandSceneJson): Promise<MentorAskResponseDto> {
    return requestApi<MentorAskResponseDto>(
      '/api/mentor/ask',
      {
        method: 'POST',
        body: JSON.stringify({ question, scene }),
      },
      () => buildLocalMentorAsk(question),
      12000,
    )
  },

  async getInsightsDashboard(): Promise<InsightsDashboardDto> {
    const res = await requestApi<InsightsDashboardDto>(
      '/api/insights/dashboard',
      { method: 'GET' },
      () => ({
        ...MOCK_INSIGHTS_DASHBOARD,
        eraTectonics: ERA_TECTONICS_FALLBACK,
        vernacularRegions: VERNACULAR_REGIONS_FALLBACK,
      }),
    )
    return {
      ...res,
      eraTectonics:
        Array.isArray(res.eraTectonics) && res.eraTectonics.length > 0
          ? res.eraTectonics
          : ERA_TECTONICS_FALLBACK,
      vernacularRegions:
        Array.isArray(res.vernacularRegions) && res.vernacularRegions.length > 0
          ? res.vernacularRegions
          : VERNACULAR_REGIONS_FALLBACK,
    }
  },

  async getEraTectonics(): Promise<EraTectonicDto[]> {
    const raw = await requestApi<EraTectonicDto[]>(
      '/api/chronicle/tectonics',
      { method: 'GET' },
      () => ERA_TECTONICS_FALLBACK,
    )
    return Array.isArray(raw) && raw.length > 0 ? raw : ERA_TECTONICS_FALLBACK
  },

  async getVernacularRegions(): Promise<VernacularRegionDto[]> {
    const raw = await requestApi<VernacularRegionDto[]>(
      '/api/chronicle/vernacular-regions',
      { method: 'GET' },
      () => VERNACULAR_REGIONS_FALLBACK,
    )
    return Array.isArray(raw) && raw.length > 0 ? raw : VERNACULAR_REGIONS_FALLBACK
  },

  async getEraMonuments(era?: string): Promise<EraMonumentDto[]> {
    const qs = era ? `?era=${encodeURIComponent(era)}` : ''
    const fallbackFn = () =>
      era ? ERA_MONUMENTS_FALLBACK.filter((m) => m.eraCode === era) : ERA_MONUMENTS_FALLBACK
    const raw = await requestApi<EraMonumentDto[]>(
      `/api/chronicle/monuments${qs}`,
      { method: 'GET' },
      fallbackFn,
    )
    return Array.isArray(raw) && raw.length > 0
      ? [...raw].sort((a, b) => a.sortOrder - b.sortOrder || (a.subOrder ?? 1) - (b.subOrder ?? 1))
      : fallbackFn()
  },

  async getAtlasLandmarks(scope: 'CHINA' | 'JIANGXI' | 'ALL' = 'ALL'): Promise<AtlasLandmarkDto[]> {
    const qs = scope && scope !== 'ALL' ? `?scope=${encodeURIComponent(scope)}` : ''
    const fallbackFn = () =>
      scope === 'ALL'
        ? ATLAS_LANDMARKS_FALLBACK
        : ATLAS_LANDMARKS_FALLBACK.filter((item) => item.scope === scope)
    const raw = await requestApi<AtlasLandmarkDto[]>(
      `/api/atlas/landmarks${qs}`,
      { method: 'GET' },
      fallbackFn,
    )
    return Array.isArray(raw) && raw.length > 0 ? raw : fallbackFn()
  },

  async getAdminIslands(): Promise<IslandDto[]> {
    const raw = await requestApi<IslandDto[]>(
      '/api/admin/islands',
      { method: 'GET' },
      () => localIslands,
    )
    return (Array.isArray(raw) ? raw : localIslands).map((i) =>
      normalizeIsland(i as unknown as Partial<IslandDto> & Record<string, unknown>),
    )
  },

  async auditIsland(id: number, auditStatus: 'PUBLISHED' | 'REJECTED'): Promise<IslandDto> {
    const raw = await requestApi<IslandDto>(
      `/api/admin/islands/${id}/audit`,
      {
        method: 'POST',
        body: JSON.stringify({ auditStatus }),
      },
      () => {
        const found = localIslands.find((i) => i.id === id) || localIslands[0]
        found.auditStatus = auditStatus
        return found
      },
    )
    return normalizeIsland(raw as unknown as Partial<IslandDto> & Record<string, unknown>)
  },

  async evictCache(): Promise<{ evicted: boolean; timestamp: string }> {
    return requestApi<{ evicted: boolean; timestamp: string }>(
      '/api/admin/cache/evict',
      { method: 'POST' },
      () => ({
        evicted: true,
        timestamp: new Date().toLocaleString('zh-CN', { hour12: false }),
      }),
    )
  },
}
