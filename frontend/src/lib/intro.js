// Runs fn now, or once the cloud intro has unlocked the page (it forces the scroll to the top until then).
export const afterIntroUnlock = (fn) => {
  if (!document.documentElement.classList.contains("vt-lock")) {
    fn();
    return () => {};
  }
  window.addEventListener("vt-intro-unlock", fn, { once: true });
  return () => window.removeEventListener("vt-intro-unlock", fn);
};
