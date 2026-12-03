import { sfx, sfxOut } from "@/lib/sfx";
// Synthesised camera shutter: two filtered noise bursts (no samples, no URLs).
export function playShutter() {
  if (!sfx.on) return;
  try {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    const ctx = new AC();
    if (ctx.state === "suspended" && ctx.resume) ctx.resume().catch(() => {});
    const t0 = ctx.currentTime + 0.01;
    const burst = (at, dur, freq, gain) => {
      const len = Math.max(1, Math.floor(ctx.sampleRate * dur));
      const buf = ctx.createBuffer(1, len, ctx.sampleRate);
      const d = buf.getChannelData(0);
      for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 3);
      const src = ctx.createBufferSource();
      src.buffer = buf;
      const bp = ctx.createBiquadFilter();
      bp.type = "bandpass";
      bp.frequency.value = freq;
      bp.Q.value = 0.8;
      const g = ctx.createGain();
      g.gain.value = gain;
      src.connect(bp).connect(g).connect(sfxOut(ctx));
      src.start(t0 + at);
    };
    burst(0, 0.04, 3400, 0.9);
    burst(0.085, 0.055, 1900, 0.65);
    setTimeout(() => ctx.close && ctx.close().catch(() => {}), 700);
  } catch (e) {
    /* audio unavailable: stay silent */
  }
}

// 120ms white flash; never blocks input or scrolling.
export function shutterFlash() {
  const d = document.createElement("div");
  d.className = "shutter-flash";
  d.setAttribute("aria-hidden", "true");
  document.body.appendChild(d);
  setTimeout(() => d.remove(), 220);
}

// Photo-taken nod: flash (skipped under reduced motion) and the click only when sound is on.
export function shutterNod({ reduced }) {
  if (!reduced) shutterFlash();
  playShutter();
}
