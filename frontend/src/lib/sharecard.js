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

const FONTS = ['120px "Pinyon Script"', '60px "Italiana"', '40px "Tenor Sans"', 'italic 300 56px "Cormorant Garamond"'];

export async function cardFontsReady() {
  await Promise.all(FONTS.map((f) => document.fonts.load(f)));
  await document.fonts.ready;
  return FONTS.every((f) => document.fonts.check(f));
}

const fit = (g, text, font, size, maxW, min) => {
  let s = size;
  for (; s > min; s -= 2) {
    g.font = font.replace("{s}", s);
    if (g.measureText(text).width <= maxW) break;
  }
  return s;
};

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

export async function drawShareCard(canvas, { invited, line, tag, palace }) {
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
  g.font = '86px "Pinyon Script"';
  g.fillText("V & T", W / 2, 300);

  // "{Name} is invited": one line if it fits, else the name on its own line.
  const maxW = W - 220;
  g.fillStyle = IVORY;
  const one = fit(g, invited.full, '{s}px "Pinyon Script"', 136, maxW, 92);
  g.font = `${one}px "Pinyon Script"`;
  if (g.measureText(invited.full).width <= maxW) {
    g.fillText(invited.full, W / 2, 560);
  } else {
    const s = fit(g, invited.name, '{s}px "Pinyon Script"', 120, maxW, 48);
    g.font = `${s}px "Pinyon Script"`;
    g.fillText(invited.name, W / 2, 520);
    g.font = '104px "Pinyon Script"';
    g.fillText(invited.rest, W / 2, 650);
  }

  g.fillStyle = IVORY;
  const ls = fit(g, line, '{s}px "Tenor Sans"', 38, maxW, 24);
  g.font = `${ls}px "Tenor Sans"`;
  g.fillText(line, W / 2, 770);
  g.fillStyle = GOLD;
  g.fillRect(W / 2 - 60, 815, 120, 2);
  g.font = '58px "Italiana"';
  g.fillText(tag, W / 2, H - 120);
  return fontsOk;
}

export const cardBlob = (canvas) => new Promise((res) => canvas.toBlob(res, "image/png"));
