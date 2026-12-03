export type SoundscapePreset = 'rain_guqin' | 'eaves_rain' | 'guqin_only'

class OrientalAudioEngine {
  private ctx: AudioContext | null = null
  private masterGain: GainNode | null = null
  private rainSource: AudioBufferSourceNode | null = null
  private rainGain: GainNode | null = null
  private lfoOsc: OscillatorNode | null = null
  private guqinTimer: number | null = null
  public isPlaying = false
  public preset: SoundscapePreset = 'rain_guqin'
  public volume = 0.45

  private ensureContext(): AudioContext {
    if (!this.ctx) {
      const AudioCtx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext
      this.ctx = new AudioCtx()
      this.masterGain = this.ctx.createGain()
      this.masterGain.gain.value = this.volume
      this.masterGain.connect(this.ctx.destination)
    }
    if (this.ctx.state === 'suspended') {
      this.ctx.resume()
    }
    return this.ctx
  }

  public start(preset?: SoundscapePreset): void {
    if (preset) this.preset = preset
    const ctx = this.ensureContext()
    this.stop()
    this.isPlaying = true

    if (this.preset === 'rain_guqin' || this.preset === 'eaves_rain') {
      this.startEavesRain(ctx)
    }

    if (this.preset === 'rain_guqin' || this.preset === 'guqin_only') {
      this.scheduleGuqinLoop()
    }
  }

  public setPreset(preset: SoundscapePreset): void {
    this.preset = preset
    if (this.isPlaying) {
      this.start(preset)
    }
  }

  public setVolume(v: number): void {
    this.volume = Math.max(0, Math.min(1, v))
    if (this.masterGain && this.ctx) {
      this.masterGain.gain.setTargetAtTime(this.volume, this.ctx.currentTime, 0.08)
    }
  }

  private startEavesRain(ctx: AudioContext): void {
    if (!this.masterGain) return
    const bufferSize = ctx.sampleRate * 4
    const buffer = ctx.createBuffer(2, bufferSize, ctx.sampleRate)

    for (let ch = 0; ch < 2; ch++) {
      const data = buffer.getChannelData(ch)
      let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0
      for (let i = 0; i < bufferSize; i++) {
        const white = Math.random() * 2 - 1
        b0 = 0.99886 * b0 + white * 0.0555179
        b1 = 0.99332 * b1 + white * 0.0750759
        b2 = 0.96900 * b2 + white * 0.1538520
        b3 = 0.86650 * b3 + white * 0.3104856
        b4 = 0.55000 * b4 + white * 0.5329522
        b5 = -0.7616 * b5 - white * 0.0168980
        data[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + white * 0.5362) * 0.022
        b6 = white * 0.115926
      }
    }

    const src = ctx.createBufferSource()
    src.buffer = buffer
    src.loop = true

    const filter = ctx.createBiquadFilter()
    filter.type = 'bandpass'
    filter.frequency.value = 780
    filter.Q.value = 0.65

    // Gentle bamboo wind LFO modulating filter cutoff
    const lfo = ctx.createOscillator()
    lfo.frequency.value = 0.12
    const lfoGain = ctx.createGain()
    lfoGain.gain.value = 260
    lfo.connect(lfoGain)
    lfoGain.connect(filter.frequency)

    const rainGain = ctx.createGain()
    rainGain.gain.setValueAtTime(0.001, ctx.currentTime)
    rainGain.gain.exponentialRampToValueAtTime(0.75, ctx.currentTime + 1.2)

    src.connect(filter)
    filter.connect(rainGain)
    rainGain.connect(this.masterGain)

    src.start()
    lfo.start()

    this.rainSource = src
    this.rainGain = rainGain
    this.lfoOsc = lfo
  }

