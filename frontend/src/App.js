import { lazy, Suspense } from "react";
import "@/invite.css";
import "@/journey.css";
import "@/chapters.css";
import "@/backdrop.css";
import "@/opening.css";
import "@/player.css";
import "@/finale.css";
import "@/butter.css";

// Phones and low-end devices load the still page only; GSAP, Lenis, fireworks and the lantern code stay in the full page's chunks.
const Page = lazy(() => (window.__butter ? import("@/pages/PhoneInvite") : import("@/pages/Invite")));

function App() {
  return (
    <Suspense fallback={null}>
      <Page />
    </Suspense>
  );
}

export default App;
