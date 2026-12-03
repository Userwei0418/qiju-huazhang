import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { CSS2DRenderer, CSS2DObject } from "three/addons/renderers/CSS2DRenderer.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

// ---------------------------------------------------------------------------
// 1. CULTURAL METADATA: MORTISE & TENON JOINERY + TRADITIONAL PALETTES
// ---------------------------------------------------------------------------
const MORTISE_CATALOG = {
  YZ_SongTable_01_TopPanel: {
    group: "song_table",
    shortTag: "① 攒边打槽案面",
    badge: "宋式夹头榫画案 · 案面层",
    title: "攒边打槽平头案面（楠木独板面心）",
    desc: "四框大边与抹头以 45° 格肩榫精密拍合，内侧开出通槽容纳金丝楠木独板面心；既隐去木材横茬断面，又预留约 2mm『呼吸伸缩缝』顺应江南四季干湿涨缩，历经百年不裂不翘。",
    tts: "我是宋式画案的攒边案面。匠人以四框攒边护住我温润的楠木独板面心，内留暗槽顺应四时寒暑呼吸，承载文人展卷挥毫。",
    delta: new THREE.Vector3(0, 0.34, 0),
    labelOffset: new THREE.Vector3(0.55, 0.84, 0.12),
  },
  YZ_SongTable_02_SupportBars: {
    group: "song_table",
    shortTag: "② 鸠尾走马穿带",
    badge: "宋式夹头榫画案 · 暗骨层",
    title: "三道梯形鸠尾穿带（防翘暗梁）",
    desc: "潜藏于案面底部的三根横向硬木穿带，截面呈上窄下宽梯形（燕尾鸠尾槽），一端出头、一端齐肩推入暗槽，不施一滴鱼鳔胶即可锁死宽幅板面横向弯拱。",
    tts: "我是潜藏在画案底部的三道鸠尾穿带，虽居暗处不见天日，却如脊梁般托举整张宽案，令其百年平整如初。",
    delta: new THREE.Vector3(0, 0.15, 0),
    labelOffset: new THREE.Vector3(-0.52, 0.76, 0.22),
  },
  YZ_SongTable_03_ApronSpandrels: {
    group: "song_table",
    shortTag: "③ 夹头云纹刀牙板",
    badge: "宋式夹头榫画案 · 传力层",
    title: "卷云刀牙板与牙头（源于《营造法式》绰幕方）",
    desc: "脱胎于北宋大木作梁柱间的『绰幕方』构件。长牙条两端锼出流畅卷云刀牙头，嵌夹于腿足顶端开口竖槽内，将案面荷载平顺分流至四足，兼具极强的抗横向摇晃刚度。",
    tts: "我是卷云刀牙板，源自宋代《营造法式》古建梁架智慧。我被稳稳夹持在四足顶端槽口之中，刚柔并济。",
    delta: new THREE.Vector3(0, 0.02, 0),
    labelOffset: new THREE.Vector3(0.45, 0.70, 0.28),
  },
  YZ_SongTable_04_SplitTopLegs: {
    group: "song_table",
    shortTag: "④ 开口夹头双榫足",
    badge: "宋式夹头榫画案 · 立柱层",
    title: "侧脚圆材开口夹头榫四足",
    desc: "腿足顶端开出 20mm 竖向开口夹槽咬合牙板，两侧双颊向上伸出长短双榫直透案面抹头；四足下端微向外挓（宋代建筑『侧脚』规制），立如松柏、稳若磐石。",
    tts: "我是圆材夹头榫腿足。顶端开口夹住牙头，双榫上承案面，下端依宋代大木侧脚之制微向外挓，稳立千钧。",
    delta: new THREE.Vector3(0, -0.18, 0),
    labelOffset: new THREE.Vector3(-0.74, 0.42, 0.28),
  },
  YZ_SongTable_05_SideStretchers: {
    group: "song_table",
    shortTag: "⑤ 直榫双横枨矮老",
    badge: "宋式夹头榫画案 · 锁固层",
    title: "案侧椭圆双横枨与卡子矮老",
    desc: "两侧各设上下两道直榫横枨，中间立短柱『矮老』相抵，两端造素直榫纳入腿足眼槽；正面与背面刻意不设踏枨，留出画案宽绰自在的容膝空间。",
    tts: "我是案侧双横枨与矮老，以直榫锁固前后腿足倾角，让正面敞亮无碍，便于先生临窗展卷。",
    delta: new THREE.Vector3(0, -0.30, 0),
    labelOffset: new THREE.Vector3(0.76, 0.28, 0.15),
  },

  YZ_MingChair_01_CrestRing: {
    group: "ming_chair",
    shortTag: "① 五接楔钉榫椅圈",
    badge: "明式黄花梨圈椅 · 天圆层",
    title: "五接楔钉榫椅圈（天圆扶手出头回钩）",
    desc: "整道圆弧椅圈由五段黄花梨弧木以『楔钉榫』首尾咬合，外观看似仅一道细线，内部实为阶梯搭接并插入反向方楔锁死；扶手尽端外撇回钩，供人手腕自然搭扶。",
    tts: "我是明式圈椅的五接楔钉榫椅圈，上承天圆之意。五段黄花梨弧木不用一钉，凭暗藏楔钉严丝合缝、婉转若流云。",
    delta: new THREE.Vector3(0, 0.32, 0),
    labelOffset: new THREE.Vector3(0.28, 0.90, 0.05),
  },
  YZ_MingChair_02_SBackSplat: {
    group: "ming_chair",
    shortTag: "② S形如意独板靠背",
    badge: "明式黄花梨圈椅 · 脊承层",
    title: "三弯 S 形如意云头开光靠背板",
    desc: "整块黄花梨独板刨出贴合人体胸椎与腰椎生理曲度的三弯 S 形弧线，上部透雕如意云头纹章，上端入椅圈暗槽、下端透榫入座框，被公认为古代人体工学杰作。",
    tts: "我是三弯S形靠背独板，曲率顺应人背脊骨自然起伏，中镌如意云头，久坐读书亦觉妥帖生风。",
    delta: new THREE.Vector3(0, 0.16, -0.15),
    labelOffset: new THREE.Vector3(-0.12, 0.76, 0.22),
  },
  YZ_MingChair_03_PostsAndSpindles: {
    group: "ming_chair",
    shortTag: "③ 鹅脖与镰刀联帮棍",
    badge: "明式黄花梨圈椅 · 支承层",
    title: "退后曲折鹅脖与上细下粗联帮棍",
    desc: "前立柱『鹅脖』自座面蜿蜒退后承托扶手，既免起身衣袍钩挂，又与两侧形似镰刀把的『联帮棍』形成稳固三角力学桁架。",
    tts: "我是退后鹅脖与联帮棍，一曲一直，共同撑起悬挑而出的扶手椅圈。",
    delta: new THREE.Vector3(0, 0.11, 0.09),
    labelOffset: new THREE.Vector3(0.32, 0.64, -0.14),
  },
  YZ_MingChair_04_MiteredSeat: {
    group: "ming_chair",
    shortTag: "④ 攒边软藤席心座面",
    badge: "明式黄花梨圈椅 · 地方层",
    title: "攒边打槽装棕藤软席座面（地方）",
    desc: "硬木四框格肩榫严谨方正，内绷手工编织藤席并以细竹压条收口；冬不冰骨、夏可透气，与上方浑圆椅圈共筑『天圆地方』的东方宇宙观。",
    tts: "我是攒边软藤座面，方正沉稳以应地方，内绷柔韧棕藤，四季清凉舒朗。",
    delta: new THREE.Vector3(0, -0.02, 0),
    labelOffset: new THREE.Vector3(-0.30, 0.46, -0.18),
  },
  YZ_MingChair_05_ApronAndStretchers: {
    group: "ming_chair",
    shortTag: "⑤ 券口牙子步步高枨",
    badge: "明式黄花梨圈椅 · 下架层",
    title: "壶门券口牙子与『步步高』管脚赶枨",
    desc: "座下三面施券口牙子；底部管脚枨采用前低（附踏脚牙条）、侧中、后高的『步步高赶枨』造法——既寓步步高升之吉，更巧妙错开同一腿足四面的凿眼高度，倍增木骨牢度！",
    tts: "我是步步高赶枨下架。前低侧中后高，既寓步步登高，更错开腿足四面卯眼，令木骨坚逾金石。",
    delta: new THREE.Vector3(0, -0.22, 0),
    labelOffset: new THREE.Vector3(0.28, 0.18, -0.20),
  },
};