  private scheduleGuqinLoop(): void {
    // Chinese Pentatonic Scale (宫商角徵羽: C3, D3, E3, G3, A3, C4, D4, E4, G4, A4)
    const pentatonicHz = [196.0, 220.0, 261.63, 293.66, 329.63, 392.0, 440.0, 523.25]

    const triggerNote = () => {
      if (!this.isPlaying || (this.preset !== 'rain_guqin' && this.preset !== 'guqin_only')) return
      const freq = pentatonicHz[Math.floor(Math.random() * pentatonicHz.length)]
      this.pluckGuqinHarmonic(freq)
      // Occasional gentle fifth interval
      if (Math.random() > 0.65) {
        window.setTimeout(() => {
          if (this.isPlaying) this.pluckGuqinHarmonic(freq * 1.5, 0.55)
        }, 420)
      }
      const nextDelay = 2200 + Math.random() * 2600
      this.guqinTimer = window.setTimeout(triggerNote, nextDelay)
    }

    triggerNote()
  }

  public pluckGuqinHarmonic(freq: number, vel = 1.0): void {
    const ctx = this.ensureContext()
    if (!this.masterGain) return
    const now = ctx.currentTime

    // Fundamental + 2nd harmonic (Guqin 泛音 bell-like warmth)
    const osc1 = ctx.createOscillator()
    const osc2 = ctx.createOscillator()
    osc1.type = 'sine'
    osc2.type = 'triangle'
    osc1.frequency.setValueAtTime(freq, now)
    osc2.frequency.setValueAtTime(freq * 2.0, now)
    // Subtle pitch slide ("吟猱" vibrato)
    osc1.frequency.exponentialRampToValueAtTime(freq * 0.997, now + 1.8)

    const env = ctx.createGain()
    env.gain.setValueAtTime(0.0001, now)
    env.gain.linearRampToValueAtTime(0.16 * vel, now + 0.035)
    env.gain.exponentialRampToValueAtTime(0.0008, now + 3.4)

    const harmGain = ctx.createGain()
    harmGain.gain.value = 0.25

    osc1.connect(env)
    osc2.connect(harmGain)
    harmGain.connect(env)
    env.connect(this.masterGain)

    osc1.start(now)
    osc2.start(now)
    osc1.stop(now + 3.5)
    osc2.stop(now + 3.5)
  }

  // Crisp wooden mallet knock when snapping mortise & tenon joints!
  public playWoodMortiseSnap(stepIndex = 1): void {
    const ctx = this.ensureContext()
    const now = ctx.currentTime
    const osc = ctx.createOscillator()
    osc.type = 'triangle'
    const baseFreq = 165 + stepIndex * 24
    osc.frequency.setValueAtTime(baseFreq * 1.4, now)
    osc.frequency.exponentialRampToValueAtTime(baseFreq * 0.65, now + 0.11)

    const g = ctx.createGain()
    g.gain.setValueAtTime(0.28, now)
    g.gain.exponentialRampToValueAtTime(0.001, now + 0.14)

    osc.connect(g)
    g.connect(ctx.destination)
    osc.start(now)
    osc.stop(now + 0.15)
  }

  // Celebratory pentatonic chord on unlocking Cinnabar Seal!
  public playSealUnlockChord(): void {
    const notes = [261.63, 329.63, 392.0, 523.25]
    notes.forEach((hz, i) => {
      window.setTimeout(() => this.pluckGuqinHarmonic(hz, 1.15), i * 110)
    })
  }

  public stop(): void {
    this.isPlaying = false
    if (this.guqinTimer !== null) {
      clearTimeout(this.guqinTimer)
      this.guqinTimer = null
    }
    if (this.rainSource) {
      try {
        this.rainSource.stop()
      } catch {
        // ignore
      }
      this.rainSource.disconnect()
      this.rainSource = null
    }
    if (this.lfoOsc) {
      try {
        this.lfoOsc.stop()
      } catch {
        // ignore
      }
      this.lfoOsc.disconnect()
      this.lfoOsc = null
    }
    if (this.rainGain) {
      this.rainGain.disconnect()
      this.rainGain = null
    }
  }
}

export const orientalAudio = new OrientalAudioEngine()
