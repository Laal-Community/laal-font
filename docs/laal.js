// Laal: the font's rules in JavaScript, to correct text (the font only draws the lines and never changes text).
//   import { fix, findMistakes } from "./laal.js";  const rules = await (await fetch("rules.json")).json();
//   fix("کتاب ها را روی میز گزاشتم", rules)  ->  "کتاب‌ها را روی میز گذاشتم"
// MIT licence, Laal Community.
const ZWNJ = "\u200c";
const WORD = /[\u0621-\u063A\u0641-\u064A\u067E\u0686\u0698\u06A9\u06AF\u06CC\u200c]+/g;
const PREFIXES = ["می", "نمی"];
const SUFFIXES = ["ها", "های", "هایی", "ترین"];

/** Arabic yeh and kaf become the Persian letters. */
export function fixLetters(text) {
  return text.replace(/ي/g, "ی").replace(/ك/g, "ک");
}

/** Every mistake in text: { start, end, wrong, right, kind } (kind: word, halfspace, letter). */
export function findMistakes(text, rules) {
  const out = [];
  const words = [...text.matchAll(WORD)].map((m) => ({ w: m[0], start: m.index, end: m.index + m[0].length }));
  words.forEach((t, i) => {
    // Mistakes of two or three words (اب و هوا -> آب‌وهوا), longest first.
    for (const n of [3, 2]) {
      const last = words[i + n - 1];
      if (!last) continue;
      const span = text.slice(t.start, last.end);
      if (rules.words[span] && !/[^ \u0600-\u06FF\u200c]/.test(span)) {
        out.push({ start: t.start, end: last.end, wrong: span, right: rules.words[span], kind: "word" });
        return;
      }
    }
    if (/[يك]/.test(t.w)) out.push({ start: t.start, end: t.end, wrong: t.w, right: fixLetters(t.w), kind: "letter" });
    else if (rules.words[t.w]) out.push({ start: t.start, end: t.end, wrong: t.w, right: rules.words[t.w], kind: "word" });
    const next = words[i + 1], prev = words[i - 1];
    if (PREFIXES.includes(t.w) && next && text.slice(t.end, next.start) === " ")
      out.push({ start: t.start, end: next.end, wrong: text.slice(t.start, next.end), right: t.w + ZWNJ + next.w, kind: "halfspace" });
    if (SUFFIXES.includes(t.w) && prev && text.slice(prev.end, t.start) === " ")
      out.push({ start: prev.start, end: t.end, wrong: text.slice(prev.start, t.end), right: prev.w + ZWNJ + t.w, kind: "halfspace" });
  });
  return out.sort((a, b) => a.start - b.start);
}

/** text with every mistake Laal knows corrected. Overlapping fixes: the first one wins. */
export function fix(text, rules) {
  let res = "", pos = 0;
  for (const m of findMistakes(text, rules)) {
    if (m.start < pos) continue;
    res += text.slice(pos, m.start) + m.right;
    pos = m.end;
  }
  return fixLetters(res + text.slice(pos));
}
