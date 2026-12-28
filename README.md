# humanize

Values written the way people say them, for [BinX](https://binx-lang.org), and read back: sizes, times, numbers, money and lists, in 6 languages. If you know Carbon's `diffForHumans` and Laravel's `Number`, you know this package.

```binx
import humanize

fn main() {
  print(humanize.bytes(1_234_567))                                // 1.2 MB
  print(humanize.ago(order.placed))                               // 3 hours ago
  print(humanize.number(1_234_567))                               // 1,234,567
  print(humanize.words(1_234_567))                                // 1.2 million
  print(humanize.list(["Laval", "Gatineau", "Québec"]))           // Laval, Gatineau and Québec

  let quebec = humanize.language("fr-CA")
  print(quebec.ago(order.placed))                                 // il y a 3 heures
  print(quebec.money(12.50, "CAD"))                               // 12,50 $

  print(humanize.parse_bytes("1.5 GiB")?)                         // 1610612736
}
```

- **Every number is exact.** An `Int`, a `Decimal` or a number of 1000 digits is written without going through a float.
- **6 languages and 16 regions**, with their separators, plurals, currencies and dates of Unicode's CLDR. The code is checked when you compile, and the editor completes it.
- **What it writes, it reads back**, and what could be read in two ways is refused: `12,50` isn't 1250 in English.
- **Safe with text from outside**: it can't crash, hang or fill the memory. It asks for no permission.

## Installing

```sh
binx add github.com/binx-packages/humanize
```

## Contents

- [Languages](#languages)
- [Sizes](#sizes)
- [Times](#times): [from now](#from-now), [lengths](#lengths), [between two moments](#between-two-moments), [their settings](#settings-of-times), [read back](#lengths-read-back)
- [Numbers](#numbers): [in full](#in-full), [shorter](#shorter), [ordinals](#ordinals), [percentages](#percentages), [SI prefixes](#si-prefixes), [patterns](#patterns), [read back](#numbers-read-back)
- [Money](#money)
- [Lists](#lists)
- [Every setting](#every-setting)
- [Spaces that don't break](#spaces-that-dont-break)
- [A number type of yours](#a-number-type-of-yours)
- [Compared with Go, Rust and Laravel](#compared-with-go-rust-and-laravel): [function by function](#function-by-function)
- [Choices](#choices)
- [Speed](#speed)
- [Limits](#limits)
- [A new language](#a-new-language)
- [Tests](#tests)

## Languages

The functions of the module speak English. For another language, `language` gives a value with the same functions:

```binx
let brazil = humanize.language("pt-BR")
brazil.money(12.50, "BRL")                      // R$ 12,50
brazil.words(2_500_000)                         // 2,5 milhões
brazil.list(["Laval", "Gatineau"])              // Laval e Gatineau
```

Each language and region also has a function with its English name, which is the same thing:

```binx
humanize.canadian_french().money(12.50, "CAD")          // 12,50 $
humanize.brazilian_portuguese().money(12.50, "BRL")     // R$ 12,50
humanize.portuguese().money(12.50, "BRL")               // R$ 12,50
```

The code is text in quotes, and still checked: `humanize.language("pt-BB")` doesn't compile. For a code that arrives while the program runs, from a browser or an account, there's `locale`, which can fail:

```binx
humanize.locale("pt_BR")?.number(1234.5)        // 1.234,5
humanize.locale("fr-SN")?.number(1234.5)        // 1 234,5
humanize.locale("xx")?                          // fails: humanize doesn't speak "xx". It has de, de-AT, ...
```

It reads `pt-BR`, `pt_BR` and `pt-br`. A region that isn't there speaks as the nearest one: `es-PE` as `es-419` (Latin America), `pt-AO` as `pt-PT`, `fr-SN` as `fr`.

| Language | By name | Regions with something of their own |
|---|---|---|
| English `en` (`en-US`) | `english()`, `american_english()` | `en-CA` `canadian_english()`, `en-GB` `british_english()`, `en-AU` `australian_english()`, `en-IN` `indian_english()` |
| French `fr` (`fr-FR`, `fr-BE`) | `french()` | `fr-CA` `canadian_french()`, `fr-CH` `swiss_french()` |
| Portuguese `pt-BR` (`pt`) | `brazilian_portuguese()`, `portuguese()` | `pt-PT` `european_portuguese()` |
| Spanish `es` (`es-ES`) | `spanish()` | `es-419` `latin_american_spanish()`, `es-MX` `mexican_spanish()`, `es-AR` `argentinian_spanish()`, `es-CO` `colombian_spanish()`, `es-CL` `chilean_spanish()`, `es-US` `us_spanish()` |
| German `de` (`de-DE`) | `german()` | `de-AT` `austrian_german()`, `de-CH` `swiss_high_german()` |
| Italian `it` (`it-IT`) | `italian()` | `it-CH` `swiss_italian()` |

`humanize.locales()` lists them, for a menu.

## Sizes

```binx
humanize.bytes(1_234_567)                       // 1.2 MB
humanize.binary_bytes(1_234_567)                // 1.2 MiB
humanize.bytes(999)                             // 999 B
humanize.bytes(82_854_982)                      // 83 MB
```

At most two digits, or those before the point. Ask for others:

```binx
let en = humanize.language("en")
en.decimals(2).bytes(1_234_567)                 // 1.23 MB
en.digits(4).bytes(1_234_567)                   // 1.235 MB
en.digits(2).keep_zeros().bytes(1_000_000)      // 1.0 MB
en.long().bytes(1_234_567)                      // 1.2 megabytes
humanize.language("fr-CA").bytes(1_234_567)     // 1,2 Mo
```

There are three ways to count. `sizes` chooses one:

```binx
en.sizes("kB").bytes(1536)                      // 1.5 kB
en.sizes("KiB").bytes(1536)                     // 1.5 KiB
en.sizes("KB").bytes(1536)                      // 1.5 KB
```

`"kB"` counts by 1000, as disks and networks do, and is the usual one. `"KiB"` counts by 1024 and says so. `"KB"` counts by 1024 with the names of the first, as Windows and Laravel's `Number::fileSize` do.

The unit can be yours too:

```binx
en.fixed("M").bytes(512_000)                    // 0.51 MB
en.fixed("M").bytes(1_234_567_890)              // 1,235 MB
en.byte("B/s").bytes(1_200_000)                 // 1.2 MB/s
en.byte("bit").bytes(100_000_000)               // 100 Mbit
en.byte("").bytes(1_200_000)                    // 1.2 M
en.unit_space("").bytes(1_200_000)              // 1.2MB
humanize.bytes(10 * humanize.MEGABYTE)          // 10 MB
```

`byte` changes the letter and not the count: `byte("bit")` is for a number of bits. The sizes with a name go from `KILOBYTE` to `EXABYTE`, and from `KIBIBYTE` to `EXBIBYTE`.

`parse_bytes` reads them all, in any case, with the units of the language too:

```binx
humanize.parse_bytes("10 MB")?                  // 10000000
humanize.parse_bytes("1.5GiB")?                 // 1610612736
humanize.parse_bytes("42")?                     // 42
humanize.language("fr-CA").parse_bytes("1,5 Mo")?   // 1500000
en.sizes("KB").parse_bytes("7 KB")?             // 7168
humanize.parse_bytes("10 XB")?                  // fails: humanize doesn't know the unit "XB": "10 XB"
humanize.parse_bytes("10 EB")?                  // fails: this size is too big, the most is 9.2 EB: "10 EB"
humanize.parse_bytes("-1 MB")?                  // fails: a size can't be below zero: "-1 MB"
en.parse_big_bytes("1.5 ZB")?                   // 1500000000000000000000
```

`parse_big_bytes` gives a `Decimal`, for sizes that an `Int` can't hold.

`bytes_parts` gives the number and the unit apart, for a page that writes the unit smaller: `en.bytes_parts(1_234_567).number` is `1.2` and `.unit` is `MB`.

## Times

They use the types of the standard library's `time`: `time.Time` for a moment, `time.Duration` for a length. In these examples it's December 28, 2026, at noon.

### From now

```binx
humanize.ago(order.placed)                      // 3 hours ago
humanize.ago(order.arrives)                     // in 2 days
humanize.ago(time.now())                        // just now
humanize.from_now(time.hours(2))                // in 2 hours
humanize.from_now(time.hours(-2))               // 2 hours ago
```

One unit is written, and what's left over is dropped, as with someone's age: 1 hour 59 minutes is `1 hour ago`. A moment set 3 days from now is a little less than 3 days away once you print it, so it says `in 2 days`: add `nearest()` for the nearest unit.

`relative_to` counts from another moment than now, and `compared_to` says which came first:

```binx
en.relative_to(order.placed, now)               // 3 hours ago
en.compared_to(order.placed, now)               // 3 hours before
en.compared_to(order.arrives, now)              // 2 days after
```

### Lengths

```binx
humanize.duration(time.minutes(125))            // 2 hours 5 minutes
humanize.duration(time.days(45))                // 45 days
humanize.duration(time.milliseconds(250))       // 250 milliseconds
en.short().duration(time.seconds(93_784))       // 1d 2h 3m 4s
en.joined().duration(time.seconds(93_784))      // 1 day, 2 hours, 3 minutes and 4 seconds
en.parts(2).duration(time.seconds(93_784))      // 1 day 2 hours
```

Days are the longest unit, because a length alone doesn't know which months it goes through. `largest("year")` allows the longer ones, with years of 365.25 days and months of a twelfth of that.

### Between two moments

With two moments the calendar is there, so the months are real ones, and a day when the clocks change is a day:

```binx
humanize.between(time.date(2026, 1, 31), time.date(2026, 3, 1))    // 1 month 1 day
humanize.between(time.date(2024, 2, 29), time.date(2026, 12, 28))  // 2 years 9 months 4 weeks 1 day
```

### Settings of times

```binx
en.parts(2).relative_to(order.placed, now)              // 3 hours 12 minutes ago
en.short().relative_to(order.placed, now)               // 3h ago
en.with_article().from_now(time.hours(-1))              // an hour ago
en.named_days().from_now(time.days(-1))                 // yesterday
en.largest("day").from_now(time.days(-45))              // 45 days ago
en.smallest("day").from_now(time.hours(-5))             // today
en.skip("week").from_now(time.days(-10))                // 10 days ago
en.nearest().from_now(time.minutes(-119))               // 2 hours ago
en.just_now(60).from_now(time.seconds(-45))             // just now
en.labels(":time earlier", ":time later").from_now(time.days(-1))   // 1 day earlier
humanize.language("fr-CA").named_days().from_now(time.days(2))      // après-demain
humanize.language("pt-BR").named_days().from_now(time.days(-2))     // anteontem
```

The units are `"year"`, `"month"`, `"week"`, `"day"`, `"hour"`, `"minute"`, `"second"`, `"millisecond"`, `"microsecond"` and `"nanosecond"`.

For some distances you may want a text of your own. `distances` takes them from the nearest, and the first one that the time is under is written:

```binx
let mine = en.distances([humanize.Distance(time.minutes(5), "moments ago", "in a moment"), humanize.Distance(time.days(60), ":count fortnights ago", "in :count fortnights", time.days(14))])
mine.from_now(time.minutes(-2))                         // moments ago
mine.from_now(time.days(30))                            // in 2 fortnights
mine.from_now(time.days(-90))                           // 2 months ago
```

`:time` is what humanize says without it, like `3 minutes`. `:count` is how many times the length that comes last fits.

### Lengths read back

```binx
humanize.parse_duration("1h 30m")?.in_seconds()            // 5400
humanize.parse_duration("2 days, 4 hours")?.in_hours()     // 52
humanize.parse_duration("1.5 hours")?.in_minutes()         // 90
humanize.language("fr-CA").parse_duration("2 heures et 5 minutes")?.in_minutes()   // 125
humanize.parse_duration("15")?                          // fails: 15 of what? A length of time needs its units, like "5 min": "15"
humanize.parse_duration("3 fortnights")?                // fails: humanize doesn't know the unit "fortnights": "3 fortnights"
humanize.parse_duration("300 years")?                   // fails: this length is too long, the most is 292 years: "300 years"
```

Every language reads its own words, long and short, and the English ones. `m` is a minute, and `M` or `mo` a month.

## Numbers

These take an `Int`, a `Float`, a `Decimal`, or a `humanize.big(text)?` of any length.

### In full

```binx
humanize.number(1_234_567)                              // 1,234,567
humanize.number(1234.5)                                 // 1,234.5
humanize.number(humanize.big("123456789012345678901234567890")?)   // 123,456,789,012,345,678,901,234,567,890
humanize.language("de").number(1234567.5)               // 1.234.567,5
humanize.language("en-IN").number(1234567)              // 12,34,567
humanize.count(1234, "order", "orders")                 // 1,234 orders
humanize.language("fr-CA").count(0, "commande", "commandes")   // 0 commande
humanize.plural(1234, "order", "orders")                // orders
```

A number keeps every digit, and a `Decimal` its zeros too: `19.90` is `19.90`. `count` takes both words, and the language says which one to use; `plural` gives the word alone. When you'd rather not write plurals yourself, the [inflect](https://github.com/binx-packages/inflect) package finds them.

```binx
en.decimals(2).number(1234.5)                           // 1,234.50
en.max_decimals(2).number(3.14159)                      // 3.14
en.digits(3).number(0.00123456)                         // 0.00123
en.decimals(0).rounding("half-even").number(2.5)        // 2
en.signed().number(12)                                  // +12
en.thousands("_").number(1234567)                       // 1_234_567
```

### Shorter

```binx
humanize.compact(1_234_567)                             // 1.2M
humanize.compact(999_999)                               // 1M
humanize.words(1_234_567)                               // 1.2 million
humanize.language("fr-CA").words(2_500_000_000)         // 2,5 milliards
humanize.language("pt-BR").words(1_234_567)             // 1,2 milhão
humanize.language("pt-PT").words(1_234_567)             // 1,2 milhões
humanize.language("en-IN").words(1_234_567)             // 12 lakh
en.decimals(1).compact(1_000_000)                       // 1.0M
en.scale(["", "k", " mil"]).compact(1_234_567)          // 1.2 mil
```

### Ordinals

```binx
humanize.ordinal(2)                                     // 2nd
humanize.language("fr-CA").ordinal(1)                   // 1er
humanize.language("fr-CA").feminine().ordinal(1)        // 1re
humanize.language("pt-BR").ordinal(2)                   // 2º
```

### Percentages

`percent` takes the percentage, as Laravel does, and `ratio` takes the part of 1:

```binx
humanize.percent(12.5)                                  // 12.5%
humanize.ratio(0.125)                                   // 12.5%
humanize.language("fr-CA").percent(14.975)              // 14,98 %
humanize.language("fr-CA").max_decimals(3).percent(14.975)   // 14,975 %
```

### SI prefixes

```binx
humanize.si(12_500, "Hz")                               // 12.5 kHz
humanize.si(0.0000125, "F")                             // 12.5 µF
humanize.parse_si("12.5 kHz", "Hz")?                    // 12500
```

At most three digits, from `q` (10⁻³⁰) to `Q` (10³⁰). `si_parts` gives the number and the unit apart.

`fixed("k")` always writes the same prefix, and `unit_space("")` takes the space away, as for sizes.

### Patterns

A pattern draws the number, as in go-humanize's `FormatFloat` and in spreadsheets:

```binx
humanize.format(12345.678, "#,###.##")?                 // 12,345.68
humanize.format(12345.678, "#.###,##")?                 // 12.345,68
humanize.format(12345.678, "# ###,#")?                  // 12 345,7
humanize.format(12345.678, "#,###.")?                   // 12,346
humanize.format(12345.678, "+#.#")?                     // +12345.7
humanize.format(12345.678, "#,##.##")?                  // fails: this isn't a pattern like "#,###.##", three digits come after a separator: "#,##.##"
```

`#` or `0` is a digit, and the marks between them can be any others: the last one comes before the decimals, and what's before it separates the thousands. So `#,###` has a comma before three decimals, as in go-humanize; for separators alone, end with the point: `#,###.`. A pattern without a mark (`####`) has no decimals, and an empty one is `#,###.##`.

Read it once when you write many numbers. Its marks are used in every language:

```binx
let table = humanize.english().pattern("#,###.00")?
table.number(1234.5)                                    // 1,234.50
```

### Numbers read back

```binx
humanize.parse_number("1,234.50")?                      // 1234.50
humanize.language("fr-CA").parse_number("1 234,50")?    // 1234.50
humanize.language("pt-BR").parse_number("1.234,50")?    // 1234.50
humanize.parse_number("12,50")?                         // fails: this isn't a number: "12,50"
```

The answer is a `Decimal`, so that prices stay exact. Separators must be where the language puts them.

## Money

```binx
humanize.language("en-CA").money(12.50, "CAD")          // $12.50
humanize.language("fr-CA").money(12.50, "CAD")          // 12,50 $
humanize.language("fr-CA").money(1234.50, "USD")        // 1 234,50 $ US
humanize.language("pt-BR").money(12.50, "BRL")          // R$ 12,50
humanize.language("de").money(1234.50, "EUR")           // 1.234,50 €
humanize.money(1500, "JPY")                             // ¥1,500
```

The amount is a `Decimal`. The currency is an ISO 4217 code, checked when you compile; `humanize.Currency.from(text)?` takes one that arrives. Each has the decimals people write: 2 for the dollar, 0 for the yen, 3 for the Kuwaiti dinar.

Amounts kept in cents, as Stripe and many databases do, go to `cents`:

```binx
let canada = humanize.language("en-CA")
canada.cents(1250, "CAD")                               // $12.50
canada.cents(1250, "JPY")                               // JP¥1,250
canada.compact_money(1_234_567, "CAD")                  // $1.2M
canada.drop_zero_cents().money(12, "CAD")               // $12
canada.symbol("code").money(12.50, "CAD")               // CAD 12.50
canada.money(12.50, "USD")                              // US$12.50
canada.symbol("narrow").money(12.50, "USD")             // $12.50
```

## Lists

```binx
let cities = ["Laval", "Gatineau", "Québec", "Sherbrooke", "Rimouski"]
humanize.list(cities)                                   // Laval, Gatineau, Québec, Sherbrooke and Rimouski
humanize.any_of(["Laval", "Gatineau"])                  // Laval or Gatineau
en.limit(2).list(cities)                                // Laval, Gatineau and 3 others
en.limit(2).others("more city", "more cities").list(cities)   // Laval, Gatineau and 3 more cities
en.oxford().list(["Laval", "Gatineau", "Québec"])       // Laval, Gatineau, and Québec
humanize.language("fr-CA").limit(2).list(cities)        // Laval, Gatineau et 3 autres
humanize.language("es").list(["padres", "hijos"])       // padres e hijos
en.conjunction("as well as").list(["Laval", "Gatineau"])   // Laval as well as Gatineau
```

## Every setting

Each one gives a new value, so you can keep it and go on from it. Making one costs less than writing a number.

| Setting | What it does | Without it |
|---|---|---|
| `decimals(n)` | exactly `n` decimals, up to 1000 | as each function says |
| `max_decimals(n)` | at most `n`, without zeros at the end | |
| `digits(n)` | at most `n` digits, and never fewer than before the point | 2 for sizes and `compact`, 3 for `si` |
| `keep_zeros()` | with `digits`, zeros at the end stay | they go |
| `rounding(how)` | `"half-up"`, `"half-even"`, `"down"`, `"up"` | `"half-up"` |
| `signed()` | a `+` before what's above zero | |
| `thousands(text)`, `point(text)` | your own separators, for money too | the language's |
| `pattern(text)` | the separators, decimals and sign of a [pattern](#patterns); it can fail | |
| `scale(words)` | your own words for the thousands of `compact` | `K`, `M`, `B`, `T` |
| `plain_spaces()` | [ordinary spaces](#spaces-that-dont-break) everywhere | the language's |
| `max_text(bytes)` | the longest text the `parse` functions and `big` take | 1000 |
| `short()`, `long()` | `3h ago`; `1.2 megabytes` | long for times, short for sizes |
| `sizes(units)` | `"kB"`, `"KiB"`, `"KB"` | `"kB"` |
| `fixed(prefix)` | always this one, from `"q"` to `"Q"`, `""` for none; sizes and `si` | the one that fits |
| `byte(text)` | another unit in a size: `"B/s"`, `"bit"` | the language's |
| `unit_space(text)` | what goes before a unit, in sizes and `si` | the language's |
| `parts(n)` | at most `n` units of time, 0 for all | 1 from now, all for a length |
| `largest(unit)`, `smallest(unit)` | the longest and the shortest unit | year to second from now, day to second for a length |
| `skip(unit)` | never this one; call it again for more | |
| `joined()` | commas and "and" between the parts | spaces |
| `nearest()` | rounds the last unit | drops what's left |
| `with_article()` | `an hour ago` | `1 hour ago` |
| `named_days()` | `yesterday`, `tomorrow` | `1 day ago` |
| `just_now(seconds)` | `just now` under so many seconds | under 1 |
| `labels(past, future)` | your words around `:time` | the language's |
| `distances(list)` | a text of your own under some distances | |
| `feminine()` | `1re`, `3 outras` | masculine |
| `limit(n)` | at most `n` items of a list | all |
| `others(one, many)` | what the others are | `other`, `others` |
| `oxford()` | the comma before "and", in English | |
| `conjunction(word)` | the word before the last item of `list` | "and" |
| `symbol(how)` | `"symbol"`, `"narrow"`, `"code"` | `"symbol"` |
| `drop_zero_cents()` | `$12` | `$12.00` |

## Spaces that don't break

French writes `12,50 $` and Brazil `R$ 12,50` with a space at which a line isn't cut (U+00A0, and in some places the narrow U+202F). It looks like an ordinary space, and isn't the same text: a test that compares with a `" "` typed on a keyboard fails. When you compare, or write a file that other programs read, ask for ordinary ones:

```binx
humanize.language("fr-CA").money(12.50, "CAD") == "12,50 $"                  // false
humanize.language("fr-CA").plain_spaces().money(12.50, "CAD") == "12,50 $"   // true
```

The `parse` functions read both.

## A number type of yours

Every function that takes a number takes any type that implements `humanize.Quantity`: give its two methods, from the number inside it.

```binx
type Meters implements humanize.Quantity {
  value: Decimal

  fn figure(self) -> humanize.Figure {
    self.value.figure()
  }

  // The number when it's an Int, which is quicker to write, or humanize.NOT_WHOLE.
  fn whole(self) -> Int {
    self.value.whole()
  }
}
```

## Compared with Go, Rust and Laravel

| | humanize | go-humanize 1.1 | Rust: bytesize 2, humantime 2, number_prefix 0.4 | Carbon 3, Laravel's `Number` |
|---|---|---|---|---|
| Sizes, by 1000 and by 1024 | yes | yes | yes | by 1024, written KB |
| Sizes read back | exact, too big fails | through a float | through a float | no |
| `3 hours ago` | yes | yes | no | yes |
| By the calendar | yes | no, a month is 30 days | no | yes |
| Several parts, short forms | yes | no | several parts | yes |
| Lengths read back | yes, in each language | no | yes, in English | yes, in each language |
| Separators, compact, SI | yes | separators and SI | prefixes | separators and compact |
| Numbers read back | yes, a `Decimal` | no | no | yes, a float |
| Numbers longer than a Decimal | yes | yes (`big.Int`) | no | no |
| Patterns, like `#,###.##` | yes | yes | no | no |
| Money | yes | no | no | yes |
| Lists | yes | in English | no | `Arr::join` |
| Languages | 6, with 16 regions | English | English | over 250 in Carbon |
| Number to words (`twelve`) | no | no | no | yes (`Number::spell`) |
| Fuzzy dates in, like "3 hours ago" | no | no | no | yes |
| Timestamps (RFC 3339) | in the standard library's `time` | no | yes | yes |

### Function by function

What answers each public function of go-humanize, and of the Rust crates that do the same work.

| go-humanize 1.1 | humanize |
|---|---|
| `Bytes`, `IBytes`, `BigBytes`, `BigIBytes` | `bytes`, `binary_bytes`; with `big(text)?` for the long ones |
| `BytesN`, `IBytesN` | `digits(n).keep_zeros().bytes(...)` |
| `ParseBytes`, `ParseBigBytes` | `parse_bytes`, `parse_big_bytes` |
| `KByte`, `MiByte`... | `KILOBYTE`, `MEBIBYTE`...; from ZB on, `parse_big_bytes("1 ZB")` |
| `Comma`, `Commaf`, `BigComma`, `BigCommaf` | `number` |
| `CommafWithDigits`, `FtoaWithDigits` | `max_decimals(n).rounding("down").number(...)`, and `thousands("")` for the second |
| `Ftoa` | `thousands("").number(...)` |
| `ParseComma`, `ParseCommaf` | `parse_number` |
| `FormatFloat`, `FormatInteger` | `format`, `pattern` |
| `Ordinal` | `ordinal` |
| `SI`, `SIWithDigits`, `ComputeSI` | `si`, `max_decimals(n).si(...)`, `si_parts` |
| `ParseSI` | `parse_si`, with the unit you expect, so that `5 m` is 5 metres and not "5 milli" |
| `Time`, `RelTime` | `ago`, `relative_to`, with `labels` for other words |
| `CustomRelTime` | `distances` |
| `Day`, `Week`, `Month`, `Year`, `LongTime` | `time.days(n)` of the standard library |
| `english.Plural`, `PluralWord` | `count`, `plural`; for a plural you don't give, the inflect package |
| `english.WordSeries`, `OxfordWordSeries` | `list`, `any_of`, `conjunction(word)`, `oxford()` |

| Rust | humanize |
|---|---|
| **humansize** 2.1: `format_size`, `format_size_i`, `make_format` | `bytes`; a value with settings is what `make_format` gives |
| `DECIMAL`, `BINARY`, `WINDOWS` | `sizes("kB")`, `sizes("KiB")`, `sizes("KB")` |
| `decimal_places`, `decimal_zeroes` | `max_decimals(n)`, `decimals(n)`; not two decimals for 1.50 with none for 1 |
| `fixed_at`, `base_unit`, `suffix` | `fixed("M")`, `byte("bit")`, `byte("B/s")` |
| `long_units`, `space_after_value` | `long()`, `unit_space("")` |
| **bytesize** 2: `ByteSize::display`, `si`, `iec`, `si_short`, `iec_short` | `bytes`, `binary_bytes`, `byte("")` |
| `si_bits`, `iec_bits` | `byte("bit").bytes(8 * n)` |
| `as_mb`, `as_unit` | `fixed("M")` for a text; `n.to_float() / 1e6` for a number |
| `ByteSize::mb(5)`, `MB`, `checked_add`, `is_zero` | `5 * MEGABYTE`: a size is an `Int`, and an overflow stops the program |
| `FromStr`, `serde` | `parse_bytes`; an `Int` goes into JSON as it is |
| **humantime** 2: `format_duration`, `parse_duration`, `Duration` | `duration`, `parse_duration`, `time.Duration` |
| `format_rfc3339`, `parse_rfc3339`, `Timestamp` | `t.iso()`, `time.parse(text)?` of the standard library |
| **number_prefix** 0.4: `NumberPrefix::decimal`, `binary` | `si_parts`, `bytes_parts` |
| `upper`, `lower`, `caps`, `symbol` | `long()` for the names; `.upper()` and `.lower()` of a text |
| `FromStr` | `parse_bytes`, `parse_si` |
| **human_format** 1.2: `Formatter::format`, `with_units` | `si(n, unit)`, `compact` |
| `with_decimals`, `with_separator`, `with_suffix` | `decimals(n)`, `unit_space(text)`, `fixed("M")` |
| `Scales::SI`, `Scales::Binary`, `with_scales` | `si`, `binary_bytes`, `scale(words)`, always by 1000 |
| `try_parse`, `parse_or_clamp` | `parse_si`, `parse_bytes`; an unknown suffix always fails |
| **timeago** 0.6: `convert`, `convert_chrono` | `from_now`, `ago`, `relative_to` |
| `num_items`, `max_unit`, `min_unit`, `ago` | `parts(n)`, `largest(unit)`, `smallest(unit)`, `labels(...)` |
| `too_low`, `too_high`, `max_duration` | `just_now(seconds)`, `distances` |
| `Language`, 19 of them | 6 languages, with their regions |
| `format_5chars`, `format` with a `Style` | `short()`, `long()` |

It needs no other package. [inflect](https://github.com/binx-packages/inflect) also has languages and ordinals, and humanize doesn't use it on purpose: inflect finds the plural of any word, and carries thousands of words for that; here the words are known, and what matters is separators, currencies and dates, which come from CLDR.

## Choices

Where the others differ from each other, or where we differ from them:

- **999,999 bytes are `1 MB`**, not go-humanize's `1000 kB`.
- **1,000,000 bytes are `1 MB`**, not `1.0 MB`; `keep_zeros()` brings the zero back.
- **A half goes up**: 2.5 is 3, as people learn at school and as ICU's web functions do. go-humanize drops the digits of `SI`.
- **A pattern is exact**: 1.005 with `#.##` is 1.01. go-humanize adds 0.005 to a float, and may write 1.00; it writes `-0.00` and `+0.00` too, and nine decimals for a pattern without a mark.
- **Zero has no minus.** ICU writes -$0.00 for -0.001, and here it's $0.00.
- **A month after January 31 is February 28**, not March 3 as PHP's `DateTime::diff` counts, so the days of a length that starts on the 29th, 30th or 31st may be different from Carbon's.
- **No Oxford comma** until you ask: `oxford()`.
- **"in 2 days"** and not Carbon's "2 days from now": it's CLDR's wording, and so are the short forms, like `há 3 h`.
- **A size read back is rounded** to the nearest byte, and a length to the nanosecond below.

## Speed

One pass over 8 values, on an Apple M1. The lowest is the fastest.

| 8 values | humanize | humanize `--unchecked` | Go (go-humanize) | Rust |
|---|---|---|---|---|
| Sizes, by 1000 | **0.30 µs** | **0.29 µs** | 2.37 µs | 0.50 µs (bytesize), 0.56 µs (number_prefix) |
| Sizes, by 1024 | **0.32 µs** | **0.32 µs** | 2.27 µs | 0.68 µs (bytesize) |
| Sizes read back | 0.20 µs | 0.17 µs | 0.46 µs | **0.11 µs** (bytesize) |
| Whole numbers with separators | 0.32 µs | 0.33 µs | **0.20 µs** | – |
| Floats with separators | **0.79 µs** | 0.80 µs | 1.06 µs | – |
| Ordinals | **0.30 µs** | **0.29 µs** | **0.30 µs** | – |
| SI prefixes | **1.39 µs** | 1.42 µs | 1.68 µs | – |
| 3 hours ago | **1.12 µs** | **1.12 µs** | 1.30 µs | – |
| 1d 2h 3m 4s | 0.68 µs | 0.67 µs | – | **0.64 µs** (humantime) |
| Lengths read back | 0.30 µs | 0.28 µs | – | **0.16 µs** (humantime) |
| Lists of 4 | **0.82 µs** | **0.82 µs** | 1.29 µs | – |
| 1.2M | 0.79 µs | 0.75 µs | – | – |
| 1,2 million, in French | 0.86 µs | 0.82 µs | – | – |
| il y a 3 heures | 1.20 µs | 1.18 µs | – | – |
| 12,50 $, in French | 1.76 µs | 1.74 µs | – | – |

So a value takes 0.02 to 0.2 µs: 5 to 40 million a second. humanize is ahead of Go or level with it in every line but whole numbers, where Go takes two thirds of the time. Rust is ahead when it reads a text, by a little less than twice, and behind when it writes sizes.

These are the usual settings. One that changes how a number or a time is cut, like `decimals(2)` or `parts(2)`, takes a longer way: 0.15 to 0.4 µs a value.

How it was measured: `binx bench bench`, `go test -bench .` in `bench/go`, `cargo run --release` in `bench/rust`, three rounds taking turns, the best of each. **The computer was busy with other work** (load average 8 to 15): measure again on a quiet one before you rely on small differences.

## Limits

- An `Int` holds sizes up to 9.2 EB (8 EiB), so `parse_bytes` stops there, and `parse_big_bytes` goes on to 10³⁷. `bytes(humanize.big(text)?)` writes larger ones, up to quettabytes.
- A `Duration` holds up to 292 years. A `Time` goes from 1677 to 2262; in the 40 days at each end, the days may be off.
- The `parse` functions and `big` take up to 1000 bytes, and `decimals` and `digits` up to 1000: `max_text` changes the first.
- The phrases in English, French and Portuguese were read by a person who speaks them. The Spanish, German and Italian ones, mostly CLDR's, haven't been yet: corrections are welcome.
- Digits are always 0 to 9, and text goes from left to right.
- A language that writes words before a number (`about 3 hours`) needs a change in the package first: its command says so.
- Numbers aren't spelled: there's no `twelve`, as Laravel's `Number::spell` has.
- "3 hours ago" isn't read back: `parse_duration` reads `3 hours`.
- "1 000 000 de commandes": `count` doesn't add the French, Spanish, Portuguese and Italian "de" after exact millions.

## A new language

Each language is a folder of text files, and a region a folder in it with only what differs:

```
languages/fr/language.txt      its name, its codes, how it counts
languages/fr/numbers.txt       separators, 1,2 million, ordinals, sizes
languages/fr/times.txt         heures, il y a, hier
languages/fr/lists.txt         et, ou, autres
languages/fr/money.txt         where the sign goes, and the signs
languages/fr/fr_ca/            Canada, only what's its own
```

One command starts a language from Unicode's data, and explains the lines that CLDR doesn't have, for you to write:

```sh
tools/download.sh                          # once: CLDR, about 250 MB
binx run tools/language.bx new nl Dutch
binx run tools/language.bx check nl        # what's missing or wrong
binx run tools/language.bx diff nl         # where it differs from CLDR
binx run tools/language.bx make            # writes made/, which programs use
```

The name is the whole English one, because its function comes from it: `Dutch` makes `humanize.dutch()`. A region has its own (`new nl-BE Belgian Dutch`), and so can another code of a language, in the line `aliases: pt-BR = Brazilian Portuguese`. When two names would make the same function, `make` stops and says which.

`make` writes `made/`, and the line of `humanize.bx` that offers those functions: never edit them. A program that uses one language shouldn't carry the others: a coming version of the compiler leaves out those that nothing asks for.

## Tests

`./test.sh` runs them, with every line of the package required to run. Three of them compare with other programs, on values taken at random by the scripts of `tools/compare/`:

| Compared with | In the tests | Longer lists, by hand |
|---|---|---|
| ICU 78 (Node 26), 22 languages and regions | 1,694 | 88,374 |
| go-humanize 1.1 | 1,136 | 150,814 |
| Carbon 3.17, 8 languages and regions | 560 | 84,000 |

Every difference that's left is one of those above, a digit that Go's floats lose, or a newer CLDR here (49.1, and ICU 78 has 48); each is written down in the test that allows it. The others check that every language reads back what it writes, and throw broken text at everything that reads.

## License

[Apache License, Version 2.0](LICENSE). The data of the languages comes from Unicode's CLDR, under the Unicode License V3: see [NOTICE](NOTICE).