const PALETTES = {
  tianqing: {
    name: "雨过天青",
    primary: "#8FAEA8",
    secondary: "#EAE5DB",
    rug: "#C9C0B1",
    quote: "「雨过天青云破处，这般颜色做将来。」—— 汝窑天青配宣纸素白，清雅不腻。",
  },
  qiuxiang: {
    name: "秋香竹月",
    primary: "#9BA376",
    secondary: "#EFECE1",
    rug: "#CFC5AE",
    quote: "「金风玉露一相逢，便胜却人间无数。」—— 秋香绿映翠竹斜阳，温润书卷气。",
  },
  mushan: {
    name: "暮山凝紫",
    primary: "#8D8799",
    secondary: "#ECE8E4",
    rug: "#C6BFB9",
    quote: "「潦水尽而寒潭清，烟光凝而暮山紫。」—— 暮山紫灰配黄花梨暖木，静谧深远。",
  },
  songyan: {
    name: "松烟丹砂",
    primary: "#4A5862",
    secondary: "#EFE9DC",
    rug: "#C2B8A6",
    quote: "「松烟入墨，丹砂点印。」—— 苍劲松烟黛色衬托金丝楠与朱砂印泥，沉稳大气。",
  },
};

const SHICHEN_NAMES = [
  [5, 7, "卯时 · 旭日初升"],
  [7, 9, "辰时 · 宿雾初收"],
  [9, 11, "巳时 · 竹影渐高"],
  [11, 13, "午时 · 日正中天"],
  [13, 15, "未时 · 晴窗暖风"],
  [15, 17, "申时 · 斜阳穿窗"],
  [17, 19, "酉时 · 暮色微醺"],
  [19, 21, "戌时 · 华灯夜读"],
  [21, 24, "亥时 · 霁月清辉"],
];

