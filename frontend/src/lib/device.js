// Phones (<700px) and low-end devices get the still, native-scroll page ("butter"); decided in index.html before paint.
// Phone layout and art: narrow screens, and touch phones held sideways (short side under 500px). Same query in index.html and the CSS.
export const PHONE_MQ = "(max-width: 699px), (pointer: coarse) and (max-height: 499px)";
export const BUTTER = typeof window !== "undefined" && Boolean(window.__butter);
