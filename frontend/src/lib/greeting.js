const titleCase = (s) =>
  s.toLowerCase().replace(/(^|[\s-])(\p{L})/gu, (_, a, b) => a + b.toUpperCase());

export function guestName(search, rules) {
  let raw = null;
  try {
    raw = new URLSearchParams(search).get("guest");
  } catch (e) {
    raw = null;
  }
  const cleaned = (raw || "").replace(/\s+/g, " ").trim();
  if (!cleaned) return "";
  return titleCase(cleaned).slice(0, rules.maxLength).trim();
}

export function buildGreeting(search, rules) {
  const name = guestName(search, rules);
  if (!name) return rules.fallback;
  return /family$/i.test(name) ? `${rules.prefix} ${name}` : `${rules.prefix} ${name} ${rules.familySuffix}`;
}
