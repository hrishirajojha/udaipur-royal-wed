import { useEffect } from "react";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { Chapters } from "@/components/invite/Chapters";
import { Finale } from "@/components/invite/Finale";
import { useChapters } from "@/hooks/useChapters";

// Everything below the invitation card (chapters, finale, closing). Its own chunk with GSAP, mounted after the first screen.
export default function Below({ chapters, chapterHook, finale, closing, onReady }) {
  useChapters(chapterHook);
  useEffect(() => onReady(ScrollTrigger), [onReady]);
  return (
    <>
      <Chapters {...chapters} />
      <Finale {...finale} closing={closing} />
    </>
  );
}
