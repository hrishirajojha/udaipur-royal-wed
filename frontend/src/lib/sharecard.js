import { lanternSprite } from "@/lib/skyswarm";
// The 1080x1920 gold-framed share card, drawn once the site fonts are ready.
const W = 1080;
const H = 1920;
const GOLD = "#C9A24B";
const IVORY = "#F7EBD3";

const loadImage = (src) =>
  new Promise((res, rej) => {
    const im = new Image();
    im.onload = () => res(im);
    im.onerror = rej;
    im.src = src;
  });

const CG = '"Cormorant Garamond", "Cormorant Fallback", serif';
const FONTS = ['italic 300 56px "Cormorant Garamond"', 'italic 500 40px "Cormorant Garamond"', '500 40px "Cormorant Garamond"'];

export async function cardFontsReady() {
  await Promise.all(FONTS.map((f) => document.fonts.load(f)));
  await document.fonts.ready;
  return FONTS.every((f) => document.fonts.check(f));
}

// Same lantern design as the page (reference sprite), body centred on (x, y).
// Phones never load boot-sky.js, so they draw the same sprite from its exported file.
let still = null;
const lantern = (g, x, y, s, a) => {
  const w = Math.round(22 * s);
  const spr = still ? { img: still, width: 2 * w, height: (2 * w * still.naturalHeight) / still.naturalWidth } : lanternSprite(w);
  g.save();
  g.globalAlpha = a;
  g.drawImage(spr.img || spr, x - w, y - 1.05 * spr.height / 2, spr.width, spr.height);
  g.restore();
};

// Greedy word wrap into at most `max` lines; returns null if it doesn't fit at this font.
const wrap = (g, text, maxW, max) => {
  const lines = [];
  let cur = "";
  for (const w of text.split(/\s+/).filter(Boolean)) {
    const t = cur ? `${cur} ${w}` : w;
    if (g.measureText(t).width <= maxW) cur = t;
    else {
      if (!cur || g.measureText(w).width > maxW) return null;
      lines.push(cur);
      cur = w;
    }
  }
  if (cur) lines.push(cur);
  return lines.length <= max ? lines : null;
};

// Largest size (down to min) at which the text wraps into `max` lines; the last resort hard-breaks by characters.
const fitLines = (g, text, font, size, min, maxW, max) => {
  for (let s = size; s >= min; s -= 2) {
    g.font = font.replace("{s}", s);
    const lines = wrap(g, text, maxW, max);
    if (lines) return { s, lines };
  }
  g.font = font.replace("{s}", min);
  const per = Math.ceil(text.length / max);
  return { s: min, lines: Array.from({ length: max }, (_, i) => text.slice(i * per, (i + 1) * per)).filter(Boolean) };
};

