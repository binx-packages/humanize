// The same values as ../humanize_bench.bx, with go-humanize: go test -bench .
package bench

import (
	"testing"
	"time"

	"github.com/dustin/go-humanize"
	"github.com/dustin/go-humanize/english"
)

var sizes = []int64{0, 512, 1_536, 82_854, 1_234_567, 999_999_999, 5_368_709_120, 1_208_925_819_614_629}
var sizeTexts = []string{"42", "10 MB", "1.5 GiB", "512kB", "7 TB", "1.25 MiB", "300 b", "2 EB"}
var floats = []float64{0.5, 1234.5, 3.14159, 1234567.891, 0.000012, 99.99, 5e9, 7.0}
var seconds = []int{1, 59, 125, 7_380, 93_784, 1_209_600, 7_776_000, 63_072_000}
var cities = []string{"Laval", "Gatineau", "Sherbrooke", "Rimouski"}

var sink int

func each[T any](b *testing.B, list []T, f func(T) string) {
	b.ReportAllocs()
	for b.Loop() {
		for _, v := range list {
			sink += len(f(v))
		}
	}
}

func BenchmarkBytes(b *testing.B)  { each(b, sizes, func(n int64) string { return humanize.Bytes(uint64(n)) }) }
func BenchmarkIBytes(b *testing.B) { each(b, sizes, func(n int64) string { return humanize.IBytes(uint64(n)) }) }
func BenchmarkComma(b *testing.B)  { each(b, sizes, humanize.Comma) }
func BenchmarkCommaf(b *testing.B) { each(b, floats, humanize.Commaf) }
func BenchmarkOrdinal(b *testing.B) { each(b, seconds, humanize.Ordinal) }
func BenchmarkSI(b *testing.B) {
	each(b, floats, func(f float64) string { return humanize.SI(f, "Hz") })
}
func BenchmarkRelTime(b *testing.B) {
	now := time.Unix(1_798_459_200, 0)
	each(b, seconds, func(s int) string {
		return humanize.RelTime(now.Add(-time.Duration(s)*time.Second), now, "ago", "from now")
	})
}
func BenchmarkParseBytes(b *testing.B) {
	b.ReportAllocs()
	for b.Loop() {
		for _, s := range sizeTexts {
			n, _ := humanize.ParseBytes(s)
			sink ^= int(n)
		}
	}
}
func BenchmarkList(b *testing.B) {
	b.ReportAllocs()
	for b.Loop() {
		for range 8 {
			sink += len(english.WordSeries(cities, "and"))
		}
	}
}
