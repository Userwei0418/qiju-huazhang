# 《栖居华章 —— 古器今居 · 咫尺东方》前后端统一接口契约（v1.0）

- **后端 Base URL**：`http://127.0.0.1:8380`
- **前端开发端口**：`http://127.0.0.1:5178`（Vite Proxy 将 `/api` 代理至 `http://127.0.0.1:8380`）
- **统一响应信封**：
  ```json
  { "code": 200, "message": "ok", "data": {} }
  ```

## 1. 核心 3D 场景树 JSON 结构（`IslandSceneJson`）

前后端工作台、群岛卡片与「营造司南」Agent 统一采用 Three.js 米制 **Y-Up 平面坐标 `(x, z)`**：

```json
{
  "walls": [[-2.2, -2.0], [-2.2, 2.0], [2.1, 2.0], [2.1, -2.0]],
  "openings": [
    { "wallIndex": 0, "offset": 0.5, "width": 1.92, "type": "win_icecrack" },
    { "wallIndex": 2, "offset": 0.75, "width": 0.95, "type": "door_open" }
  ],
  "palette": "tianqing",
  "solarTerm": "春分",
  "solarHour": 15.5,
  "items": [
    { "uid": "it_1", "code": "song_pingtouan", "x": -0.42, "z": -0.12, "rotY": 0 },
    { "uid": "it_2", "code": "ming_quanyi", "x": -0.34, "z": -0.88, "rotY": -8 }
  ]
}
```

## 2. REST 接口明细

### 2.1 用户与鉴权（`/api/auth`）
- `POST /api/auth/login`：`{ "username": "zwww", "password": "123456" }` -> `{ "token": "...", "user": { "id": 2, "username": "zwww", "nickname": "守灯筑客·Zwww", "role": "USER", "inviteCode": "QIJU2026", "unlockedCodes": ["ming_quanyi"] } }`
- `GET /api/auth/me`：Header `Authorization: Bearer <token>`（未带 Token 时返回默认访客上下文）

### 2.2 模块一：千秋筑脉（`/api/chronicle`）
- `GET /api/chronicle/eras` -> `[{ id, eraCode, eraName, periodSpan, sortOrder, archSummary, interiorSummary, postureMode, signatureFeatures: string[], presetScene: object }]`

### 2.3 模块二：格物解构与 3D 器物库（`/api/artifacts`）
- `GET /api/artifacts`（可选 query：`category`, `era`, `keyword`） -> `[{ id, code, name, category, era, school, glbUrl, bbox: [w,h,d], mountableWall, puzzleLocked, unlocked, summary, craftDetail, ttsMonologue, mortiseParts: [{ id, name, order, delta: [dx,dy,dz], desc }], tags: string[], useCount }]`
- `POST /api/artifacts/{code}/unlock` -> `{ "code": "ming_quanyi", "unlocked": true, "useCount": 215 }`

### 2.4 模块三 & 四：方寸筑屿 DIY 工作台与万家雅集群岛（`/api/islands`）
- `GET /api/islands`（可选 query：`status`） -> `IslandDto[]`
- `GET /api/islands/{id}` -> `IslandDto`
- `POST /api/islands`：`{ id?, title, subtitle, mode, paletteCode, solarTerm, solarHour, areaSqm, scene, storyNote, publish }` -> `IslandDto`
- `POST /api/islands/{id}/like` -> `{ "id": 1, "likeCount": 129 }`
- `POST /api/islands/{id}/fork`：`{ "targetWalls": [[x,z], ...], "targetOpenings": [...] }` -> `{ "forkedScene": IslandSceneJson, "sourceTitle": "...", "forkCount": 35 }`
- `POST /api/islands/gen3d`：`{ "prompt": "敦煌藻井纹落地灯", "styleTag": "宋明新中式" }` -> `{ "taskId": "...", "status": "SUCCEEDED", "progress": 100, "providerMode": "PREWARM_CACHE", "artifact": ArtifactDto }`

### 2.5 模块四（智能核心）：营造司南古籍 RAG Agent（`/api/mentor`）
- `POST /api/mentor/inspect`：`{ "scene": IslandSceneJson, "question"?: string }` ->
  ```json
  {
    "score": 85,
    "providerMode": "LOCAL_HYBRID_RAG",
    "sceneSummary": "...",
    "mentorCommentary": "...",
    "defects": [{ "code": "...", "severity": "WARN", "title": "...", "detail": "..." }],
    "citations": [{ "bookTitle": "《长物志》", "sectionTitle": "...", "classicalText": "...", "vernacularNote": "...", "rrfScore": 0.95 }],
    "kgGraph": {
      "nodes": [{ "id": "...", "name": "...", "type": "..." }],
      "edges": [{ "source": "...", "target": "...", "label": "..." }]
    },
    "patches": [
      { "actionType": "UPSERT_ITEM", "uid": "mentor_screen", "code": "screen_silk", "label": "...", "targetX": 1.05, "targetZ": -0.45, "targetRotY": -28 }
    ]
  }
  ```
- `POST /api/mentor/ask`：`{ "question": "什么是夹头榫与步步高赶枨？", "scene"?: IslandSceneJson }` -> `{ "answer": "...", "providerMode": "...", "citations": [...], "kgGraph": { "nodes": [...], "edges": [...] } }`

### 2.6 模块五：器脉万象数据大屏与管理端（`/api/insights` & `/api/admin`）
- `GET /api/insights/dashboard` ->
  ```json
  {
    "totals": { "islands": 4, "artifacts": 16, "ragChunks": 6, "kgEdges": 16, "inspections": 12 },
    "regionalSchools": [{ "regionName": "...", "province": "...", "lng": 120.58, "lat": 31.29, "schoolName": "...", "heritageCount": 342, "representativeCraft": "...", "featureDesc": "..." }],
    "paletteRanks": [{ "code": "tianqing", "name": "雨过天青", "hex": "#8FAEA8", "count": 48 }],
    "topArtifacts": [{ "code": "win_icecrack", "name": "苏式冰裂纹木格漏窗", "era": "明清", "school": "苏作", "count": 232 }],
    "kgOverview": { "nodes": [...], "edges": [...] }
  }
  ```
- `GET /api/admin/islands` -> `IslandDto[]`（含待审核列表）
- `POST /api/admin/islands/{id}/audit`：`{ "auditStatus": "PUBLISHED" | "REJECTED" }` -> `IslandDto`
- `POST /api/admin/cache/evict` -> `{ "evicted": true, "timestamp": "..." }`
