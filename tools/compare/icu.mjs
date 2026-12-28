/*
  tools/compare/icu.mjs: what ICU writes, for tests/icu_test.bx to compare with.

    node tools/compare/icu.mjs 6 > tests/data/icu.txt       6 numbers of each kind
    node tools/compare/icu.mjs 2000 7 > /somewhere/big.txt  many more, with another seed

  A line is: language, kind, what's given, what ICU writes. Tabs are between them.
*/
const [count = "6", start = "1"] = process.argv.slice(2);
const LOCALES = "en en-CA en-GB en-AU en-IN fr fr-CA fr-CH pt-BR pt-PT es es-419 es-MX es-AR es-CO es-CL es-US de de-AT de-CH it it-CH".split(" ");
const MONEY = "CAD USD EUR BRL GBP JPY CHF KWD MXN ARS XOF CLP INR SEK CNY AUD".split(" ");
const UNITS = ["year", "month", "week", "day", "hour", "minute", "second"];

// The same numbers every time, from the seed.
let state = Number(start) * 2654435761;
function random() {
  state = (state + 0x6d2b79f5) | 0;
  let t = Math.imul(state ^ (state >>> 15), 1 | state);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
const upTo = (n) => Math.floor(random() * n);

// Of every size: as many between 10 and 100 as between 10 and 100 millions.
function whole(digits) {
  const n = Math.floor(10 ** (random() * digits));
  return random() < 0.2 ? -n : n;
}
const cents = (digits) => (whole(digits) + upTo(100) / 100).toFixed(2);

const out = ["# Written by tools/compare/icu.mjs with ICU " + process.versions.icu + " (CLDR " + process.versions.cldr + ")."];
for (const l of LOCALES) {
  const line = (kind, given, text) => out.push([l, kind, given, text].join("\t"));
  for (let i = 0; i < Number(count); i++) {
    const n = whole(16);
    line("number", n, new Intl.NumberFormat(l).format(n));
    const d = cents(12);
    line("decimal", d, new Intl.NumberFormat(l, { minimumFractionDigits: 2 }).format(d));
    const c = whole(15);
    line("compact", c, new Intl.NumberFormat(l, { notation: "compact" }).format(c));
    line("words", c, new Intl.NumberFormat(l, { notation: "compact", compactDisplay: "long" }).format(c));
    const p = (whole(4) / 10).toFixed(1);
    line("percent", p, new Intl.NumberFormat(l, { style: "percent", maximumFractionDigits: 1 }).format(p + "e-2"));
    const m = cents(9), k = MONEY[upTo(MONEY.length)];
    line("money", m + " " + k, new Intl.NumberFormat(l, { style: "currency", currency: k }).format(m));
    line("narrow", m + " " + k, new Intl.NumberFormat(l, { style: "currency", currency: k, currencyDisplay: "narrowSymbol" }).format(m));
    line("code", m + " " + k, new Intl.NumberFormat(l, { style: "currency", currency: k, currencyDisplay: "code" }).format(m));
    const u = UNITS[upTo(7)], t = (random() < 0.5 ? -1 : 1) * (1 + upTo(u == "year" ? 90 : { month: 11, week: 3, day: 6, hour: 23, minute: 59, second: 59 }[u]));
    line("ago", t + " " + u, new Intl.RelativeTimeFormat(l).format(t, u));
    const w = upTo(3000);
    line("length", w + " " + u, new Intl.NumberFormat(l, { style: "unit", unit: u, unitDisplay: "long" }).format(w));
  }
  for (const d of [-2, -1, 0, 1, 2]) {
    line("day", d, new Intl.RelativeTimeFormat(l, { numeric: "auto" }).format(d, "day"));
  }
  for (const items of ["Laval", "Laval|Gatineau", "Laval|Gatineau|Québec", "Laval|Iberville", "Laval|Oka", "a|b|c|Hull|Hielo|Hijos"]) {
    line("and", items, new Intl.ListFormat(l).format(items.split("|")));
    line("or", items, new Intl.ListFormat(l, { type: "disjunction" }).format(items.split("|")));
  }
}
console.log(out.join("\n"));
