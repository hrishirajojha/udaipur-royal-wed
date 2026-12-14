import { useCallback, useEffect, useRef, useState } from "react";
import { Pause, Play, X } from "lucide-react";
import { SONG, createSong } from "@/lib/song";
import { PHONE_MQ } from "@/lib/device";

// Vinyl: the inner disc spins (CSS animation, paused with the music); the outer ring coasts a little on pause so it eases to a stop.
const Vinyl = ({ playing, coast, size }) => (
  <span className={`np-vinyl np-vinyl-${size}`} aria-hidden="true">
    <span className="np-coast" style={{ transform: `rotate(${coast}deg)` }}>
      <span className={`np-disc${playing ? " is-spinning" : ""}`}>
        <span className="np-label">
          <b>V &amp; T</b>
        </span>
      </span>
    </span>
    <span className="np-sheen" />
  </span>
);

const Bars = ({ playing }) => (
  <span className={`np-bars${playing ? " is-playing" : ""}`} aria-hidden="true" data-testid="player-eq">
    <i />
    <i />
    <i />
    <i />
  </span>
);

const Pill = ({ playing, coast, onToggle, onClose, pillRef, style, corner }) => (
  <div className={`np-pill${corner ? " is-corner" : ""}`} ref={pillRef} style={style} role="region" aria-label="Now playing" data-testid="player-pill">
    <Vinyl playing={playing} coast={coast} size="big" />
    <div className="np-text">
      <span className="np-now">
        NOW PLAYING <Bars playing={playing} />
      </span>
      <span className="np-title" data-testid="player-title">{SONG.title}</span>
      <span className="np-sub">{SONG.sub}</span>
      <a className="np-spotify" href={SONG.spotify} target="_blank" rel="noopener noreferrer" data-testid="player-spotify-link">
        Open in Spotify
      </a>
    </div>
    <button type="button" className="np-play" onClick={onToggle} aria-label={playing ? "Pause Kabira" : "Play Kabira"} data-testid="player-play-button">
      {playing ? <Pause size={24} fill="currentColor" strokeWidth={0} aria-hidden="true" /> : <Play size={24} fill="currentColor" strokeWidth={0} aria-hidden="true" />}
    </button>
    <button type="button" className="np-close" onClick={onClose} aria-label="Minimise player" data-testid="player-minimise-button">
      <X size={16} strokeWidth={2.4} aria-hidden="true" />
    </button>
  </div>
);

// Bottom of the full pill on the first screen: 24px above the top of the "SCROLL TO ENTER" cue.
const aboveCue = () => {
  const cue = document.querySelector(".journey .cue") || document.getElementById("boot-cue");
  return cue ? Math.max(16, window.innerHeight - cue.getBoundingClientRect().top + 24) : 120;
};

const useFirstScreen = () => {
  // the large first-screen card only on wide screens (900px+); tablets and phones start with the compact pill
  const [first] = useState(() => window.innerHeight >= 700 && window.innerWidth >= 900 && window.scrollY < 4);
  const phone = window.matchMedia(PHONE_MQ).matches;
  const [bottom, setBottom] = useState(first && !phone ? aboveCue : 0);
  useEffect(() => {
    if (!first || phone) return undefined;
    const on = () => setBottom(aboveCue());
    window.addEventListener("resize", on);
    const t = setTimeout(on, 50);
    return () => {
      window.removeEventListener("resize", on);
      clearTimeout(t);
    };
  }, [first, phone]);
  return [first, phone ? null : bottom];
};

