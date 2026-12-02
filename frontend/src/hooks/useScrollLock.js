import { useEffect } from "react";

const SCROLL_KEYS = new Set([" ", "Spacebar", "PageDown", "PageUp", "ArrowDown", "ArrowUp", "Home", "End"]);

export function useScrollLock(locked) {
  useEffect(() => {
    const html = document.documentElement;
    if (!locked) {
      html.classList.remove("gate-locked");
      return undefined;
    }
    html.classList.add("gate-locked");
    window.scrollTo(0, 0);
    const stop = (e) => e.preventDefault();
    const onKey = (e) => {
      if (!SCROLL_KEYS.has(e.key)) return;
      const interactive = e.target && e.target.closest && e.target.closest("button, a, input, textarea, select");
      if (interactive && (e.key === " " || e.key === "Spacebar")) return;
      e.preventDefault();
    };
    const pin = () => {
      if (html.classList.contains("gate-locked") && window.scrollY !== 0) window.scrollTo(0, 0);
    };
    window.addEventListener("scroll", pin, { passive: true });
    window.addEventListener("wheel", stop, { passive: false });
    window.addEventListener("touchmove", stop, { passive: false });
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("scroll", pin);
      window.removeEventListener("wheel", stop);
      window.removeEventListener("touchmove", stop);
      window.removeEventListener("keydown", onKey);
    };
  }, [locked]);
}
