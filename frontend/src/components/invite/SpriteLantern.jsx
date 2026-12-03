import { BUTTER } from "@/lib/device";

const cache = {};
// Phones use the same sprite exported once as a file, so no canvas is ever made.
export const spriteUrl = (w) => (BUTTER ? "/chapters/m/lantern.webp" : cache[w] || (cache[w] = window.__bootSky.lanternSprite(w).toDataURL()));

// The one lantern design (reference sprite). The box is the lantern body; the sprite's glow spills past it.
export const SpriteLantern = ({ w = 64, className = "" }) => <img className={`sprite-lantern ${className}`} src={spriteUrl(w)} alt="" draggable="false" />;
