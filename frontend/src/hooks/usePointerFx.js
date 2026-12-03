import { useCallback, useEffect, useRef, useState } from "react";

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

const aimHead = (head, peacock, x, y) => {
  if (!head || !peacock) return;
  const b = peacock.getBoundingClientRect();
  if (b.bottom < 0 || b.top > window.innerHeight) return;
  const hx = b.left + b.width * 0.31;
  const hy = b.top + b.height * 0.08;
  const dx = x - hx;
  const rot = clamp((Math.atan2(-(y - hy), Math.abs(dx)) * 180) / Math.PI, -16, 16);
  head.style.transform = `rotate(${(dx > 0 ? -rot * 0.5 : rot).toFixed(1)}deg)`;
};

// Cursor glow, petal trail, peacock head (pointer or gyro).
export function usePointerFx({ refs, apiRef, LRef, art, reduced }) {
  const [idle, setIdle] = useState(true);
  const fine = useRef(window.matchMedia("(hover: hover) and (pointer: fine)").matches);
  const last = useRef(null);

  useEffect(() => {
    if (reduced) return undefined;
    const r = refs.current;
    const onMove = (e) => {
      if (e.pointerType !== "mouse") return;
      setIdle(false);
      const l = LRef.current;
      if (r.glow) {
        const overTeal = window.scrollY + e.clientY > l.carpet;
        r.glow.style.opacity = overTeal ? "0" : "1";
        r.glow.style.transform = `translate3d(${e.clientX - 160}px,${e.clientY - 160}px,0)`;
      }
      const now = performance.now();
      const p = last.current;
      if (p && apiRef.current) {
        const v = Math.hypot(e.clientX - p.x, e.clientY - p.y) / Math.max(1, now - p.t);
        if (v > 1.8 && window.scrollY + e.clientY < l.carpet) apiRef.current.trail(e.clientX, e.clientY);
      }
      last.current = { x: e.clientX, y: e.clientY, t: now };
      aimHead(r.peacockHead, r.peacock, e.clientX, e.clientY);
    };
    const onTilt = (e) => {
      if (e.gamma == null || !r.peacockHead) return;
      setIdle(false);
      const rot = clamp((e.beta - 45) * -0.3 + e.gamma * 0.15, -16, 16);
      r.peacockHead.style.transform = `rotate(${rot.toFixed(1)}deg)`;
    };
    if (fine.current) window.addEventListener("pointermove", onMove, { passive: true });
    const gyroOk = typeof DeviceOrientationEvent !== "undefined" && typeof DeviceOrientationEvent.requestPermission !== "function";
    if (gyroOk) window.addEventListener("deviceorientation", onTilt, { passive: true });
    r.onTilt = onTilt;
    return () => {
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("deviceorientation", onTilt);
    };
  }, [reduced, refs, apiRef, LRef, art]);

  // iOS: must be called inside a user tap (the first tap anywhere).
  const requestGyro = useCallback(() => {
    const D = typeof DeviceOrientationEvent !== "undefined" ? DeviceOrientationEvent : null;
    if (!D || typeof D.requestPermission !== "function" || reduced) return;
    D.requestPermission()
      .then((res) => {
        if (res === "granted" && refs.current.onTilt) window.addEventListener("deviceorientation", refs.current.onTilt, { passive: true });
      })
      .catch(() => {});
  }, [refs, reduced]);

  return { idle, requestGyro, fine: fine.current };
}