export async function drawShareCard(canvas, { greeting, wish, line, tag, palace }) {
  canvas.width = W;
  canvas.height = H;
  const g = canvas.getContext("2d");
  const fontsOk = await cardFontsReady();
  const img = await loadImage(palace);
  if (!window.__bootSky && !still) still = await loadImage("/chapters/m/lantern.webp");

  const sky = g.createLinearGradient(0, 0, 0, H);
  sky.addColorStop(0, "#0B1230");
  sky.addColorStop(0.55, "#1C2760");
  sky.addColorStop(1, "#0B1230");
  g.fillStyle = sky;
  g.fillRect(0, 0, W, H);

  // Round twinkles and a few lanterns, fixed positions.
  for (let i = 0; i < 70; i++) {
    const x = (i * 197) % W;
    const y = 120 + ((i * 331) % 820);
    g.fillStyle = `rgba(247,235,211,${0.25 + ((i * 13) % 7) / 14})`;
    g.beginPath();
    g.arc(x, y, 1.4 + (i % 3) * 0.8, 0, Math.PI * 2);
    g.fill();
  }
  [[150, 340, 1.1], [930, 300, 0.9], [985, 650, 0.75], [95, 660, 0.75], [880, 930, 1.0], [190, 940, 0.9]].forEach(([x, y, s]) => lantern(g, x, y, s, 0.95));

  // Night palace across the lake.
  const pw = W - 120;
  const ph = (img.height / img.width) * pw;
  const py = H - 140 - ph;
  g.drawImage(img, 60, py, pw, ph);
  const fade = g.createLinearGradient(0, py - 10, 0, py + 160);
  fade.addColorStop(0, "rgba(28,39,96,1)");
  fade.addColorStop(1, "rgba(28,39,96,0)");
  g.fillStyle = fade;
  g.fillRect(60, py - 10, pw, 40);
  const water = g.createLinearGradient(0, H - 420, 0, H - 60);
  water.addColorStop(0, "rgba(11,18,48,0)");
  water.addColorStop(1, "rgba(11,18,48,0.95)");
  g.fillStyle = water;
  g.fillRect(0, H - 420, W, 380);

  // Gold frame with an arched top.
  g.strokeStyle = GOLD;
  g.lineWidth = 6;
  g.strokeRect(36, 36, W - 72, H - 72);
  g.lineWidth = 2;
  g.beginPath();
  g.moveTo(66, H - 66);
  g.lineTo(66, 420);
  g.bezierCurveTo(66, 210, 300, 86, W / 2, 66);
  g.bezierCurveTo(W - 300, 86, W - 66, 210, W - 66, 420);
  g.lineTo(W - 66, H - 66);
  g.closePath();
  g.stroke();

  g.textAlign = "center";
  g.textBaseline = "alphabetic";
  g.fillStyle = GOLD;
  g.font = `italic 300 96px ${CG}`;
  g.fillText("V & T", W / 2, 300);

  // Keepsake: the guest greeting, then the guest's own wish in quotes. Plain fillText only, so any markup shows literally.
  const maxW = W - 220;
  g.fillStyle = IVORY;
  const one = fitLines(g, greeting, `italic 300 {s}px ${CG}`, 120, 84, maxW, 1);
  const gr = g.measureText(one.lines[0]).width <= maxW && one.lines.join(" ") === greeting ? one : fitLines(g, greeting, `italic 300 {s}px ${CG}`, 120, 60, maxW, 2);
  const gl = gr.s * 1.12;
  let y = 470 - ((gr.lines.length - 1) * gl) / 2;
  gr.lines.forEach((t, i) => g.fillText(t, W / 2, y + i * gl));
  y += (gr.lines.length - 1) * gl;
  if (wish) {
    g.fillStyle = GOLD;
    const wl = fitLines(g, `\u201C${wish}\u201D`, `italic 500 {s}px ${CG}`, 62, 34, maxW - 40, 3);
    const lh = wl.s * 1.22;
    wl.lines.forEach((t, i) => g.fillText(t, W / 2, y + 96 + i * lh));
  }
  g.fillStyle = IVORY;
  // Label style: Cormorant 500, uppercase, .18em tracking (where the canvas supports letterSpacing).
  const label = line.toUpperCase();
  const track = (px) => { if ("letterSpacing" in g) g.letterSpacing = `${Math.round(px * 0.18)}px`; };
  let ls = 36;
  for (; ls > 22; ls -= 2) {
    g.font = `500 ${ls}px ${CG}`;
    track(ls);
    if (g.measureText(label).width <= maxW) break;
  }
  g.font = `500 ${ls}px ${CG}`;
  track(ls);
  g.fillText(label, W / 2, 880);
  if ("letterSpacing" in g) g.letterSpacing = "0px";
  g.fillStyle = GOLD;
  g.fillRect(W / 2 - 60, 925, 120, 2);
  g.font = `italic 300 64px ${CG}`;
  g.fillText(tag, W / 2, H - 120);
  return fontsOk;
}

export const cardBlob = (canvas) => new Promise((res) => canvas.toBlob(res, "image/png"));
