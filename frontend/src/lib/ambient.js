// Ambient sound zones: shehnai pad (sky), one dhol roll (dome lands), fountain water (forecourt). Files if present, else Web Audio synthesis.
const loadFile = async (ctx, name) => {
  try {
    const r = await fetch(`/audio/${name}.mp3`);
    if (!r.ok || !(r.headers.get("content-type") || "").includes("audio")) return null;
    return await ctx.decodeAudioData(await r.arrayBuffer());
  } catch (e) {
    return null;
  }
};

const noiseBuffer = (ctx, secs) => {
  const b = ctx.createBuffer(1, ctx.sampleRate * secs, ctx.sampleRate);
  const d = b.getChannelData(0);
  for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  return b;
};

const loop = (ctx, buf, out) => {
  const s = ctx.createBufferSource();
  s.buffer = buf;
  s.loop = true;
  s.connect(out);
  s.start();
};

const synthPad = (ctx, out) => {
  const lp = ctx.createBiquadFilter();
  lp.type = "lowpass";
  lp.frequency.value = 900;
  lp.connect(out);
  [146.83, 220, 293.66].forEach((f, i) => {
    const o = ctx.createOscillator();
    o.type = i === 1 ? "sawtooth" : "triangle";
    o.frequency.value = f;
    o.detune.value = (i - 1) * 4;
    const g = ctx.createGain();
    g.gain.value = i === 1 ? 0.05 : 0.11;
    o.connect(g).connect(lp);
    o.start();
  });
  const reed = ctx.createOscillator();
  reed.type = "sawtooth";
  const bp = ctx.createBiquadFilter();
  bp.type = "bandpass";
  bp.frequency.value = 1300;
  bp.Q.value = 2.2;
  const env = ctx.createGain();
  env.gain.value = 0;
  const vib = ctx.createOscillator();
  const vibAmt = ctx.createGain();
  vib.frequency.value = 5.3;
  vibAmt.gain.value = 5;
  vib.connect(vibAmt).connect(reed.frequency);
  reed.connect(bp).connect(env).connect(out);
  reed.start();
  vib.start();
  const notes = [587.33, 659.25, 739.99, 880, 739.99, 659.25, 587.33, 493.88];
  let i = 0;
  const id = setInterval(() => {
    const t = ctx.currentTime;
    reed.frequency.setTargetAtTime(notes[i++ % notes.length], t, 0.12);
    env.gain.cancelScheduledValues(t);
    env.gain.setTargetAtTime(0.06, t, 0.35);
    env.gain.setTargetAtTime(0.0, t + 2.2, 0.6);
  }, 3200);
  return () => clearInterval(id);
};

const synthWater = (ctx, out) => {
  const src = ctx.createBufferSource();
  src.buffer = noiseBuffer(ctx, 3);
  src.loop = true;
  const bp = ctx.createBiquadFilter();
  bp.type = "bandpass";
  bp.frequency.value = 1700;
  bp.Q.value = 0.6;
  const hp = ctx.createBiquadFilter();
  hp.type = "highpass";
  hp.frequency.value = 380;
  const g = ctx.createGain();
  g.gain.value = 0.22;
  [0.31, 0.53].forEach((f) => {
    const l = ctx.createOscillator();
    const a = ctx.createGain();
    l.frequency.value = f;
    a.gain.value = 0.06;
    l.connect(a).connect(g.gain);
    l.start();
  });
  src.connect(bp).connect(hp).connect(g).connect(out);
  src.start();
};

const synthDhol = (ctx, out) => {
  const noise = noiseBuffer(ctx, 0.3);
  let t = ctx.currentTime + 0.05;
  for (let i = 0; i < 14; i++) {
    const big = i === 13;
    const o = ctx.createOscillator();
    const g = ctx.createGain();
    o.frequency.setValueAtTime(big ? 150 : 125, t);
    o.frequency.exponentialRampToValueAtTime(big ? 48 : 60, t + 0.2);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(big ? 0.9 : 0.35 + i * 0.03, t + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, t + (big ? 0.6 : 0.22));
    o.connect(g).connect(out);
    o.start(t);
    o.stop(t + 0.7);
    if (i % 2) {
      const n = ctx.createBufferSource();
      n.buffer = noise;
      const hp = ctx.createBiquadFilter();
      hp.type = "highpass";
      hp.frequency.value = 2500;
      const ng = ctx.createGain();
      ng.gain.setValueAtTime(0.12, t);
      ng.gain.exponentialRampToValueAtTime(0.0001, t + 0.07);
      n.connect(hp).connect(ng).connect(out);
      n.start(t);
    }
    t += Math.max(0.07, 0.2 - i * 0.011);
  }
};

export class Ambient {
  constructor() {
    this.on = false;
    this.ctx = null;
    this.dholDone = false;
  }

  async enable() {
    if (!this.ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      const ctx = new AC();
      this.ctx = ctx;
      this.master = ctx.createGain();
      this.master.gain.value = 0;
      this.master.connect(ctx.destination);
      this.sky = ctx.createGain();
      this.water = ctx.createGain();
      this.drum = ctx.createGain();
      [this.sky, this.water].forEach((g) => {
        g.gain.value = 0;
        g.connect(this.master);
      });
      this.drum.gain.value = 0.8;
      this.drum.connect(this.master);
      const [pad, dhol, water] = await Promise.all(["shehnai", "dhol-roll", "fountain"].map((n) => loadFile(ctx, n)));
      if (pad) loop(ctx, pad, this.sky);
      else this.stopPad = synthPad(ctx, this.sky);
      if (water) loop(ctx, water, this.water);
      else synthWater(ctx, this.water);
      this.dholBuf = dhol;
      this.sources = { shehnai: pad ? "file" : "synth", dhol: dhol ? "file" : "synth", fountain: water ? "file" : "synth" };
    }
    await this.ctx.resume();
    this.on = true;
    this.master.gain.setTargetAtTime(0.9, this.ctx.currentTime, 0.4);
  }

  disable() {
    if (!this.ctx) return;
    this.on = false;
    this.master.gain.setTargetAtTime(0, this.ctx.currentTime, 0.12);
  }

  zones(sky, water) {
    if (!this.on) return;
    const t = this.ctx.currentTime;
    this.sky.gain.setTargetAtTime(sky * 0.55, t, 0.7);
    this.water.gain.setTargetAtTime(water * 0.6, t, 0.7);
  }

  dhol() {
    if (!this.on || this.dholDone) return;
    this.dholDone = true;
    if (this.dholBuf) {
      const s = this.ctx.createBufferSource();
      s.buffer = this.dholBuf;
      s.connect(this.drum);
      s.start();
    } else synthDhol(this.ctx, this.drum);
  }

  pause() {
    if (this.ctx && this.ctx.state === "running") this.ctx.suspend();
  }

  resume() {
    if (this.ctx && this.on) this.ctx.resume();
  }
}
