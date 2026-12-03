import { lanternSprite } from "@/lib/skyswarm";

const cache = {};
export const spriteUrl = (w) => cache[w] || (cache[w] = lanternSprite(w).toDataURL());

// The one lantern design (reference sprite). The box is the lantern body; the sprite's glow spills past it.
export const SpriteLantern = ({ w = 64, className = "" }) => <img className={`sprite-lantern ${className}`} src={spriteUrl(w)} alt="" draggable="false" />;