// ---------------------------------------------------------------------------
// 2. PROCEDURAL SEAMLESS MICRO-TEXTURES (Wood Grain, Rattan Weave, Xuan Paper)
// ---------------------------------------------------------------------------
function makeWoodGrainTexture(baseHex, streakHex) {
  const c = document.createElement("canvas");
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext("2d");
  ctx.fillStyle = baseHex;
  ctx.fillRect(0, 0, 512, 512);
  ctx.strokeStyle = streakHex;
  for (let i = 0; i < 220; i++) {
    ctx.globalAlpha = 0.04 + (i % 7) * 0.012;
    ctx.lineWidth = 1 + (i % 3);
    const x = (i * 19) % 512;
    ctx.beginPath();
    for (let y = 0; y <= 512; y += 32) {
      const wave = Math.sin(y * 0.02 + i * 0.7) * 6;
      if (y === 0) ctx.moveTo(x + wave, y);
      else ctx.lineTo(x + wave, y);
    }
    ctx.stroke();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeRattanTexture() {
  const c = document.createElement("canvas");
  c.width = 256;
  c.height = 256;
  const ctx = c.getContext("2d");
  ctx.fillStyle = "#B89356";
  ctx.fillRect(0, 0, 256, 256);
  const step = 16;
  for (let y = 0; y < 256; y += step) {
    for (let x = 0; x < 256; x += step) {
      const alt = ((x + y) / step) % 2 === 0;
      ctx.fillStyle = alt ? "#C9A567" : "#9E7A40";
      ctx.fillRect(x + 1, y + 1, step - 2, step - 2);
      ctx.strokeStyle = "rgba(60,38,14,0.28)";
      ctx.strokeRect(x + 0.5, y + 0.5, step - 1, step - 1);
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(6, 6);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// ---------------------------------------------------------------------------
// 3. THREE.JS SCENE, RENDERER, SHADOWS & CONTROLS
// ---------------------------------------------------------------------------
const wrap = document.getElementById("canvas-wrap");
const labelLayer = document.getElementById("label-layer");

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
wrap.appendChild(renderer.domElement);

const labelRenderer = new CSS2DRenderer();
labelRenderer.setSize(window.innerWidth, window.innerHeight);
labelLayer.appendChild(labelRenderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color("#12181d");
scene.fog = new THREE.FogExp2("#12181d", 0.022);

const pmrem = new THREE.PMREMGenerator(renderer);
const roomEnv = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = roomEnv;
scene.environmentIntensity = 0.42;

const camera = new THREE.PerspectiveCamera(34, window.innerWidth / window.innerHeight, 0.1, 80);
camera.position.set(6.4, 4.8, 7.9);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.target.set(-0.15, 1.02, 0.05);
controls.minDistance = 2.1;
controls.maxDistance = 16.5;
controls.maxPolarAngle = Math.PI * 0.485;

// Real-time Solar Directional Light (4096x4096 crisp lattice shadow projection!)
const sunLight = new THREE.DirectionalLight(0xffe4b8, 3.6);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(4096, 4096);
sunLight.shadow.camera.near = 1.0;
sunLight.shadow.camera.far = 22.0;
const dCam = 4.6;
sunLight.shadow.camera.left = -dCam;
sunLight.shadow.camera.right = dCam;
sunLight.shadow.camera.top = dCam;
sunLight.shadow.camera.bottom = -dCam;
sunLight.shadow.bias = -0.00035;
sunLight.shadow.normalBias = 0.012;
scene.add(sunLight);
scene.add(sunLight.target);
sunLight.target.position.set(-0.2, 0.65, -0.05);

// Hemisphere sky/ground ambient + Warm Bamboo Palace Lantern PointLight
const hemiLight = new THREE.HemisphereLight(0xcfe2ff, 0x3b2c20, 0.55);
scene.add(hemiLight);

// 3D position of YZ_Lantern_Bamboo in Y-up glTF: Blender (-1.72, 1.46, 1.34) -> Three (-1.72, 1.34, -1.46)
const lanternLight = new THREE.PointLight(0xff9d42, 0.6, 5.5, 1.6);
lanternLight.position.set(-1.72, 1.34, -1.46);
lanternLight.castShadow = true;
lanternLight.shadow.bias = -0.0008;
scene.add(lanternLight);

// Subtle museum rim light on the 24 Solar Terms Brass Plinth
const rimLight = new THREE.SpotLight(0xffdfb0, 1.6, 18, Math.PI * 0.35, 0.6, 1.2);
rimLight.position.set(4.5, 5.5, 6.5);
scene.add(rimLight);

// ---------------------------------------------------------------------------
// 4. LOAD BLENDER-EXPORTED GLB & BIND INTERACTIVE SUB-ASSEMBLIES
// ---------------------------------------------------------------------------
const state = {
  mode: "overview", // overview | song_table | ming_chair
  explodeProgress: 0,
  targetExplode: 0,
  solarTermDecl: 0, // degrees (-23.4 .. +23.4)
  solarHour: 15.5,
  autoPlaySun: false,
  activeWindow: "YZ_Win_IceCrack",
  activePalette: "tianqing",
  selectedPartName: null,
  mentorApplied: false,
};

const refs = {
  pointerRing: null,
  windows: {},
  mortiseParts: {}, // name -> { obj, restPos, meshes, pinEl, labelObj }
  songTableRoot: null,
  mingChairRoot: null,
  songTableRestY: 0.08,
  mingChairRestY: 0.08,
  mingChairRestPos: null,
  mingChairRestRotY: 0,
  foldingScreen: null,
  screenRestPos: null,
  screenRestRotY: 0,
  tableProps: null,
  materials: {},
};

// Camera tween state
let camTween = null;
function flyCameraTo(pos, target, duration = 0.85) {
  camTween = {
    startPos: camera.position.clone(),
    endPos: pos.clone(),
    startTarget: controls.target.clone(),
    endTarget: target.clone(),
    elapsed: 0,
    duration,
  };
}

// Generic object transform tweens (for AI Mentor furniture adjustment)
const activeObjectTweens = [];
function tweenObjectTransform(obj, targetPos, targetRotY, duration = 0.9) {
  activeObjectTweens.push({
    obj,
    startPos: obj.position.clone(),
    endPos: targetPos.clone(),
    startRotY: obj.rotation.y,
    endRotY: targetRotY,
    elapsed: 0,
    duration,
  });
}

const loader = new GLTFLoader();
loader.load(
  "/assets/yingzao_study_island.glb",
  (gltf) => {
    const root = gltf.scene;
    scene.add(root);

    const nanmuTex = makeWoodGrainTexture("#7A4E29", "#4A2B13");
    const hualiTex = makeWoodGrainTexture("#7E3619", "#3F1507");
    const rattanTex = makeRattanTexture();

    root.traverse((node) => {
      if (node.isMesh) {
        node.castShadow = true;
        node.receiveShadow = true;
        const mats = Array.isArray(node.material) ? node.material : [node.material];
        mats.forEach((m) => {
          if (!m) return;
          refs.materials[m.name] = m;
          if (m.name === "YZ_Mat_FloorWood" || m.name === "YZ_Mat_SongNanmu" || m.name === "YZ_Mat_SongBurlPanel") {
            m.map = nanmuTex;
            m.needsUpdate = true;
          } else if (m.name === "YZ_Mat_MingHuanghuali") {
            m.map = hualiTex;
            m.needsUpdate = true;
          } else if (m.name === "YZ_Mat_WovenRattan") {
            m.map = rattanTex;
            m.needsUpdate = true;
          }
          if (m.name === "YZ_Mat_TranslucentSilk") {
            m.transparent = true;
            m.opacity = 0.90;
          }
        });
      }
    });

    // Bind specific architectural & interactive assemblies
    refs.pointerRing = root.getObjectByName("YZ_Compass_PointerRing");
    ["YZ_Win_IceCrack", "YZ_Win_Begonia", "YZ_Win_SongLattice"].forEach((wName) => {
      const wObj = root.getObjectByName(wName);
      if (wObj) {
        refs.windows[wName] = wObj;
        wObj.visible = wName === state.activeWindow;
      }
    });

    refs.songTableRoot = root.getObjectByName("YZ_SongTable_Root");
    refs.mingChairRoot = root.getObjectByName("YZ_MingChair_Root");
    refs.tableProps = root.getObjectByName("YZ_TableDecor_Props");
    refs.foldingScreen = root.getObjectByName("YZ_Screen_Folding");

    if (refs.songTableRoot) refs.songTableRestY = refs.songTableRoot.position.y;
    if (refs.mingChairRoot) {
      refs.mingChairRestY = refs.mingChairRoot.position.y;
      refs.mingChairRestPos = refs.mingChairRoot.position.clone();
      refs.mingChairRestRotY = refs.mingChairRoot.rotation.y;
    }
    if (refs.foldingScreen) {
      refs.screenRestPos = refs.foldingScreen.position.clone();
      refs.screenRestRotY = refs.foldingScreen.rotation.y;
    }

    // Bind 10 Mortise & Tenon sub-parts + clone materials for independent highlight + attach 3D CSS2D pins!
    Object.entries(MORTISE_CATALOG).forEach(([partName, meta]) => {
      const partObj = root.getObjectByName(partName);
      if (!partObj) return;
      const partMeshes = [];
      partObj.traverse((ch) => {
        if (ch.isMesh) {
          ch.material = Array.isArray(ch.material)
            ? ch.material.map((m) => m.clone())
            : ch.material.clone();
          partMeshes.push(ch);
        }
      });

      const pinEl = document.createElement("button");
      pinEl.className = "mortise-pin";
      pinEl.textContent = meta.shortTag;
      pinEl.addEventListener("click", (ev) => {
        ev.stopPropagation();
        selectMortisePart(partName);
      });
      const labelObj = new CSS2DObject(pinEl);
      labelObj.position.copy(meta.labelOffset);
      labelObj.visible = false;
      partObj.add(labelObj);

      refs.mortiseParts[partName] = {
        obj: partObj,
        restPos: partObj.position.clone(),
        meshes: partMeshes,
        pinEl,
        labelObj,
        meta,
      };
    });

    updateSolarLighting();
    applyPalette(state.activePalette);

    const overlay = document.getElementById("loading-overlay");
    overlay.classList.add("fade-out");
    setTimeout(() => overlay.remove(), 550);
  },
  undefined,
  (err) => {
    console.error("Failed to load GLB:", err);
    document.getElementById("loading-text").textContent = "模型载入失败，请检查本地资源服务。";
  }
);

// ---------------------------------------------------------------------------
// 5. 24 SOLAR TERMS & 12 SHICHEN REAL-TIME SOLAR SHADOW ENGINE
// ---------------------------------------------------------------------------
function formatTimeFromHour(h) {
  const hrs = Math.floor(h);
  const mins = Math.round((h - hrs) * 60);
  const hh = String(hrs).padStart(2, "0");
  const mm = String(mins === 60 ? 59 : mins).padStart(2, "0");
  let sc = "戌时";
  for (const [h0, h1, label] of SHICHEN_NAMES) {
    if (h >= h0 && h < h1) {
      sc = label;
      break;
    }
  }
  return `${sc}（${hh}:${mm}）`;
}

function updateSolarLighting() {
  const h = state.solarHour;
  const decl = state.solarTermDecl; // -23.4 to +23.4

  // Map daytime hours (6.0 .. 18.5) so afternoon sun shines gloriously through the West lattice window!
  const isNight = h < 6.1 || h > 18.7;
  const dayNorm = THREE.MathUtils.clamp((h - 6.0) / 12.6, 0, 1);

  // Solar elevation angle: peaks midday, modulated by 24-solar-term declination
  const baseElevDeg = Math.sin(dayNorm * Math.PI) * (48 + decl * 0.65);
  const elevDeg = isNight ? 24.0 : Math.max(8.0, baseElevDeg);
  const elevRad = THREE.MathUtils.degToRad(elevDeg);

  // Azimuth sweeps smoothly across the West courtyard opening so lattice shadows glide across floor & Song table!
  const azDeg = THREE.MathUtils.lerp(-34, 32, dayNorm) + decl * 0.28;
  const azRad = THREE.MathUtils.degToRad(azDeg);

  const dist = 11.5;
  const sx = -dist * Math.cos(elevRad) * Math.cos(azRad);
  const sy = dist * Math.sin(elevRad);
  const sz = dist * Math.cos(elevRad) * Math.sin(azRad);
  sunLight.position.set(sx, sy, sz);

  // Rotate the 24 Solar Terms Brass Sundial Pointer Ring on the plinth!
  if (refs.pointerRing) {
    refs.pointerRing.rotation.y = -((h - 6.0) / 12.0) * Math.PI - THREE.MathUtils.degToRad(decl * 0.5);
  }

  // Color temperature & Bamboo Palace Lantern automatic transition
  const lanternCoreMat = refs.materials["YZ_Mat_LanternWarmCore"];
  if (isNight) {
    // Moonlight silver-blue through lattice window + glowing warm bamboo palace lantern!
    sunLight.color.setHex(0x7aa4eb);
    sunLight.intensity = 0.72;
    hemiLight.color.setHex(0x526b9c);
    hemiLight.groundColor.setHex(0x1b1614);
    hemiLight.intensity = 0.28;
    lanternLight.intensity = 4.6;
    scene.background.setHex(0x0a0f15);
    scene.environmentIntensity = 0.22;
    if (lanternCoreMat) lanternCoreMat.emissiveIntensity = 2.6;
  } else {
    // Golden dawn / crisp noon / amber late-afternoon raking sun!
    const warmth = 1.0 - Math.sin(dayNorm * Math.PI); // warmer at dawn & dusk
    const sunCol = new THREE.Color().lerpColors(new THREE.Color(0xfff3de), new THREE.Color(0xffb469), warmth * 0.85);
    sunLight.color.copy(sunCol);
    sunLight.intensity = THREE.MathUtils.lerp(4.4, 2.5, warmth * 0.55);

    hemiLight.color.setHex(0xd8e7ff);
    hemiLight.groundColor.setHex(0x4a3726);
    hemiLight.intensity = 0.62;

    const duskGlow = h > 16.8 ? THREE.MathUtils.smoothstep(h, 16.8, 18.7) : 0.08;
    lanternLight.intensity = THREE.MathUtils.lerp(0.35, 3.8, duskGlow);
    scene.background.setHex(h > 17.2 ? 0x10161d : 0x151d23);
    scene.environmentIntensity = 0.44;
    if (lanternCoreMat) lanternCoreMat.emissiveIntensity = THREE.MathUtils.lerp(0.45, 2.2, duskGlow);
  }

  document.getElementById("shichen-label").textContent = formatTimeFromHour(h);
  document.getElementById("sun-telemetry").textContent = isNight
    ? `月夜清辉模式 · 霁月透窗 · 非遗东阳竹编落地宫灯已自动点亮（色温 2700K）`
    : `太阳高度角 ${elevDeg.toFixed(1)}° · 罗盘游标同步运转 · 窗外竹影与窗棂光斑实时投射中`;
}

// ---------------------------------------------------------------------------
// 6. MORTISE & TENON EXPLODED VIEW & RAYCAST SELECTION
// ---------------------------------------------------------------------------
function applyExplodePositions(progress) {
  const activeGroup = state.mode === "song_table" ? "song_table" : state.mode === "ming_chair" ? "ming_chair" : "both";

  Object.entries(refs.mortiseParts).forEach(([partName, entry]) => {
    const applies = activeGroup === "both" || entry.meta.group === activeGroup;
    const p = applies ? progress : 0;
    entry.obj.position.copy(entry.restPos).addScaledVector(entry.meta.delta, p);
    entry.labelObj.visible = p > 0.22 && applies;
  });

  // Gently lift parent roots when exploding so downward-moving legs hover cleanly above the floor planks!
  if (refs.songTableRoot) {
    const pTable = activeGroup === "both" || activeGroup === "song_table" ? progress : 0;
    refs.songTableRoot.position.y = refs.songTableRestY + pTable * 0.26;
  }
  if (refs.mingChairRoot) {
    const pChair = activeGroup === "both" || activeGroup === "ming_chair" ? progress : 0;
    refs.mingChairRoot.position.y = refs.mingChairRestY + pChair * 0.20;
  }
  // Hide tabletop loose props when Song Table explodes past 8% so vases don't float midair
  if (refs.tableProps) {
    const tableExploding = (activeGroup === "both" || activeGroup === "song_table") && progress > 0.06;
    refs.tableProps.visible = !tableExploding;
  }
}

function selectMortisePart(partName) {
  state.selectedPartName = partName;
  Object.entries(refs.mortiseParts).forEach(([name, entry]) => {
    const isSel = name === partName;
    entry.pinEl.classList.toggle("selected", isSel);
    entry.meshes.forEach((m) => {
      const mats = Array.isArray(m.material) ? m.material : [m.material];
      mats.forEach((mat) => {
        if (!mat || !mat.emissive) return;
        if (isSel) {
          mat.emissive.setHex(0x6b3a10);
          mat.emissiveIntensity = 0.65;
        } else {
          mat.emissive.setHex(0x000000);
          mat.emissiveIntensity = 0.0;
        }
      });
    });
  });

  const meta = MORTISE_CATALOG[partName];
  if (meta) {
    document.getElementById("part-badge").textContent = meta.badge;
    document.getElementById("part-name").textContent = meta.title;
    document.getElementById("part-desc").textContent = meta.desc;
  }
}

function setMode(mode) {
  state.mode = mode;
  document.querySelectorAll(".mode-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.mode === mode);
  });

  if (mode === "overview") {
    state.targetExplode = 0;
    document.getElementById("explode-slider").value = "0";
    document.getElementById("explode-val").textContent = "0%";
    document.getElementById("btn-toggle-explode").textContent = "⚡ 一键爆炸拆解";
    selectMortisePart(null);
    document.getElementById("part-badge").textContent = "提示 · 可直接点击 3D 器物构件";
    document.getElementById("part-name").textContent = "宋式夹头榫画案 & 明式黄花梨圈椅";
    document.getElementById("part-desc").textContent =
      "拖动上方「榫卯拆解度」滑块或切换顶部【格物拆解】视角，即可观察不用一颗铁钉的开口夹头榫、鸠尾穿带、五接楔钉榫椅圈与步步高赶枨结构。";
    flyCameraTo(new THREE.Vector3(6.4, 4.8, 7.9), new THREE.Vector3(-0.15, 1.02, 0.05));
  } else if (mode === "song_table") {
    state.targetExplode = 0.85;
    document.getElementById("explode-slider").value = "85";
    document.getElementById("explode-val").textContent = "85%";
    document.getElementById("btn-toggle-explode").textContent = "↺ 归位咬合";
    selectMortisePart("YZ_SongTable_04_SplitTopLegs");
    flyCameraTo(new THREE.Vector3(1.65, 1.95, 2.35), new THREE.Vector3(-0.42, 0.72, -0.12));
  } else if (mode === "ming_chair") {
    state.targetExplode = 0.88;
    document.getElementById("explode-slider").value = "88";
    document.getElementById("explode-val").textContent = "88%";
    document.getElementById("btn-toggle-explode").textContent = "↺ 归位咬合";
    selectMortisePart("YZ_MingChair_01_CrestRing");
    flyCameraTo(new THREE.Vector3(2.25, 1.85, 1.45), new THREE.Vector3(0.36, 0.68, -0.78));
  }
}

// ---------------------------------------------------------------------------
// 7. TRADITIONAL CHINESE PALETTE & WINDOW SWITCHERS + AI MENTOR
// ---------------------------------------------------------------------------
function applyPalette(key) {
  const pal = PALETTES[key];
  if (!pal) return;
  state.activePalette = key;
  const mPri = refs.materials["YZ_Mat_WallPrimary"];
  const mSec = refs.materials["YZ_Mat_WallSecondary"];
  const mRug = refs.materials["YZ_Mat_SisalRug"];
  if (mPri) mPri.color.set(pal.primary);
  if (mSec) mSec.color.set(pal.secondary);
  if (mRug) mRug.color.set(pal.rug);
  document.getElementById("poetry-quote").textContent = pal.quote;
}

// Raycaster click to inspect any mortise part directly in 3D viewport
const raycaster = new THREE.Raycaster();
const pointerDownPos = new THREE.Vector2();
renderer.domElement.addEventListener("pointerdown", (e) => {
  pointerDownPos.set(e.clientX, e.clientY);
});
renderer.domElement.addEventListener("pointerup", (e) => {
  if (Math.hypot(e.clientX - pointerDownPos.x, e.clientY - pointerDownPos.y) > 5) return;
  const ndc = new THREE.Vector2(
    (e.clientX / window.innerWidth) * 2 - 1,
    -(e.clientY / window.innerHeight) * 2 + 1
  );
  raycaster.setFromCamera(ndc, camera);
  const hits = raycaster.intersectObjects(scene.children, true);
  for (const hit of hits) {
    let cur = hit.object;
    while (cur) {
      if (MORTISE_CATALOG[cur.name]) {
        selectMortisePart(cur.name);
        return;
      }
      cur = cur.parent;
    }
  }
});

// UI Event Listeners
document.querySelectorAll(".mode-btn").forEach((btn) => {
  btn.addEventListener("click", () => setMode(btn.dataset.mode));
});

document.getElementById("window-selector").addEventListener("click", (e) => {
  const btn = e.target.closest(".choice-btn");
  if (!btn) return;
  const wName = btn.dataset.win;
  state.activeWindow = wName;
  document.querySelectorAll("#window-selector .choice-btn").forEach((b) => b.classList.toggle("active", b === btn));
  Object.entries(refs.windows).forEach(([k, obj]) => {
    obj.visible = k === wName;
  });
});

document.getElementById("palette-selector").addEventListener("click", (e) => {
  const btn = e.target.closest(".palette-chip");
  if (!btn) return;
  document.querySelectorAll(".palette-chip").forEach((b) => b.classList.toggle("active", b === btn));
  applyPalette(btn.dataset.palette);
});

document.getElementById("term-selector").addEventListener("click", (e) => {
  const btn = e.target.closest(".term-pill");
  if (!btn) return;
  document.querySelectorAll(".term-pill").forEach((b) => b.classList.toggle("active", b === btn));
  state.solarTermDecl = parseFloat(btn.dataset.decl);
  updateSolarLighting();
});

const hourSlider = document.getElementById("hour-slider");
hourSlider.addEventListener("input", () => {
  state.solarHour = parseFloat(hourSlider.value);
  updateSolarLighting();
});

const btnAutoSun = document.getElementById("btn-autoplay-sun");
btnAutoSun.addEventListener("click", () => {
  state.autoPlaySun = !state.autoPlaySun;
  btnAutoSun.textContent = state.autoPlaySun ? "⏸ 暂停流转" : "▶ 昼夜流转";
});

const explodeSlider = document.getElementById("explode-slider");
explodeSlider.addEventListener("input", () => {
  const v = parseFloat(explodeSlider.value) / 100;
  state.targetExplode = v;
  document.getElementById("explode-val").textContent = `${Math.round(v * 100)}%`;
  document.getElementById("btn-toggle-explode").textContent = v > 0.3 ? "↺ 归位咬合" : "⚡ 一键爆炸拆解";
});

document.getElementById("btn-toggle-explode").addEventListener("click", () => {
  const next = state.targetExplode > 0.3 ? 0.0 : 0.88;
  state.targetExplode = next;
  explodeSlider.value = String(Math.round(next * 100));
  document.getElementById("explode-val").textContent = `${Math.round(next * 100)}%`;
  document.getElementById("btn-toggle-explode").textContent = next > 0.3 ? "↺ 归位咬合" : "⚡ 一键爆炸拆解";
  if (next > 0.3 && !state.selectedPartName) {
    selectMortisePart(state.mode === "ming_chair" ? "YZ_MingChair_01_CrestRing" : "YZ_SongTable_04_SplitTopLegs");
  }
});

document.getElementById("btn-reset-cam").addEventListener("click", () => setMode("overview"));

// First-person Artifact TTS Narration (Web Speech API with graceful visual toast fallback)
document.getElementById("btn-tts").addEventListener("click", () => {
  const partKey = state.selectedPartName || "YZ_SongTable_01_TopPanel";
  const meta = MORTISE_CATALOG[partKey];
  if ("speechSynthesis" in window && meta) {
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(meta.tts);
    utter.lang = "zh-CN";
    utter.rate = 0.96;
    window.speechSynthesis.speak(utter);
  }
  selectMortisePart(partKey);
});

// AI Scene-Aware Ancient Classics Mentor Drawer & Interactive 3D Patch
const mentorDrawer = document.getElementById("mentor-drawer");
document.getElementById("btn-mentor").addEventListener("click", () => {
  const winNames = {
    YZ_Win_IceCrack: "苏式冰裂纹漏窗",
    YZ_Win_Begonia: "江南海棠步步锦窗",
    YZ_Win_SongLattice: "宋式直棂支摘窗",
  };
  const palName = PALETTES[state.activePalette]?.name || "雨过天青";
  document.getElementById("mentor-scene-summary").textContent =
    `已实时解析 3D 场景树 JSON：西墙【${winNames[state.activeWindow]}】 · 色谱【${palName}】 · ${formatTimeFromHour(state.solarHour)}`;
  mentorDrawer.classList.remove("hidden");
});
document.getElementById("btn-close-mentor").addEventListener("click", () => {
  mentorDrawer.classList.add("hidden");
});

const btnApplyMentor = document.getElementById("btn-apply-mentor");
const btnRevertMentor = document.getElementById("btn-revert-mentor");

btnApplyMentor.addEventListener("click", () => {
  if (!refs.foldingScreen || !refs.mingChairRoot) return;
  setMode("overview");
  // Move Silk Folding Screen forward-inward as graceful entrance 障景, and align Ming Quanyi behind/beside Song Table!
  tweenObjectTransform(
    refs.foldingScreen,
    new THREE.Vector3(1.12, refs.screenRestPos.y, -0.62),
    refs.screenRestRotY - 0.32,
    0.95
  );
  tweenObjectTransform(
    refs.mingChairRoot,
    new THREE.Vector3(-0.34, refs.mingChairRestY, -0.88),
    THREE.MathUtils.degToRad(-6),
    0.95
  );
  state.mentorApplied = true;
  btnApplyMentor.textContent = "✓ 已按《长物志》《园冶》完成空间调改";
  btnRevertMentor.classList.remove("hidden");
});

btnRevertMentor.addEventListener("click", () => {
  if (!refs.foldingScreen || !refs.mingChairRoot) return;
  tweenObjectTransform(refs.foldingScreen, refs.screenRestPos, refs.screenRestRotY, 0.85);
  tweenObjectTransform(refs.mingChairRoot, refs.mingChairRestPos, refs.mingChairRestRotY, 0.85);
  state.mentorApplied = false;
  btnApplyMentor.textContent = "✓ 采纳先生建议（实时驱动 3D 移位）";
  btnRevertMentor.classList.add("hidden");
});

window.addEventListener("resize", () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  labelRenderer.setSize(window.innerWidth, window.innerHeight);
});

// ---------------------------------------------------------------------------
// 8. ANIMATION LOOP
// ---------------------------------------------------------------------------
const clock = new THREE.Clock();

function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);

  // Smooth Explode damping
  if (Math.abs(state.explodeProgress - state.targetExplode) > 0.0005) {
    state.explodeProgress = THREE.MathUtils.lerp(state.explodeProgress, state.targetExplode, Math.min(1, dt * 7.5));
    applyExplodePositions(state.explodeProgress);
  }

  // Solar auto-play cycle
  if (state.autoPlaySun) {
    state.solarHour += dt * 1.35;
    if (state.solarHour > 22.0) state.solarHour = 5.5;
    hourSlider.value = state.solarHour.toFixed(2);
    updateSolarLighting();
  }

  // Camera smooth flight
  if (camTween) {
    camTween.elapsed += dt;
    const t = Math.min(1, camTween.elapsed / camTween.duration);
    const ease = 1 - Math.pow(1 - t, 3);
    camera.position.lerpVectors(camTween.startPos, camTween.endPos, ease);
    controls.target.lerpVectors(camTween.startTarget, camTween.endTarget, ease);
    if (t >= 1) camTween = null;
  }

  // Furniture smooth tweening (AI Mentor patch)
  for (let i = activeObjectTweens.length - 1; i >= 0; i--) {
    const tw = activeObjectTweens[i];
    tw.elapsed += dt;
    const t = Math.min(1, tw.elapsed / tw.duration);
    const ease = 1 - Math.pow(1 - t, 3);
    tw.obj.position.lerpVectors(tw.startPos, tw.endPos, ease);
    tw.obj.rotation.y = THREE.MathUtils.lerp(tw.startRotY, tw.endRotY, ease);
    if (t >= 1) activeObjectTweens.splice(i, 1);
  }

  controls.update();
  renderer.render(scene, camera);
  labelRenderer.render(scene, camera);
}

animate();
