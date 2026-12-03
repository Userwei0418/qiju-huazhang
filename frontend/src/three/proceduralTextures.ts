import * as THREE from 'three'

const textureCache = new Map<string, THREE.CanvasTexture>()

function registerTex(cacheKey: string, c: HTMLCanvasElement, repeatX: number, repeatY: number, isLinear = false): THREE.CanvasTexture {
  const tex = new THREE.CanvasTexture(c)
  tex.wrapS = THREE.RepeatWrapping
  tex.wrapT = THREE.RepeatWrapping
  tex.repeat.set(repeatX, repeatY)
  tex.colorSpace = isLinear ? THREE.NoColorSpace : THREE.SRGBColorSpace
  tex.anisotropy = 4
  textureCache.set(cacheKey, tex)
  return tex
}

export function getWoodGrainTexture(key: string, baseHex: string, streakHex: string, repeat = 1): THREE.CanvasTexture {
  const cacheKey = `wood_${key}_${repeat}`
  if (textureCache.has(cacheKey)) return textureCache.get(cacheKey)!

  const c = document.createElement('canvas')
  c.width = 512
  c.height = 512
  const ctx = c.getContext('2d')!
  ctx.fillStyle = baseHex
  ctx.fillRect(0, 0, 512, 512)

  ctx.strokeStyle = streakHex
  for (let i = 0; i < 210; i++) {
    ctx.globalAlpha = 0.04 + (i % 7) * 0.012
    ctx.lineWidth = 1 + (i % 3)
    const x = (i * 19) % 512
    ctx.beginPath()
    for (let y = 0; y <= 512; y += 32) {
      const wave = Math.sin(y * 0.02 + i * 0.7) * 6
      if (y === 0) ctx.moveTo(x + wave, y)
      else ctx.lineTo(x + wave, y)
    }
    ctx.stroke()
  }

  return registerTex(cacheKey, c, repeat, repeat)
}

export function getFloorPlankTexture(): THREE.CanvasTexture {
  const cacheKey = 'floor_plank_nanmu'
  if (textureCache.has(cacheKey)) return textureCache.get(cacheKey)!

  const c = document.createElement('canvas')
  c.width = 512
  c.height = 512
  const ctx = c.getContext('2d')!
  ctx.fillStyle = '#734B2B'
  ctx.fillRect(0, 0, 512, 512)

  const plankCount = 8
  const pw = 512 / plankCount
  for (let p = 0; p < plankCount; p++) {
    ctx.fillStyle = p % 2 === 0 ? 'rgba(255,235,205,0.03)' : 'rgba(20,10,4,0.05)'
    ctx.fillRect(p * pw, 0, pw, 512)
    ctx.strokeStyle = 'rgba(30, 16, 6, 0.38)'
    ctx.lineWidth = 1.5
    ctx.beginPath()
    ctx.moveTo(p * pw, 0)
    ctx.lineTo(p * pw, 512)
    ctx.stroke()
  }

  ctx.strokeStyle = '#472912'
  for (let i = 0; i < 180; i++) {
    ctx.globalAlpha = 0.05 + (i % 5) * 0.012
    ctx.lineWidth = 1 + (i % 2)
    const x = (i * 23) % 512
    ctx.beginPath()
    for (let y = 0; y <= 512; y += 32) {
      const wave = Math.sin(y * 0.018 + i) * 4
      if (y === 0) ctx.moveTo(x + wave, y)
      else ctx.lineTo(x + wave, y)
    }
    ctx.stroke()
  }

  return registerTex(cacheKey, c, 0.65, 0.65)
}

export function getRattanTexture(): THREE.CanvasTexture {
  const cacheKey = 'rattan_weave'
  if (textureCache.has(cacheKey)) return textureCache.get(cacheKey)!

  const c = document.createElement('canvas')
  c.width = 256
  c.height = 256
  const ctx = c.getContext('2d')!
  ctx.fillStyle = '#B89356'
  ctx.fillRect(0, 0, 256, 256)

  const step = 16
  for (let y = 0; y < 256; y += step) {
    for (let x = 0; x < 256; x += step) {
      const alt = ((x + y) / step) % 2 === 0
      ctx.fillStyle = alt ? '#C9A567' : '#9E7A40'
      ctx.fillRect(x + 1, y + 1, step - 2, step - 2)
      ctx.strokeStyle = 'rgba(60,38,14,0.25)'
      ctx.strokeRect(x + 0.5, y + 0.5, step - 1, step - 1)
    }
  }

  return registerTex(cacheKey, c, 5, 5)
}

/**
 * Procedural Chinese Cylindrical Clay / Glazed Roof Tile Texture (筒板瓦垄纹理)
 */
