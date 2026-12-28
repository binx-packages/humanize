// What go-humanize writes, for tests/go_test.bx to compare with.
//
//	go run . 60 > ../../../tests/data/go.txt      60 numbers of each kind
//	go run . 20000 7 > /somewhere/big.txt         many more, with another seed
//
// A line is: kind, what's given, what go-humanize writes. Tabs are between them.
package main

import (
	"bufio"
	"fmt"
	"math"
	"math/big"
	"math/rand"
	"os"
	"strconv"
	"strings"
	"time"

	"github.com/dustin/go-humanize"
	"github.com/dustin/go-humanize/english"
)

func main() {
	count, seed := 60, int64(1)
	if len(os.Args) > 1 {
		count, _ = strconv.Atoi(os.Args[1])
	}
	if len(os.Args) > 2 {
		seed, _ = strconv.ParseInt(os.Args[2], 10, 64)
	}
	r := rand.New(rand.NewSource(seed))
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()

	// Of every size: as many between 10 and 100 as between 10 and 100 millions.
	size := func(digits float64) int64 { return int64(math.Pow(10, r.Float64()*digits)) }
	bigSize := func() *big.Int {
		n := big.NewInt(size(18))
		return n.Mul(n, big.NewInt(size(14)))
	}
	line := func(kind, given, text string) { fmt.Fprintf(out, "%s\t%s\t%s\n", kind, given, text) }

	fmt.Fprintln(out, "# Written by tools/compare/go with go-humanize v1.1.0.")
	names := []string{"B", "kB", "MB", "GB", "TB", "KiB", "MiB", "GiB", "TiB", "k", "Mi", " mb", " gib", ""}
	patterns := []string{"", "#,###.##", "#,###.", "#,###", "#.##", "#.###,##", "# ###,##", "#\u202f###,###", "+#,###.##", "+0.000,000", "+0000", "000,000.0000", "#'###.#########", "0."}
	fortnight := 14 * 24 * time.Hour
	magnitudes := []humanize.RelTimeMagnitude{
		{D: 5 * time.Minute, Format: "moments %s", DivBy: time.Second},
		{D: 20 * time.Minute, Format: "a while %s", DivBy: 1},
		{D: 2 * fortnight, Format: "a fortnight %s", DivBy: 1},
		{D: math.MaxInt64, Format: "%d fortnights %s", DivBy: fortnight},
	}
	base := time.Date(2026, 6, 24, 12, 0, 0, 0, time.UTC)
	for i := 0; i < count; i++ {
		n := size(18.9)
		line("bytes", fmt.Sprint(n), humanize.Bytes(uint64(n)))
		line("ibytes", fmt.Sprint(n), humanize.IBytes(uint64(n)))
		line("bytes4", fmt.Sprint(n), humanize.BytesN(uint64(n), 4))
		line("ibytes4", fmt.Sprint(n), humanize.IBytesN(uint64(n), 4))
		line("comma", fmt.Sprint(n), humanize.Comma(n))
		line("ordinal", fmt.Sprint(n%5000), humanize.Ordinal(int(n%5000)))

		b := bigSize()
		line("bigcomma", b.String(), humanize.BigComma(b))
		line("bigbytes", b.String(), humanize.BigBytes(new(big.Int).Set(b)))
		line("bigibytes", b.String(), humanize.BigIBytes(new(big.Int).Set(b)))

		f := float64(size(15)) / 1000
		line("commaf", strconv.FormatFloat(f, 'f', -1, 64), humanize.Commaf(f))
		s := math.Pow(10, r.Float64()*40-20)
		s, _ = strconv.ParseFloat(strconv.FormatFloat(s, 'g', 4, 64), 64)
		line("si", strconv.FormatFloat(s, 'g', -1, 64), humanize.SIWithDigits(s, 2, "Hz"))

		text := strconv.FormatFloat(float64(size(6))/100, 'f', -1, 64) + names[r.Intn(len(names))]
		if read, err := humanize.ParseBytes(text); err == nil {
			line("parse", text, fmt.Sprint(read))
		}

		ago := size(5.7)
		line("ago", fmt.Sprint(ago), humanize.RelTime(base.Add(-time.Duration(ago)*time.Second), base, "ago", "from now"))
		long := size(8.5)
		line("custom", fmt.Sprint(long), humanize.CustomRelTime(base.Add(-time.Duration(long)*time.Second), base, "ago", "from now", magnitudes))

		v := float64(size(9)) / math.Pow(10, float64(r.Intn(5)))
		if r.Intn(4) == 0 {
			v = -v
		}
		pattern := patterns[r.Intn(len(patterns))]
		if pattern != "+0000" {
			line("format", strconv.FormatFloat(v, 'f', -1, 64)+"|"+pattern, humanize.FormatFloat(pattern, v))
			line("integer", fmt.Sprint(int(v))+"|"+pattern, humanize.FormatInteger(pattern, int(v)))
		}
		words := []string{"Laval", "Gatineau", "Quebec", "Rimouski"}[:r.Intn(5)]
		line("series", strings.Join(words, "|"), english.WordSeries(words, "as well as"))
		line("oxford", strings.Join(words, "|"), english.OxfordWordSeries(words, "or"))
		line("plural", fmt.Sprint(n%3), english.PluralWord(int(n%3), "city", "cities"))
	}
}
