// Synthesised camera shutter: two filtered noise bursts (no samples, no URLs).
export function playShutter() {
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
      src.connect(bp).connect(g).connect(ctx.destination);
      src.start(t0 + at);
    };
    burst(0, 0.04, 3400, 0.9);
    burst(0.085, 0.055, 1900, 0.65);
    setTimeout(() => ctx.close && ctx.close().catch(() => {}), 700);
  } catch (e) {
    /* audio unavailable: stay silent */
  }
}