export function getRoofTileTexture(key: string, baseHex: string, ridgeHex: string, grooveHex: string): THREE.CanvasTexture {
  const cacheKey = `roof_tile_${key}`
  if (textureCache.has(cacheKey)) return textureCache.get(cacheKey)!

  const c = document.createElement('canvas')
  c.width = 512
  c.height = 512
  const ctx = c.getContext('2d')!
  ctx.fillStyle = baseHex
  ctx.fillRect(0, 0, 512, 512)

  // Vertical cylindrical tile ribs (筒瓦与板瓦阴阳垄)
  const cols = 16
  const cw = 512 / cols
  for (let i = 0; i < cols; i++) {
    const x = i * cw
    const grad = ctx.createLinearGradient(x, 0, x + cw, 0)
    grad.addColorStop(0.0, grooveHex)
    grad.addColorStop(0.28, baseHex)
    grad.addColorStop(0.52, ridgeHex)
    grad.addColorStop(0.76, baseHex)
    grad.addColorStop(1.0, grooveHex)
    ctx.fillStyle = grad
    ctx.fillRect(x, 0, cw, 512)
  }

  // Horizontal overlapping tile courses (瓦当叠涩横缝)
  const rows = 14
  const rh = 512 / rows
  for (let r = 0; r < rows; r++) {
    const y = r * rh
    ctx.fillStyle = 'rgba(0,0,0,0.26)'
    ctx.fillRect(0, y, 512, 2.5)
    ctx.fillStyle = 'rgba(255,255,255,0.07)'
    ctx.fillRect(0, y + 2.5, 512, 1.5)
  }

  return registerTex(cacheKey, c, 2.4, 2.4)
}

export function getRoofTileBumpTexture(): THREE.CanvasTexture {
  const cacheKey = 'roof_tile_bump'
  if (textureCache.has(cacheKey)) return textureCache.get(cacheKey)!

  const c = document.createElement('canvas')
  c.width = 512
  c.height = 512
  const ctx = c.getContext('2d')!
  const cols = 16
  const cw = 512 / cols
  for (let i = 0; i < cols; i++) {
    const x = i * cw
    const grad = ctx.createLinearGradient(x, 0, x + cw, 0)
    grad.addColorStop(0.0, '#282828')
    grad.addColorStop(0.5, '#F2F2F2')
    grad.addColorStop(1.0, '#282828')
    ctx.fillStyle = grad
    ctx.fillRect(x, 0, cw, 512)
  }
  const rows = 14
  const rh = 512 / rows
  ctx.fillStyle = '#181818'
  for (let r = 0; r < rows; r++) {
    ctx.fillRect(0, r * rh, 512, 3)
  }

  return registerTex(cacheKey, c, 2.4, 2.4, true)
}

/**
 * Staggered Ashlar Masonry / Blue Brick / Danxia Sandstone Texture (青砖/条石错缝砌筑肌理)
 */
export function getMasonryTexture(key: string, baseHex: string, altHex: string, mortarHex: string, repeat = 2.0): THREE.CanvasTexture {
  const cacheKey = `masonry_${key}_${repeat}`
  if (textureCache.has(cacheKey)) return textureCache.get(cacheKey)!

  const c = document.createElement('canvas')
  c.width = 512
  c.height = 512
  const ctx = c.getContext('2d')!
  ctx.fillStyle = baseHex
  ctx.fillRect(0, 0, 512, 512)

  const rows = 12
  const cols = 6
  const rh = 512 / rows
  const cw = 512 / cols

  for (let r = 0; r < rows; r++) {
    const offset = (r % 2) * (cw * 0.5)
    for (let col = -1; col <= cols; col++) {
      const bx = col * cw + offset
      const by = r * rh
      ctx.fillStyle = (r + col) % 3 === 0 ? altHex : baseHex
      ctx.fillRect(bx + 1.5, by + 1.5, cw - 3, rh - 3)
      ctx.strokeStyle = mortarHex
      ctx.lineWidth = 2
      ctx.strokeRect(bx + 1, by + 1, cw - 2, rh - 2)
    }
  }

  return registerTex(cacheKey, c, repeat, repeat)
}

export function getMasonryBumpTexture(repeat = 2.0): THREE.CanvasTexture {
  const cacheKey = `masonry_bump_${repeat}`
  if (textureCache.has(cacheKey)) return textureCache.get(cacheKey)!

  const c = document.createElement('canvas')
  c.width = 512
  c.height = 512
  const ctx = c.getContext('2d')!
  ctx.fillStyle = '#D8D8D8'
  ctx.fillRect(0, 0, 512, 512)

  const rows = 12
  const cols = 6
  const rh = 512 / rows
  const cw = 512 / cols
  ctx.strokeStyle = '#3A3A3A'
  ctx.lineWidth = 3
  for (let r = 0; r < rows; r++) {
    const offset = (r % 2) * (cw * 0.5)
    for (let col = -1; col <= cols; col++) {
      ctx.strokeRect(col * cw + offset, r * rh, cw, rh)
    }
  }

  return registerTex(cacheKey, c, repeat, repeat, true)
}

/**
 * Horizontal Rammed-Earth Strata Texture (版筑夯土层理肌理)
 */
export function getRammedEarthTexture(): THREE.CanvasTexture {
  const cacheKey = 'rammed_earth_strata'
  if (textureCache.has(cacheKey)) return textureCache.get(cacheKey)!

  const c = document.createElement('canvas')
  c.width = 512
  c.height = 512
  const ctx = c.getContext('2d')!
  ctx.fillStyle = '#8F6D47'
  ctx.fillRect(0, 0, 512, 512)

  const bands = [
    '#9B7850', '#84623D', '#937049', '#7D5B37',
    '#9E7C54', '#896742', '#95734C', '#7F5E3A',
  ]
  const bh = 512 / 16
  for (let i = 0; i < 16; i++) {
    ctx.fillStyle = bands[i % bands.length]
    ctx.globalAlpha = 0.65
    ctx.fillRect(0, i * bh, 512, bh - 2)
    ctx.fillStyle = '#5C4022'
    ctx.globalAlpha = 0.35
    ctx.fillRect(0, (i + 1) * bh - 2, 512, 2)
  }

  return registerTex(cacheKey, c, 1.6, 1.6)
}
