import { addEngine, addTask } from "@/lib/scheduler";
import { useCallback, useEffect, useRef, useState } from "react";
import { Download, MessageCircle, Share2 } from "lucide-react";
import { cardBlob, drawShareCard } from "@/lib/sharecard";
import { spriteUrl } from "@/components/invite/SpriteLantern";
import { lanternSprite } from "@/lib/skyswarm";

const KEY = "vihaan-tara-wish";
const MAX = 80;

const store = {
  read: () => {
    try {
      const v = JSON.parse(window.localStorage.getItem(KEY) || "null");
      return v && typeof v.wish === "string" ? v : null;
    } catch {
      return null;
    }
  },
  write: (v) => {
    try {
      window.localStorage.setItem(KEY, JSON.stringify(v));
      return true;
    } catch {
      return false;
    }
  },
};

const FW = {
  phone: { maxParticles: 600, trailScale: 0.7, maxDpr: 1, smoke: false, glow: false, interval: [1600, 3000], openingSalvo: 1, minY: 0.06, maxY: 0.3, titleBottom: 0, interactive: false },
  desktop: { interval: [1600, 3000], openingSalvo: 2, minY: 0.06, maxY: 0.3, titleBottom: 0, interactive: false },
};

// The finale's own RoyalFireworks instance (same /vendor/fireworks.js, reference options); paused while off screen.
const mountFinaleFireworks = (canvas, section, phone) => {
  if (!window.RoyalFireworks) return null;
  const fw = window.RoyalFireworks.mount(canvas, phone ? FW.phone : FW.desktop);
  fw.pause();
  let on = false;
  const io = new IntersectionObserver(([e]) => ((on = e.isIntersecting), on ? fw.play() : fw.pause()));
  io.observe(section);
  const drop = addEngine("finale-fireworks", () => on, phone ? 1 : 2);
  return { fw, stop: () => (io.disconnect(), drop(), fw.pause(), fw.destroy && fw.destroy()) };
};

// Reference lantern swarm (opening sprite), drawn by the shared scheduler; stopped and cleared off screen.
const mountSwarm = (canvas, section, phone) => {
  const g = canvas.getContext("2d");
  const L = Array.from({ length: phone ? 18 : 34 }, () => {
    const w = Math.round(8 + Math.random() ** 1.6 * (phone ? 34 : 50));
    return { s: lanternSprite(w), x: Math.random(), y: Math.random() * 1.1, v: (0.25 + Math.random() * 0.5) * (0.5 + w / 50), ph: Math.random() * 6.3, a: 0.55 + Math.random() * 0.45 };
  });
  let W = 0;
  let H = 0;
  const size = () => {
    const d = Math.min(window.devicePixelRatio || 1, phone ? 1 : 1.5);
    W = canvas.clientWidth;
    H = canvas.clientHeight;
    canvas.width = W * d;
    canvas.height = H * d;
    g.setTransform(d, 0, 0, d, 0, 0);
  };
  const ro = new ResizeObserver(size);
  ro.observe(canvas);
  size();
  const tick = (t) => {
    if (!W) return;
    g.clearRect(0, 0, W, H);
    for (const o of L) {
      o.y -= o.v / H;
      if (o.y < -0.15) {
        o.y = 1.1;
        o.x = Math.random();
      }
      const w = o.s.width / 2;
      g.globalAlpha = o.a * (0.85 + 0.15 * Math.sin(t / 180 + o.ph * 5));
      g.drawImage(o.s, o.x * W + Math.sin(t / 1600 + o.ph) * 8 - w, o.y * H, w * 2, o.s.height);
    }
  };
  const task = addTask({ name: "finale-lanterns", canvases: 1, el: section, tick, onStop: () => g.clearRect(0, 0, W, H) });
  return { count: L.length, stop: () => (task.remove(), ro.disconnect()) };
};

