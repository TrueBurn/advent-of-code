//! Same four kernels in every language; the checksums must match.
use std::collections::HashMap;
use std::time::Instant;

fn randoms(n: usize) -> Vec<u64> {
    let mut x = 1u64;
    (0..n)
        .map(|_| {
            x = x * 48271 % 2147483647;
            x
        })
        .collect()
}

fn squares() -> u64 {
    let n = 500;
    let g: Vec<bool> = randoms(n * n).iter().map(|v| v % 8 == 0).collect();
    let mut total = 0;
    for i in 0..n * n {
        if !g[i] {
            continue;
        }
        for k in 1..n - (i / n).max(i % n) {
            if g[i + k] && g[i + k * n] && g[i + k * n + k] {
                total += 1;
            }
        }
    }
    total
}

fn counting() -> u64 {
    let mut counts: HashMap<u64, u64> = HashMap::new();
    for v in randoms(2000000) {
        *counts.entry(v % 300007).or_insert(0) += 1;
    }
    counts.values().map(|c| c * c).sum()
}

fn flood() -> u64 {
    let n = 1500;
    let mut wall: Vec<bool> = randoms(n * n).iter().map(|v| v % 4 == 0).collect();
    // Solid border, so neighbours never leave the grid.
    for i in 0..n {
        for p in [i, n * n - 1 - i, i * n, i * n + n - 1] {
            wall[p] = true;
        }
    }
    let start = n * (n / 2) + n / 2;
    wall[start] = false;
    let mut dist = vec![-1i64; n * n];
    dist[start] = 0;
    let mut queue = vec![start];
    let mut at = 0;
    while at < queue.len() {
        let p = queue[at];
        at += 1;
        for q in [p - 1, p + 1, p - n, p + n] {
            if !wall[q] && dist[q] < 0 {
                dist[q] = dist[p] + 1;
                queue.push(q);
            }
        }
    }
    queue.len() as u64 * 10000 + dist[queue[queue.len() - 1]] as u64
}

fn sorting() -> u64 {
    let mut r = randoms(1000000);
    r.sort();
    r.iter().step_by(1000).sum()
}

fn main() {
    let kernels: [(&str, fn() -> u64); 4] = [("squares", squares), ("counting", counting), ("flood", flood), ("sorting", sorting)];
    for (name, f) in kernels {
        let t = Instant::now();
        let result = f();
        println!("{name} {:.1} {result}", t.elapsed().as_secs_f64() * 1000.0);
    }
}
