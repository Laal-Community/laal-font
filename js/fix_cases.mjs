import { readFileSync } from "node:fs";
import { fix } from "./laal.js";
const rules = JSON.parse(readFileSync(new URL("../docs/rules.json", import.meta.url)));
const cases = [
  ["کتاب ها را روی میز گزاشتم", "کتاب‌ها را روی میز گذاشتم"],
  ["من می روم", "من می‌روم"],
  ["او حاظر است", "او حاضر است"],
  ["اين كتاب", "این کتاب"],
  ["کتاب را روی میز گذاشتم", "کتاب را روی میز گذاشتم"],
  ["اثار تاریخی", "آثار تاریخی"],
  ["اب و هوا خوب است", "آب‌وهوا خوب است"],
  ["آغا جان از کابل آمد", "آغا جان از کابل آمد"],
];
let bad = 0;
for (const [i, want] of cases) { const got = fix(i, rules); const ok = got === want; bad += !ok; console.log(ok ? "ok  " : "FAIL", i, "->", got); }
process.exit(bad ? 1 : 0);
