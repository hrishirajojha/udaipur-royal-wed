import { Volume2, VolumeX } from "lucide-react";

export const SoundToggle = ({ on, onToggle }) => (
  <button
    type="button"
    className={`sound-toggle${on ? " is-on" : ""}`}
    onClick={onToggle}
    aria-pressed={on}
    aria-label={on ? "Turn ambient sound off" : "Turn ambient sound on"}
    data-testid="sound-toggle"
  >
    {on ? <Volume2 size={20} strokeWidth={1.5} aria-hidden="true" /> : <VolumeX size={20} strokeWidth={1.5} aria-hidden="true" />}
  </button>
);
