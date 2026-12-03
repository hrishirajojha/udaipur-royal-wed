// Phones (<700px) and low-end devices get the still, native-scroll page ("butter"); decided in index.html before paint.
export const BUTTER = typeof window !== "undefined" && Boolean(window.__butter);
