// Effect sounds (fireworks thumps, shutter click, dhol tap) play only while the song is playing, at 40% (REQ-507).
export const sfx = { on: false };
const outs = new WeakMap();
export const sfxOut = (ctx) => {
  let g = outs.get(ctx);
  if (!g) {
    g = ctx.createGain();
    g.gain.value = 0.4;
    g.connect(ctx.destination);
    outs.set(ctx, g);
  }
  return g;
};
