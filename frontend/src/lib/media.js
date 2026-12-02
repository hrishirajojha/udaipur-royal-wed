import { useEffect, useState } from "react";

const useMedia = (q) => {
  const [on, setOn] = useState(() => window.matchMedia(q).matches);
  useEffect(() => {
    const mq = window.matchMedia(q);
    const handle = () => setOn(mq.matches);
    mq.addEventListener("change", handle);
    return () => mq.removeEventListener("change", handle);
  }, [q]);
  return on;
};

export const usePrefersReducedMotion = () => useMedia("(prefers-reduced-motion: reduce)");
