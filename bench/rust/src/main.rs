// The same values as ../humanize_bench.bx, with bytesize, humantime and
// number_prefix: cargo run --release
use bytesize::ByteSize;
use number_prefix::NumberPrefix;
use std::hint::black_box;
use std::time::{Duration, Instant};

const SIZES: [u64; 8] = [0, 512, 1_536, 82_854, 1_234_567, 999_999_999, 5_368_709_120, 1_208_925_819_614_629];
const SIZE_TEXTS: [&str; 8] = ["42", "10 MB", "1.5 GiB", "512kB", "7 TB", "1.25 MiB", "300 b", "2 EB"];
const SECONDS: [u64; 8] = [1, 59, 125, 7_380, 93_784, 1_209_600, 7_776_000, 63_072_000];
const LENGTH_TEXTS: [&str; 8] = ["1h 30m", "2 days", "5min", "45s", "3h 20m 10s", "250ms", "1w 2d", "10 minutes"];

fn each<T: Copy, R>(name: &str, list: &[T], f: impl Fn(T) -> R) {
    let pass = || {
        for v in list {
            black_box(f(black_box(*v)));
        }
    };
    let t = Instant::now();
    let mut calls = 0u32;
    while t.elapsed().as_millis() < 25 {
        pass();
        calls += 1;
    }
    let mut times: Vec<f64> = (0..10)
        .map(|_| {
            let t = Instant::now();
            for _ in 0..calls {
                pass();
            }
            t.elapsed().as_nanos() as f64 / calls as f64
        })
        .collect();
    times.sort_by(|a, b| a.total_cmp(b));
    println!("{name:<28} {:>9.0} ns", times[5]);
}

fn main() {
    each("bytes bytesize", &SIZES, |n| ByteSize(n).display().si().to_string());
    each("binary bytesize", &SIZES, |n| ByteSize(n).display().iec().to_string());
    each("bytes number_prefix", &SIZES, |n| match NumberPrefix::decimal(n as f64) {
        NumberPrefix::Standalone(b) => format!("{b} B"),
        NumberPrefix::Prefixed(p, n) => format!("{n:.1} {p}B"),
    });
    each("parse_bytes bytesize", &SIZE_TEXTS, |s| s.parse::<ByteSize>().unwrap());
    each("duration humantime", &SECONDS, |s| humantime::format_duration(Duration::from_secs(s)).to_string());
    each("parse_duration humantime", &LENGTH_TEXTS, |s| humantime::parse_duration(s).unwrap());
}
