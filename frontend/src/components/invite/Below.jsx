import { useEffect } from "react";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { useChapters } from "@/hooks/useChapters";

// GSAP and the chapters' scroll animations: its own chunk, attached to the already-rendered chapters (no layout change).
export default function Below({ chapterHook, onReady }) {
  useChapters(chapterHook);
  useEffect(() => onReady(ScrollTrigger), [onReady]);
  return null;
}
