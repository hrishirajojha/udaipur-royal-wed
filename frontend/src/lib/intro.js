import { useEffect, useState } from "react";

// Runs fn now, or once the cloud intro has unlocked the page (it forces the scroll to the top until then).
export const afterIntroUnlock = (fn) => {
  if (!document.documentElement.classList.contains("vt-lock")) {
    fn();
    return () => {};
  }
  window.addEventListener("vt-intro-unlock", fn, { once: true });
  return () => window.removeEventListener("vt-intro-unlock", fn);
};

const introHeld = () => !!document.getElementById("vt-intro") && window.__vtShowIntro !== false && !window.__vtIntroTapped && !window.__vtIntroDone;

// True while the cloud intro is up and untapped: below-the-fold images wait so the clouds load first.
export const useIntroHold = () => {
  const [held, setHeld] = useState(introHeld);
  useEffect(() => {
    if (!held) return undefined;
    const go = () => setHeld(false);
    window.addEventListener("vt-intro-tap", go, { once: true });
    return () => window.removeEventListener("vt-intro-tap", go);
  }, [held]);
  return held;
};
