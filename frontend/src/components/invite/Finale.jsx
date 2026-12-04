import { useMemo, useCallback, useEffect, useRef, useState } from "react";
import { Download, Share2 } from "lucide-react";
import { cardBlob, drawShareCard } from "@/lib/sharecard";
import { spriteUrl } from "@/components/invite/SpriteLantern";
import { BUTTER } from "@/lib/device";
import { ChapterLinks } from "@/components/invite/ChapterLinks";
import { buildGreeting } from "@/lib/greeting";
import { CONFIG } from "@/lib/config";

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

// The official WhatsApp mark (phone in a speech bubble), in WhatsApp green.
const WhatsAppGlyph = () => (
  <svg className="fv-wa" width="20" height="20" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
    <path
      fill="#25D366"
      d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"
    />
  </svg>
);

// The keepsake greets the guest with the page's own rules ("Dear Priya & family", "Dear Sharma Family", "Dear Guest").
const ShareCard = ({ copy, palace, wish, apiRef }) => {
  const greeting = useMemo(() => buildGreeting(window.location.search, CONFIG.greeting), []);
  const canvasRef = useRef(null);
  const [blob, setBlob] = useState(null);
  const [cardSrc, setCardSrc] = useState(null);
  const [canFiles, setCanFiles] = useState(false);
  useEffect(() => {
    let live = true;
    // Phones draw on a detached canvas (never in the DOM, dropped after toBlob) and show the result as an <img>.
    let cv = BUTTER ? document.createElement("canvas") : canvasRef.current;
    let url = null;
    drawShareCard(cv, { greeting, wish, line: copy.cardLine, tag: copy.hashtag, palace }).then(async (fontsOk) => {
      const b = await cardBlob(cv);
      if (!live) return;
      setBlob(b);
      apiRef.current.card = { w: cv.width, h: cv.height, fontsOk, bytes: b.size };
      if (BUTTER) {
        cv.width = 0;
        cv = null;
        url = URL.createObjectURL(b);
        setCardSrc(url);
      }
      const file = new File([b], "vihaan-tara-invite.png", { type: "image/png" });
      setCanFiles(Boolean(navigator.canShare && navigator.share && navigator.canShare({ files: [file] })));
    });
    return () => {
      live = false;
      if (url) URL.revokeObjectURL(url);
    };
  }, [copy, greeting, wish, palace, apiRef]);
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
      {BUTTER ? (
        <img className="fv-card-canvas" src={cardSrc || undefined} width="1080" height="1920" alt={`${greeting}. ${wish ? `“${wish}”. ` : ""}${copy.cardLine}. ${copy.hashtag}`} data-testid="share-card-image" />
      ) : (
        <canvas ref={canvasRef} className="fv-card-canvas" data-testid="share-card-canvas" role="img" aria-label={`${greeting}. ${wish ? `“${wish}”. ` : ""}${copy.cardLine}. ${copy.hashtag}`} />
      )}
      <div className={`fv-actions${canFiles ? " has-share" : ""}`} data-testid="share-actions">
        <button type="button" className="btn fv-act" onClick={download} disabled={!blob} data-testid="share-download-button">
          <Download size={20} strokeWidth={1.6} aria-hidden="true" />
          <span>{copy.download}</span>
        </button>
        <button type="button" className="btn btn-ghost fv-act" onClick={whatsapp} aria-label="Share on WhatsApp" data-testid="share-whatsapp-button">
          <WhatsAppGlyph />
          <span>{copy.whatsapp}</span>
        </button>
        {canFiles && (
          <button type="button" className="btn btn-ghost fv-act" onClick={share} data-testid="share-native-button">
            <Share2 size={20} strokeWidth={1.6} aria-hidden="true" />
            <span>{copy.share}</span>
          </button>
        )}
      </div>
    </div>
  );
};

// Clears the first-visit flag and reloads with the cloud intro, keeping ?guest=.
const replayIntro = (e) => {
  e.preventDefault();
  try {
    window.localStorage.removeItem("vt-intro-seen");
  } catch (err) {
    // storage blocked: ?intro still forces the intro
  }
  const guest = new URLSearchParams(window.location.search).get("guest");
  window.location.href = `/?intro${guest ? `&guest=${encodeURIComponent(guest)}` : ""}`;
};

// The gold Pinyon "&" accent, as in the header names.
const Names = ({ text }) => {
  const [first, second] = text.split(" & ");
  return second ? <>{first}<b className="amp">&amp;</b>{second}</> : text;
};

export const Finale = ({ copy, guest, invited, palace, reduced, phone, apiRef, scrollBy, onCard, onJump, closing }) => {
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
        if (!e.isIntersecting || reduced || BUTTER) return;
        io.disconnect();
        import("@/lib/finalefx").then(({ mountFinaleFireworks, mountSwarm }) => {
          if (!sectionRef.current) return;
          bursts.current = mountFinaleFireworks(fwRef.current, sectionRef.current, phone);
          t.push(setTimeout(() => (swarm.current = mountSwarm(lanRef.current, sectionRef.current, phone)), 0));
        });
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
    // Phones: no flight; straight to the confirmation and the share card.
    if (BUTTER) {
      window.dispatchEvent(new CustomEvent("lantern-released"));
      if (onCard) onCard();
      setState("released");
      return;
    }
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
      {BUTTER ? (
        // Phones: one painted sky (lanterns and bursts) instead of the live canvases.
        <img className="layer fv-plate" src="/finale/plate-phone-v5.webp" alt="" width="1080" height="1920" loading="lazy" decoding="async" data-testid="finale-sky-plate" />
      ) : (
        <>
          <div className="layer twinkles" aria-hidden="true">
            {TWINKLES.map((st, i) => (
              <i key={i} style={st} />
            ))}
          </div>
          <canvas ref={lanRef} className="layer fv-lanterns" aria-hidden="true" data-testid="finale-lanterns" />
          <canvas ref={fwRef} className="layer" aria-hidden="true" data-testid="finale-fireworks" />
        </>
      )}
      <div className="horizon" aria-hidden="true" />

      <form className="arch" ref={cardRef} autoComplete="off" onSubmit={release} data-testid="wish-card">
        <svg className="garland" ref={garlandRef} aria-hidden="true" />
        <div className="glints" ref={glintsRef} aria-hidden="true" />
        {state !== "released" ? (
          <>
            <p className="kicker">{copy.kicker}</p>
            <h2 id="finale-title" className="names"><Names text={copy.names} /></h2>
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
            <h2 id="finale-title" className="names"><Names text={copy.names} /></h2>
            <ShareCard copy={copy} palace={palace} wish={wish.trim()} apiRef={apiRef} />
          </>
        )}
      </form>
      {flying && <MyLantern top={flying.top} name={name || copy.noName} reduced={reduced} />}

      <footer className="closing" data-testid="site-footer">
        <p data-testid="closing-line">{closing.line}</p>
        <ChapterLinks className="fv-quick" testId="footer-chapters" label="Chapters" onJump={onJump}>
          <li>
            <a href="/?intro" onClick={replayIntro} data-testid="footer-replay-intro">
              Replay the intro
            </a>
          </li>
        </ChapterLinks>
        <a className="made-with" href={closing.footer.href} target="_blank" rel="noopener" data-testid="footer-emergent-link">
          <span className="mw-brand">{closing.footer.brand}</span>
          <span className="mw-cta">{closing.footer.cta}</span>
        </a>
      </footer>
    </section>
  );
};
