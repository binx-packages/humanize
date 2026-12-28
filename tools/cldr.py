#!/usr/bin/env python3
"""tools/cldr.py: the files of a language, from Unicode's CLDR.

    tools/download.sh
        the data, once
    python3 tools/cldr.py new nl Dutch
        languages/nl/*.txt
    python3 tools/cldr.py new fr-CA "Canadian French"
        languages/fr/fr_ca/*.txt: only what differs from fr
    python3 tools/cldr.py diff fr
        where languages/fr says something else than CLDR
    python3 tools/cldr.py currencies
        languages/currencies.txt

`binx run tools/language.bx new nl Dutch` calls it. Only Python's own library is needed.
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "cldr")
LANGUAGES = os.path.join(HERE, "..", "languages")
UNITS = ["year", "month", "week", "day", "hour", "minute", "second", "millisecond", "microsecond", "nanosecond"]
FORMS = ["zero", "one", "two", "few", "many", "other"]

# What CLDR doesn't have, or has in another way. A person writes these.
BY_HAND = {
    "times.txt": """
# CLDR doesn't have the lines below: write them, and take the # away.
# before: {0} before
# after: {0} after
# a year: a year
# a month: a month
# a week: a week
# a day: a day
# a hour: an hour
# a minute: a minute
# a second: a second
""",
    "numbers.txt": """
# Between a number and its unit: 12.5 kHz, 1.2 MB.
unit: {0} {unit}

# CLDR doesn't have the lines below: write them, and take the # away.
# ordinal: one {0}st / two {0}nd / few {0}rd / other {0}th
# ordinal feminine: {0}th
# byte: B
# bytes: {0} byte / {0} bytes
# prefixed bytes: {0}byte / {0}bytes
# prefixes: kilo mega giga tera peta exa zetta yotta ronna quetta
# binary prefixes: kibi mebi gibi tebi pebi exbi zebi yobi robi quebi
""",
    "lists.txt": """
# CLDR doesn't have the lines below: write them, and take the # away.
# others: {0} other / {0} others
# others feminine: {0} other / {0} others
# and before i: {0} e {1}
# or before o: {0} u {1}
""",
}


def load(part, *path):
    file = os.path.join(DATA, part, *path)
    if not os.path.exists(file):
        sys.exit(f"{os.path.relpath(file)} isn't there: run tools/download.sh, and check the code of the language")
    with open(file, encoding="utf-8") as f:
        return json.load(f)


def visible(text):
    """No-break spaces as ~ and narrow ones as ~~; no quotes around a pattern's letters."""
    text = re.sub(r"'([^']+)'", r"\1", text) if text != "'" else text
    return text.replace("\u202f", "~~").replace("\u00a0", "~").replace("\u2009", "~~").replace("\u200f", "").replace("\u200e", "")


def forms(found, spaces=None):
    """{0} heure / {0} heures, from {"one": ..., "other": ...}."""
    found = {k: visible(v) for k, v in found.items()}
    if spaces is not None:
        found = {k: re.sub(r"~~|~| ", spaces, v) for k, v in found.items()}
    other = found.get("other", "")
    found = {k: v for k, v in found.items() if v != other or k == "other"}
    if set(found) == {"other"}:
        return other
    if set(found) == {"one", "other"}:
        return f"{found['one']} / {other}"
    order = ["1"] + FORMS
    return " / ".join(f"{k} {found[k]}" for k in order if k in found)


def common(texts):
    """What all of them start with."""
    first, last = min(texts), max(texts)
    n = 0
    while n < min(len(first), len(last)) and first[n] == last[n]:
        n += 1
    return first[:n]


def counted(source, prefix):
    out = {}
    for key, value in source.items():
        if key.startswith(prefix):
            out[key[len(prefix):]] = value
    return out


# ---------------------------------------------------------------- the four files


def language_file(code):
    base = code.split("-")[0]
    names = load("core", "supplemental", "plurals.json")["supplemental"]["plurals-type-cardinal"]
    places = load("core", "supplemental", "ordinals.json")["supplemental"]["plurals-type-ordinal"]
    out = {}
    for title, source in (("", names), ("ordinal ", places)):
        rules = source.get(code) or source.get(base) or {}
        for form in FORMS[:-1]:
            text = rules.get(f"pluralRule-count-{form}", "").split("@")[0].strip()
            if text:
                out[title + form] = text
    return out


