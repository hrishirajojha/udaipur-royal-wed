import React, { startTransition } from "react";
import ReactDOM from "react-dom/client";
import "@/index.css";
import App from "@/App";

const root = ReactDOM.createRoot(document.getElementById("root"));
// A transition render is time-sliced (yields every ~5ms), so React's first render never blocks the main thread in one task.
const start = () =>
  startTransition(() =>
    root.render(
      <React.StrictMode>
        <App />
      </React.StrictMode>,
    ),
  );
// Let the boot sky (/boot-sky.js) fire its first rocket before React's start-up work takes the main thread.
const wait = (t0) => {
  const B = window.__bootSky;
  if (B && B.engine && !B.firstRocket && performance.now() - t0 < 1200) setTimeout(() => wait(t0), 40);
  else start();
};
wait(performance.now());
