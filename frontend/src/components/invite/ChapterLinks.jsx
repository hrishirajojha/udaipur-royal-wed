import { CONFIG } from "@/lib/config";

const name = (slug) => slug[0].toUpperCase() + slug.slice(1);

// The five chapters as small links; each lands exactly like its hash (phone: top 0, desktop: pin start).
export const ChapterLinks = ({ onJump, className, testId, label, lead, children }) => (
  <nav className={`chapter-links ${className}`} aria-label={label} data-testid={testId}>
    {lead && <span className="cl-lead">{lead}</span>}
    <ul>
      {CONFIG.chapters.list.map((c, i) => [
        i === 3 && <li key="break" className="cl-break" aria-hidden="true" />,
        <li key={c.slug}>
          <a
            href={`#${c.slug}`}
            data-testid={`${testId}-${c.slug}`}
            onClick={(e) => {
              if (!onJump || onJump(c.slug) === false) return;
              e.preventDefault();
              window.history.replaceState(null, "", `#${c.slug}`);
            }}
          >
            {name(c.slug)}
          </a>
        </li>,
      ])}
      {children}
    </ul>
  </nav>
);
