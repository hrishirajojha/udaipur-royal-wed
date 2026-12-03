import { SpriteLantern } from "@/components/invite/SpriteLantern";

export const GuestLantern = ({ name, guestRef }) => (
  <div className="ln ln-guest" ref={guestRef} data-testid="guest-lantern" aria-hidden="true">
    <div className="ln-float">
      <div className="ln-sway">
        <SpriteLantern w={128} />
        <p className={`ln-guest-text${name.length > 11 ? " is-long" : ""}`} data-testid="guest-lantern-text">
          {name}
        </p>
      </div>
    </div>
  </div>
);