export const NowPlaying = ({ apiRef }) => {
  const audioRef = useRef(null);
  const songRef = useRef(null);
  const pillRef = useRef(null);
  const miniRef = useRef(null);
  const [first, cueBottom] = useFirstScreen();
  const [playing, setPlaying] = useState(false);
  const [open, setOpen] = useState(first);
  const [corner, setCorner] = useState(!first);
  const [coast, setCoast] = useState(0);
  const [failed, setFailed] = useState(false);
  const [chip, setChip] = useState(false);

  useEffect(() => {
    const a = audioRef.current;
    const song = createSong(a, setPlaying);
    songRef.current = song;
    const fail = () => {
      song.external(false);
      setFailed(true);
    };
    const last = a.querySelector("source:last-of-type");
    last.addEventListener("error", fail);
    a.addEventListener("error", fail);
    const onPause = () => song.external(false);
    const onPlay = () => song.external(true);
    a.addEventListener("pause", onPause);
    a.addEventListener("play", onPlay);
    apiRef.current = { playing: song.playing, audio: () => a, canFade: song.canFade, failed: () => a.dataset.failed === "1" };
    return () => {
      song.dispose();
      last.removeEventListener("error", fail);
      a.removeEventListener("error", fail);
      a.removeEventListener("pause", onPause);
      a.removeEventListener("play", onPlay);
    };
  }, [apiRef]);

  useEffect(() => {
    if (failed) audioRef.current.dataset.failed = "1";
  }, [failed]);

  // The pill moves to its corner slot only after it has faded out (hidden), so the move is never a visible layout shift.
  const minimise = useCallback(() => {
    setOpen(false);
    setTimeout(() => setCorner(true), 500);
  }, []);

  // First scroll folds the first-screen pill into the corner vinyl.
  useEffect(() => {
    if (corner) return undefined;
    const on = () => window.scrollY > 4 && minimise();
    window.addEventListener("scroll", on, { passive: true });
    return () => window.removeEventListener("scroll", on);
  }, [corner, minimise]);

  // Phones: the corner disc steps aside while a button or link passes beneath it.
  const [dodge, setDodge] = useState(false);
  useEffect(() => {
    if (!window.matchMedia(PHONE_MQ).matches || !corner || !miniRef.current) return undefined;
    const TAP = "button, a[href], input, textarea, [role=button]";
    let raf = 0;
    let rest = null;
    const check = () => {
      raf = 0;
      const m = miniRef.current;
      if (!m) return;
      if (!rest || !m.classList.contains("is-dodge")) rest = m.getBoundingClientRect();
      const { left, right, top, bottom } = rest;
      const pts = [];
      for (let y = top - 4; y <= bottom + 4; y += 8) for (const x of [left - 4, (left + right) / 2, right + 2]) pts.push([x, y]);
      setDodge(pts.some(([x, y]) => document.elementsFromPoint(x, y).some((el) => !el.closest(".np") && el.closest(TAP))));
    };
    const on = () => { if (!raf) raf = requestAnimationFrame(check); };
    const t = setTimeout(on, 1200);
    on();
    window.addEventListener("scroll", on, { passive: true });
    window.addEventListener("resize", on);
    return () => {
      clearTimeout(t);
      cancelAnimationFrame(raf);
      window.removeEventListener("scroll", on);
      window.removeEventListener("resize", on);
    };
  }, [corner]);

  // A tap outside the corner pill closes it again.
  useEffect(() => {
    if (!open || !corner) return undefined;
    const on = (e) => !pillRef.current.contains(e.target) && !miniRef.current.contains(e.target) && minimise();
    document.addEventListener("pointerdown", on);
    return () => document.removeEventListener("pointerdown", on);
  }, [open, corner, minimise]);

  // Finale lantern released while the song is paused: offer it for 4s, never autoplay.
  useEffect(() => {
    let t = 0;
    const on = () => {
      if (songRef.current.playing()) return;
      setChip(true);
      clearTimeout(t);
      t = setTimeout(() => setChip(false), 4000);
    };
    window.addEventListener("lantern-released", on);
    return () => {
      window.removeEventListener("lantern-released", on);
      clearTimeout(t);
    };
  }, []);

  const toggle = useCallback(() => {
    const song = songRef.current;
    if (song.playing()) {
      song.pause();
      setCoast((c) => c + 54);
      return;
    }
    setChip(false);
    const p = song.play();
    if (p && p.catch)
      p.catch((e) => {
        song.external(false);
        if (e && e.name !== "NotAllowedError" && e.name !== "AbortError") setFailed(true);
      });
  }, []);

  // The guest's tap on the cloud intro starts the song: play() runs synchronously inside that tap.
  useEffect(() => {
    const onIntroTap = () => {
      if (!songRef.current.playing()) toggle();
    };
    window.addEventListener("vt-intro-tap", onIntroTap);
    return () => window.removeEventListener("vt-intro-tap", onIntroTap);
  }, [toggle]);

  const pillStyle = corner || cueBottom === null ? undefined : { bottom: cueBottom };
  return (
    <div className={`np${failed ? " is-failed" : ""}${open ? " is-open" : ""}${corner ? " is-cornered" : ""}`} data-testid="now-playing" data-playing={playing ? "1" : "0"} data-open={open ? "1" : "0"}>
      <audio ref={audioRef} preload="none" loop data-testid="song-audio">
        <source src="/audio/kabira-encore.mp3" type="audio/mpeg" />
      </audio>
      {!failed && (
        <>
          <Pill playing={playing} coast={coast} onToggle={toggle} onClose={minimise} pillRef={pillRef} style={pillStyle} corner={corner} />
          <button
            type="button"
            ref={miniRef}
            className={`np-mini${first ? "" : " is-pulse"}${dodge && !open ? " is-dodge" : ""}`}
            onClick={() => setOpen(true)}
            aria-label="Open player"
            aria-expanded={open}
            tabIndex={open ? -1 : 0}
            data-testid="player-mini-button"
          >
            <Vinyl playing={playing} coast={coast} size="mini" />
          </button>
          {chip && (
            <button type="button" className="np-chip" onClick={toggle} data-testid="player-play-chip">
              Play the song?
            </button>
          )}
        </>
      )}
    </div>
  );
};