// Marigold + rose garland along the arch curve, and 16 gold glints on the border (reference dress()).
const dress = (card, garland, glints) => {
  const w = card.offsetWidth;
  const r = w / 2;
  garland.setAttribute("viewBox", `0 0 ${w} ${r}`);
  garland.style.height = `${r}px`;
  let s = "";
  const n = Math.round(w / 22);
  for (let i = 0; i <= n; i++) {
    const a = Math.PI + (i / n) * Math.PI;
    const rr = r - 2;
    const x = r + Math.cos(a) * rr;
    const y = r + Math.sin(a) * rr;
    if (y > r * 0.62) continue;
    const rose = i % 4 === 2;
    const col = rose ? "#C2406F" : i % 2 ? "#F2A93B" : "#E8892B";
    const rad = rose ? 7 : 8.5;
    s += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${rad}" fill="${col}"/><circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${(rad * 0.45).toFixed(1)}" fill="${rose ? "#E36A95" : "#FFD27A"}"/>`;
    if (i % 3 === 0) {
      const lx = (x + Math.cos(a + 1.4) * 11).toFixed(1);
      const ly = (y + Math.sin(a + 1.4) * 11).toFixed(1);
      s += `<ellipse cx="${lx}" cy="${ly}" rx="7" ry="3" fill="#4F7A2E" transform="rotate(${(a * 57.3 + 90).toFixed(0)} ${lx} ${ly})"/>`;
    }
  }
  garland.innerHTML = s;
  let b = "";
  for (let i = 0; i < 16; i++) {
    let x;
    let y;
    if (Math.random() < 0.6) {
      const a = Math.PI + Math.random() * Math.PI;
      x = r + Math.cos(a) * (r + 4);
      y = r + Math.sin(a) * (r + 4);
    } else {
      x = Math.random() < 0.5 ? -2 : w + 2;
      y = r + Math.random() * (card.offsetHeight - r);
    }
    b += `<b style="left:${x.toFixed(0)}px;top:${y.toFixed(0)}px;animation-delay:${(Math.random() * 2.4).toFixed(2)}s"></b>`;
  }
  glints.innerHTML = b;
};

const TWINKLES = Array.from({ length: 70 }, () => {
  const s = `${(Math.random() * 2.2 + 0.8).toFixed(1)}px`;
  return { left: `${(Math.random() * 100).toFixed(2)}%`, top: `${(Math.random() * 70).toFixed(2)}%`, width: s, height: s, animationDelay: `${(Math.random() * 3).toFixed(2)}s` };
});

// The guest's lantern lifts off from the card (reference .myl), carrying the name as plain text.
const MyLantern = ({ top, name, reduced }) => {
  const ref = useRef(null);
  useEffect(() => {
    const el = ref.current;
    if (reduced) return undefined;
    let id = requestAnimationFrame(() => {
      id = requestAnimationFrame(() => {
        el.style.transform = `translateY(${-(top + 200)}px) translateX(${(Math.random() * 60 - 30) | 0}px)`;
        el.style.opacity = "0";
      });
    });
    return () => cancelAnimationFrame(id);
  }, [top, reduced]);
  return (
    <div className="myl" ref={ref} style={{ top: top + 10 }} data-testid="finale-guest-lantern">
      <img src={spriteUrl(70)} alt="" />
      <span>{name}</span>
    </div>
  );
};

const ShareCard = ({ copy, invited, palace, wish, apiRef }) => {
  const canvasRef = useRef(null);
  const [blob, setBlob] = useState(null);
  const [canFiles, setCanFiles] = useState(false);
  useEffect(() => {
    let live = true;
    drawShareCard(canvasRef.current, { invited, line: copy.cardLine, tag: copy.hashtag, palace }).then(async (fontsOk) => {
      const b = await cardBlob(canvasRef.current);
      if (!live) return;
      setBlob(b);
      apiRef.current.card = { w: canvasRef.current.width, h: canvasRef.current.height, fontsOk, bytes: b.size };
      const file = new File([b], "vihaan-tara-invite.png", { type: "image/png" });
      setCanFiles(Boolean(navigator.canShare && navigator.share && navigator.canShare({ files: [file] })));
    });
    return () => {
      live = false;
    };
  }, [copy, invited, palace, apiRef]);
  const download = () => {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "vihaan-tara-invite.png";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  };
  const shareUrl = () => `${window.location.origin}${window.location.pathname}${window.location.search}`;
  const whatsapp = () => window.open(`https://wa.me/?text=${encodeURIComponent(`${copy.shareText} ${shareUrl()}`)}`, "_blank", "noopener");
  const share = () => navigator.share({ files: [new File([blob], "vihaan-tara-invite.png", { type: "image/png" })], title: copy.shareTitle, text: shareUrl() }).catch(() => {});
  return (
    <div className="fv-share" data-testid="share-card">
      <p className="fv-share-kicker">{copy.sentLine}</p>
      {wish && (
        <p className="fv-wish" data-testid="finale-wish-text">
          “{wish}”
        </p>
      )}
      <canvas ref={canvasRef} className="fv-card-canvas" data-testid="share-card-canvas" role="img" aria-label={`${invited.full}. ${copy.cardLine}. ${copy.hashtag}`} />
      <div className="fv-actions">
        <button type="button" className="btn" onClick={download} disabled={!blob} data-testid="share-download-button">
          <Download size={18} strokeWidth={1.5} aria-hidden="true" />
          {copy.download}
        </button>
        <button type="button" className="btn btn-ghost" onClick={whatsapp} data-testid="share-whatsapp-button">
          <MessageCircle size={18} strokeWidth={1.5} aria-hidden="true" />
          {copy.whatsapp}
        </button>
        {canFiles && (
          <button type="button" className="btn btn-ghost" onClick={share} data-testid="share-native-button">
            <Share2 size={18} strokeWidth={1.5} aria-hidden="true" />
            {copy.share}
          </button>
        )}
      </div>
    </div>
  );
};

