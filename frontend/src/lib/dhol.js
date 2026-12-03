import { sfx, sfxOut } from "@/lib/sfx";
// A short dhol phrase on its own AudioContext; silent unless the song is playing (JRN-142 superseded).
let ctx = null;

const hit = (t, low) => {
  const o = ctx.createOscillator();
  const g = ctx.createGain();
  o.type = "sine";
  o.frequency.setValueAtTime(low ? 110 : 240, t);
  o.frequency.exponentialRampToValueAtTime(low ? 48 : 150, t + (low ? 0.28 : 0.09));
  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(low ? 0.9 : 0.42, t + 0.005);
  g.gain.exponentialRampToValueAtTime(0.0001, t + (low ? 0.5 : 0.16));
  o.connect(g).connect(sfxOut(ctx));
  o.start(t);
  o.stop(t + 0.55);
  if (!low) {
    const n = ctx.createBufferSource();
    const buf = ctx.createBuffer(1, Math.round(ctx.sampleRate * 0.06), ctx.sampleRate);
    const d = buf.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length);
    n.buffer = buf;
    const f = ctx.createBiquadFilter();
    f.type = "bandpass";
    f.frequency.value = 2600;
    const ng = ctx.createGain();
    ng.gain.value = 0.35;
    n.connect(f).connect(ng).connect(sfxOut(ctx));
    n.start(t);
  }
};

// dha . ge na dhin . na ge  (low = bass head, high = treble slap)
const PHRASE = [[0, true], [0.18, false], [0.27, false], [0.36, true], [0.54, false], [0.63, true], [0.72, false], [0.9, true]];

export function playDhol() {
  if (!sfx.on) return;
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return false;
  if (!ctx) ctx = new AC();
  if (ctx.state === "suspended") ctx.resume();
  const t0 = ctx.currentTime + 0.02;
  PHRASE.forEach(([dt, low]) => hit(t0 + dt, low));
  return true;
}

export const suspendDhol = () => ctx && ctx.state === "running" && ctx.suspend();
export const resumeDhol = () => ctx && ctx.state === "suspended" && ctx.resume();
