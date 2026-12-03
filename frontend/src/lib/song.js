import { sfx } from "@/lib/sfx";

// The one song for the page: a single <audio preload="none" loop>, faded with timers (no rAF), remembered in localStorage.
export const SONG = {
  title: "Kabira (Encore)",
  artist: "Pritam · Arijit Singh · Harshdeep Kaur",
  album: "Yeh Jawaani Hai Deewani",
  sub: "Yeh Jawaani Hai Deewani · 2013",
  spotify: "https://open.spotify.com/track/3jJ5HgLRNydtLRghjWVaCG",
  art: "/audio/vinyl-artwork-512.png",
  volume: 0.85,
};
const KEY = "vt-song";
const FADE_IN = 1500;
const FADE_OUT = 600;

export const pref = {
  read: () => {
    try {
      return window.localStorage.getItem(KEY);
    } catch (e) {
      return null;
    }
  },
  write: (v) => {
    try {
      window.localStorage.setItem(KEY, v);
    } catch (e) {
      /* private mode: no memory */
    }
  },
};

// iOS keeps element volume at 1 (read-only): there the hardware volume rules and fades are skipped.
const volumeWorks = (a) => {
  const v = a.volume;
  a.volume = 0.5;
  const ok = a.volume === 0.5;
  a.volume = v;
  return ok;
};

export function createSong(audio, onChange) {
  let fadeId = 0;
  let playing = false;
  const canFade = volumeWorks(audio);
  const emit = () => onChange(playing);
  const ramp = (to, ms, done) => {
    clearInterval(fadeId);
    if (!canFade) return done && done();
    const from = audio.volume;
    const t0 = performance.now();
    fadeId = setInterval(() => {
      const k = Math.min(1, (performance.now() - t0) / ms);
      audio.volume = from + (to - from) * k;
      if (k >= 1) {
        clearInterval(fadeId);
        if (done) done();
      }
    }, 40);
  };
  const setPlaying = (p) => {
    playing = p;
    sfx.on = p;
    if (navigator.mediaSession) navigator.mediaSession.playbackState = p ? "playing" : "paused";
    emit();
  };
  const mediaSession = () => {
    const ms = navigator.mediaSession;
    if (!ms || ms.metadata) return;
    if (window.MediaMetadata) ms.metadata = new window.MediaMetadata({ title: SONG.title, artist: SONG.artist, album: SONG.album, artwork: [{ src: SONG.art, sizes: "512x512", type: "image/png" }] });
    ms.setActionHandler("play", () => api.play());
    ms.setActionHandler("pause", () => api.pause());
  };
  const api = {
    canFade,
    playing: () => playing,
    // Must run inside the tap handler: iOS only allows play() from a user gesture.
    play: () => {
      if (canFade) audio.volume = 0;
      const p = audio.play();
      setPlaying(true);
      pref.write("playing");
      mediaSession();
      ramp(SONG.volume, FADE_IN);
      return p;
    },
    pause: () => {
      setPlaying(false);
      pref.write("paused");
      ramp(0, FADE_OUT, () => audio.pause());
    },
    toggle: () => (playing ? api.pause() : api.play()),
    // The OS paused us (call, Siri, another app): reflect it without fighting it.
    external: (p) => {
      if (p !== playing) {
        clearInterval(fadeId);
        setPlaying(p);
      }
    },
    dispose: () => clearInterval(fadeId),
  };
  return api;
}