export const Finale = ({ copy, guest, invited, palace, reduced, phone, apiRef, scrollBy, onCard, closing }) => {
  const saved = useRef(store.read()).current;
  const [state, setState] = useState(saved ? "released" : "idle");
  const [wish, setWish] = useState(saved ? saved.wish : "");
  const [name] = useState(saved ? saved.name : guest);
  const [flying, setFlying] = useState(null);
  const fwRef = useRef(null);
  const lanRef = useRef(null);
  const bursts = useRef(null);
  const swarm = useRef(null);
  const sectionRef = useRef(null);
  const cardRef = useRef(null);
  const garlandRef = useRef(null);
  const glintsRef = useRef(null);
  const inputRef = useRef(null);
  const btnRef = useRef(null);
  const timers = useRef([]);

  useEffect(() => {
    apiRef.current = {
      ...(apiRef.current || {}),
      state: () => state,
      phase: () => (state === "released" ? 3 : flying ? 1 : 0),
      live: () => (flying ? 1 : 0),
      lanterns: () => (swarm.current ? swarm.current.count : 0),
      fromStorage: Boolean(saved),
    };
  }, [apiRef, state, flying, saved]);

  // The wrapper behind the finale takes the finale's top colour exactly where it starts (REQ-533).
  useEffect(() => {
    const sec = sectionRef.current;
    const wrap = sec.closest(".invite");
    const set = () => wrap.style.setProperty("--fin-top", `${sec.offsetTop}px`);
    const ro = new ResizeObserver(set);
    ro.observe(wrap);
    set();
    return () => ro.disconnect();
  }, []);

  // While the amber bottom is on screen, the page canvas past the footer (iOS bounce) is amber too, not the opening indigo.
  useEffect(() => {
    const root = document.documentElement;
    const io = new IntersectionObserver(([e]) => (root.style.backgroundColor = e.isIntersecting ? "#f0a04b" : ""));
    io.observe(sectionRef.current.querySelector(".closing"));
    return () => (io.disconnect(), (root.style.backgroundColor = ""));
  }, []);

  useEffect(() => {
    const ro = new ResizeObserver(() => dress(cardRef.current, garlandRef.current, glintsRef.current));
    ro.observe(cardRef.current);
    return () => ro.disconnect();
  }, []);

  // Phone budget: tell chapter effects to stand down while the finale (2 canvases) is on screen.
  useEffect(() => {
    if (!phone) return undefined;
    const io = new IntersectionObserver(([e]) => window.dispatchEvent(new CustomEvent("finale-visible", { detail: e.isIntersecting })), { rootMargin: "20% 0px" });
    io.observe(sectionRef.current);
    return () => io.disconnect();
  }, [phone]);

  // Sprites, canvases and the fireworks engine are created only when the finale is a screen away.
  useEffect(() => {
    const t = timers.current;
    const io = new IntersectionObserver(
      ([e]) => {
        if (!e.isIntersecting || reduced) return;
        io.disconnect();
        bursts.current = mountFinaleFireworks(fwRef.current, sectionRef.current, phone);
        t.push(setTimeout(() => (swarm.current = mountSwarm(lanRef.current, sectionRef.current, phone)), 0));
      },
      { rootMargin: "100% 0px" },
    );
    io.observe(sectionRef.current);
    return () => {
      io.disconnect();
      t.forEach(clearTimeout);
      if (bursts.current) bursts.current.stop();
      if (swarm.current) swarm.current.stop();
    };
  }, [reduced, phone]);
  // Keep the input and the Release button above the on-screen keyboard.
  const keepVisible = useCallback(() => {
    const vv = window.visualViewport;
    const btn = btnRef.current;
    if (!vv || !btn || document.activeElement !== inputRef.current) return;
    const bottom = vv.offsetTop + vv.height;
    const r = btn.getBoundingClientRect();
    const top = inputRef.current.getBoundingClientRect().top;
    if (r.bottom > bottom - 12) scrollBy(r.bottom - bottom + 24);
    else if (top < vv.offsetTop + 12) scrollBy(top - vv.offsetTop - 24);
  }, [scrollBy]);
  useEffect(() => {
    const vv = window.visualViewport;
    if (!vv) return undefined;
    vv.addEventListener("resize", keepVisible);
    vv.addEventListener("scroll", keepVisible);
    return () => {
      vv.removeEventListener("resize", keepVisible);
      vv.removeEventListener("scroll", keepVisible);
    };
  }, [keepVisible]);

  const release = (e) => {
    e.preventDefault();
    const w = wish.trim();
    const card = cardRef.current;
    if (!w) {
      card.classList.remove("shake");
      void card.offsetWidth;
      card.classList.add("shake");
      inputRef.current.focus();
      return;
    }
    if (state !== "idle") return;
    store.write({ wish: w, name, at: new Date().toISOString() });
    inputRef.current.blur();
    setState("releasing");
    setFlying({ top: card.offsetTop });
    window.dispatchEvent(new CustomEvent("lantern-released"));
    if (bursts.current) bursts.current.fw.salvo(5);
    const at = (ms, f) => timers.current.push(setTimeout(f, ms));
    at(reduced ? 0 : 4600, () => {
      setFlying(null);
      if (onCard) onCard();
      setState("released");
    });
  };

  const empty = !wish.trim();
  return (
    <section ref={sectionRef} className="finale" data-testid="finale" data-state={state} aria-labelledby="finale-title">
      <div className="layer twinkles" aria-hidden="true">
        {TWINKLES.map((st, i) => (
          <i key={i} style={st} />
        ))}
      </div>
      <canvas ref={lanRef} className="layer" aria-hidden="true" data-testid="finale-lanterns" />
      <canvas ref={fwRef} className="layer" aria-hidden="true" data-testid="finale-fireworks" />
      <div className="horizon" aria-hidden="true" />

      <form className="arch" ref={cardRef} autoComplete="off" onSubmit={release} data-testid="wish-card">
        <svg className="garland" ref={garlandRef} aria-hidden="true" />
        <div className="glints" ref={glintsRef} aria-hidden="true" />
        {state !== "released" ? (
          <>
            <p className="kicker">{copy.kicker}</p>
            <h2 id="finale-title" className="names">{copy.names}</h2>
            <p className="sub">{copy.sub}</p>
            <label htmlFor="wish-input">{copy.label}</label>
            <div className="field">
              <input
                id="wish-input"
                ref={inputRef}
                maxLength={MAX}
                value={wish}
                onChange={(e) => setWish(e.target.value.slice(0, MAX))}
                onFocus={() => setTimeout(keepVisible, 350)}
                placeholder={copy.placeholder}
                enterKeyHint="send"
                disabled={state !== "idle"}
                data-testid="wish-input"
              />
            </div>
            <div className="count" data-testid="wish-counter" aria-live="polite">
              {wish.length}/{MAX}
            </div>
            <button ref={btnRef} type="submit" className={`btn${empty ? " idle" : ""}`} disabled={state !== "idle"} data-testid="release-lantern-button">
              {state === "idle" ? copy.release : copy.flying}
            </button>
            <p className="note" data-testid="wish-privacy-note">{copy.note}</p>
          </>
        ) : (
          <>
            <p className="kicker">{copy.kicker}</p>
            <h2 id="finale-title" className="names">{copy.names}</h2>
            <ShareCard copy={copy} invited={invited} palace={palace} wish={wish.trim()} apiRef={apiRef} />
          </>
        )}
      </form>
      {flying && <MyLantern top={flying.top} name={name || copy.noName} reduced={reduced} />}

      <footer className="closing" data-testid="site-footer">
        <p data-testid="closing-line">{closing.line}</p>
        <a href={closing.footer.href} target="_blank" rel="noopener noreferrer" data-testid="footer-emergent-link">
          {closing.footer.label}
        </a>
      </footer>
    </section>
  );
};