def numbers_file(code):
    n = load("numbers-full", "main", code, "numbers.json")["main"][code]["numbers"]
    signs = n["symbols-numberSystem-latn"]
    decimal = n["decimalFormats-numberSystem-latn"]
    out = {
        "point": visible(signs["decimal"]),
        "group": visible(signs["group"]),
        "least group": n["minimumGroupingDigits"],
        "minus": visible(signs["minusSign"]),
        "percent": visible(n["percentFormats-numberSystem-latn"]["standard"].replace("%", signs["percentSign"])),
    }
    out["percent"] = re.sub(r"[#,0]+", "{0}", out["percent"])
    whole = decimal["standard"].split(".")[0].split(",")
    out["later groups"] = str(len(whole[-2]) if len(whole) > 2 else 3)
    for title in ("short", "long"):
        steps = decimal[title]["decimalFormat"]
        last = None
        for power in range(3, 15):
            found = counted(steps, "1" + "0" * power + "-count-")
            if not found or found.get("other", "0") == "0":
                continue
            zeros = max(len(re.findall("0", v)) for v in found.values())
            by = power - zeros + 1
            words = {}
            for form, text in found.items():
                words[form] = re.sub("0+", "{0}", text)
            text = forms(words)
            name = f"{title} {power}" if by == power else f"{title} {power} by {by}"
            # A step goes on until the next one: 10 K and 100 K are the K of 1000.
            if last and last[0] == by:
                continue
            last = (by, text)
            out[name] = text
    return out


def times_file(code):
    f = load("dates-full", "main", code, "dateFields.json")["main"][code]["dates"]["fields"]
    u = load("units-full", "main", code, "units.json")["main"][code]["units"]
    out = {}

    # "il y a {0} heures": what every unit has around it, and what it has of its own.
    def relative(style):
        around = {}
        inside = {}
        for unit in UNITS[:7]:
            field = f[unit + style]
            for when, name in (("past", "ago"), ("future", "ahead")):
                found = counted(field[f"relativeTime-type-{when}"], "relativeTimePattern-count-")
                around.setdefault(name, []).extend(visible(v) for v in found.values())
                inside.setdefault(unit, {})[name] = {k: visible(v) for k, v in found.items()}
        ends = {}
        for name, texts in around.items():
            before = common([t.split("{0}")[0] for t in texts])
            after = common([t.split("{0}")[1][::-1] for t in texts])[::-1]
            after = after[after.find(" "):] if " " in after else ""
            ends[name] = (before, after)
        units = {}
        for unit in UNITS[:7]:
            cut = []
            for name in ("ago", "ahead"):
                before, after = ends[name]
                cut.append({k: v[len(before):len(v) - len(after)] for k, v in inside[unit][name].items()})
            if cut[0] != cut[1]:
                print(f"{code}: {unit} isn't the same in the past and in the future: {cut}", file=sys.stderr)
            units[unit] = cut[0]
        return ends, units

    ends, units = relative("")
    out["now"] = visible(f["second"]["relative-type-0"])
    out["ago"] = ends["ago"][0] + "{0}" + ends["ago"][1]
    out["ahead"] = ends["ahead"][0] + "{0}" + ends["ahead"][1]
    days = [visible(f["day"].get(f"relative-type-{n}", "-")) for n in (-2, -1, 0, 1, 2)]
    out["days"] = " / ".join(days)
    for unit in UNITS:
        found = counted(u["long"][f"duration-{unit}"], "unitPattern-count-")
        out[unit] = forms(found, " ")
        if unit in units and forms(units[unit], " ") != out[unit]:
            out["ago " + unit] = forms(units[unit], " ")
    _, small = relative("-short")
    for unit in UNITS:
        found = small.get(unit) or counted(u["short"][f"duration-{unit}"], "unitPattern-count-")
        out["short " + unit] = forms(found, "~").replace("μ", "µ")
    return out


def lists_file(code):
    m = load("misc-full", "main", code, "listPatterns.json")["main"][code]["listPatterns"]
    plain = m["listPattern-type-standard"]
    out = {"comma": visible(plain["middle"]), "and": visible(plain["2"]), "or": visible(m["listPattern-type-or"]["2"])}
    if plain["end"] != plain["2"]:
        out["oxford and"] = visible(plain["end"])
        out["oxford or"] = visible(m["listPattern-type-or"]["end"])
    return out


def today():
    """The currencies in use, and their decimals."""
    data = load("core", "supplemental", "currencyData.json")["supplemental"]["currencyData"]
    found = set()
    for region in data["region"].values():
        for entry in region:
            for code, about in entry.items():
                if "_to" not in about and about.get("_tender") != "false":
                    found.add(code)
    digits = {c: int(d.get("_digits", 2)) for c, d in data["fractions"].items()}
    return sorted(found), digits


def money_file(code):
    n = load("numbers-full", "main", code, "numbers.json")["main"][code]["numbers"]
    names = load("numbers-full", "main", code, "currencies.json")["main"][code]["numbers"]["currencies"]
    signs = n["symbols-numberSystem-latn"]
    parts = visible(n["currencyFormats-numberSystem-latn"]["standard"]).split(";")
    parts = [re.sub(r"[#,0.]+", "{0}", p).replace("¤", "{sign}") for p in parts]
    out = {"money": parts[0]}
    if len(parts) > 1:
        out["negative money"] = parts[1]
    if "currencyDecimal" in signs:
        out["money point"] = visible(signs["currencyDecimal"])
    if "currencyGroup" in signs:
        out["money group"] = visible(signs["currencyGroup"])
    for c in today()[0]:
        about = names.get(c, {})
        sign = visible(about.get("symbol", c))
        narrow = visible(about.get("symbol-alt-narrow", sign))
        if sign != c:
            out["sign " + c] = sign
        if narrow != sign:
            out["narrow sign " + c] = narrow
    return out


