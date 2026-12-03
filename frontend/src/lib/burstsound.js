import { sfx, sfxOut } from "@/lib/sfx";
// Quiet, distant firework sounds in Web Audio (only used while the sound toggle is on).
let ctx = null;
const ac = () => {
  if (!ctx) {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    ctx = new AC();
  }
  if (ctx.state === "suspended") ctx.resume().catch(() => {});
  return ctx;
};

const noise = (c, dur) => {
  const len = Math.max(1, Math.floor(c.sampleRate * dur));
  const buf = c.createBuffer(1, len, c.sampleRate);
  const d = buf.getChannelData(0);
  for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
  return buf;
};

export function thump() {
  if (!sfx.on) return;
  const c = ac();
  if (!c) return;
  const t = c.currentTime + 0.02;
  const f = 48 + Math.random() * 36;
  const o = c.createOscillator();
  o.frequency.setValueAtTime(f * 1.9, t);
  o.frequency.exponentialRampToValueAtTime(f, t + 0.22);
  const g = c.createGain();
  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(0.09, t + 0.025);
  g.gain.exponentialRampToValueAtTime(0.0001, t + 0.9);
  const n = c.createBufferSource();
  n.buffer = noise(c, 0.5);
  const lp = c.createBiquadFilter();
  lp.type = "lowpass";
  lp.frequency.value = 260 + Math.random() * 160;
  const ng = c.createGain();
  ng.gain.setValueAtTime(0.06, t);
  ng.gain.exponentialRampToValueAtTime(0.0001, t + 0.5);
  o.connect(g).connect(sfxOut(c));
  n.connect(lp).connect(ng).connect(sfxOut(c));
  o.start(t);
  o.stop(t + 1);
  n.start(t);
}

export function crackle() {
  if (!sfx.on) return;
  const c = ac();
  if (!c) return;
  const buf = noise(c, 0.012);
  for (let i = 0; i < 16; i++) {
    const t = c.currentTime + 0.05 + Math.random() * 0.9;
    const s = c.createBufferSource();
    s.buffer = buf;
    const bp = c.createBiquadFilter();
    bp.type = "bandpass";
    bp.frequency.value = 3500 + Math.random() * 3000;
    const g = c.createGain();
    g.gain.value = 0.012 + Math.random() * 0.012;
    s.connect(bp).connect(g).connect(sfxOut(c));
    s.start(t);
  }
}