FILES = {"language.txt": language_file, "numbers.txt": numbers_file, "times.txt": times_file, "lists.txt": lists_file, "money.txt": money_file}

ABOUT = {
    "language.txt": "what it's called, and how it counts (the rules are CLDR's own words)",
    "numbers.txt": "how numbers are written. ~ is a no-break space, ~~ a narrow one",
    "times.txt": "times and lengths. ~ is a no-break space",
    "lists.txt": "lists",
    "money.txt": "money. {sign} is the currency's sign; a currency without a line has its code",
}


# ---------------------------------------------------------------- reading and writing


def read(path):
    out = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.strip() and not line.startswith("#"):
                    key, _, value = line.partition(":")
                    out[key.strip()] = value.strip()
    return out


def folder_of(code):
    base, _, region = code.partition("-")
    here = os.path.join(LANGUAGES, base)
    return os.path.join(here, code.lower().replace("-", "_")) if region else here


def new(code, name):
    base, _, region = code.partition("-")
    here = folder_of(code)
    if os.path.exists(here):
        sys.exit(f"{os.path.relpath(here)} is already there")
    if region and not os.path.exists(folder_of(base)):
        sys.exit(f"{code} is a region of {base}, which isn't there yet: new {base} first")
    os.makedirs(here)
    wrote = 0
    for file, make in FILES.items():
        lines = make(code)
        if region:
            # What CLDR says of the language, and not our file: a line written by
            # hand there holds for its regions too.
            parent, all_lines = make(base), lines
            lines = {k: v for k, v in lines.items() if parent.get(k) != v}
            for key in parent:
                if key not in all_lines and key.startswith(("sign ", "narrow sign ")):
                    lines[key] = key.split()[-1] if key.startswith("sign ") else "-"
                if key not in all_lines and key.startswith(("short ", "long ")):
                    lines[key] = "-"
        wrote += len(lines)
        # A region has its name, even when it counts as its language does.
        if region and not lines and file != "language.txt":
            continue
        with open(os.path.join(here, file), "w", encoding="utf-8") as f:
            only = " Only what differs from ../" + file + "." if region else ""
            f.write(f"# {name}: {ABOUT[file]}.{only}\n\n")
            if file == "language.txt":
                f.write(f"name: {name}\n")
            for key, value in lines.items():
                f.write(f"{key}: {value}\n")
            if not region and file in BY_HAND:
                f.write(BY_HAND[file])
    if region and not wrote:
        os.remove(os.path.join(here, "language.txt"))
        os.rmdir(here)
        sys.exit(f"{code} is written like {base}: add it to the aliases of languages/{base}/language.txt")
    print(f"made {os.path.relpath(here)}")


def diff(code):
    base = code.split("-")[0]
    for file, make in FILES.items():
        ours = read(os.path.join(folder_of(base), file))
        if code != base:
            ours.update(read(os.path.join(folder_of(code), file)))
        for key, value in make(code).items():
            if ours.get(key) != value:
                print(f"{code} {file}: {key}: {ours.get(key)!r} here, {value!r} in CLDR")


def currencies():
    names = load("numbers-full", "main", "en", "currencies.json")["main"]["en"]["numbers"]["currencies"]
    codes, digits = today()
    with open(os.path.join(LANGUAGES, "currencies.txt"), "w", encoding="utf-8") as f:
        f.write("# The currencies in use: a code, how many decimals its amounts are written with\n")
        f.write("# (CLDR), and its name. A third column says how many cents one has by ISO 4217,\n# when it's another number: the afghani has 100 puls, and nobody writes them.\n\n")
        iso = {c: 0 for c in "BIF CLP DJF GNF ISK JPY KMF KRW PYG RWF UGX UYI VND VUV XAF XOF XPF".split()}
        iso.update({c: 3 for c in "BHD IQD JOD KWD LYD OMR TND".split()})
        iso.update({c: 4 for c in "CLF UYW".split()})
        for c in codes:
            shown = digits.get(c, 2)
            minor = iso.get(c, 2)
            extra = f" {minor}" if minor != shown else ""
            f.write(f"{c}: {shown}{extra} {names[c]['displayName']}\n")
    print(f"made languages/currencies.txt, {len(codes)} currencies")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "new":
        new(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 3 and sys.argv[1] == "diff":
        diff(sys.argv[2])
    elif len(sys.argv) == 2 and sys.argv[1] == "currencies":
        currencies()
    else:
        sys.exit(__doc__)
