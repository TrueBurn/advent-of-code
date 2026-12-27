/** Same four kernels in every language; the checksums must match. */
function randoms(n: number): number[] {
  const out: number[] = [];
  for (let i = 0, x = 1; i < n; i++) {
    x = (x * 48271) % 2147483647;
    out.push(x);
  }
  return out;
}

function squares(): number {
  const n = 500;
  const g = randoms(n * n).map((v) => v % 8 === 0);
  let total = 0;
  for (let i = 0; i < n * n; i++) {
    if (!g[i]) continue;
    const end = n - Math.max(Math.floor(i / n), i % n);
    for (let k = 1; k < end; k++) if (g[i + k] && g[i + k * n] && g[i + k * n + k]) total++;
  }
  return total;
}

function counting(): number {
  const counts = new Map<number, number>();
  for (const v of randoms(2000000)) counts.set(v % 300007, (counts.get(v % 300007) ?? 0) + 1);
  let total = 0;
  for (const c of counts.values()) total += c * c;
  return total;
}

function flood(): number {
  const n = 1500;
  const wall = randoms(n * n).map((v) => v % 4 === 0);
  // Solid border, so neighbours never leave the grid.
  for (let i = 0; i < n; i++) wall[i] = wall[n * n - 1 - i] = wall[i * n] = wall[i * n + n - 1] = true;
  const start = n * (n / 2) + n / 2;
  wall[start] = false;
  const dist: number[] = new Array(n * n).fill(-1);
  dist[start] = 0;
  const queue = [start];
  for (let at = 0; at < queue.length; at++) {
    const p = queue[at];
    for (const q of [p - 1, p + 1, p - n, p + n]) {
      if (!wall[q] && dist[q] < 0) {
        dist[q] = dist[p] + 1;
        queue.push(q);
      }
    }
  }
  return queue.length * 10000 + dist[queue[queue.length - 1]];
}

function sorting(): number {
  const r = randoms(1000000);
  r.sort((a, b) => a - b);
  let total = 0;
  for (let i = 0; i < r.length; i += 1000) total += r[i];
  return total;
}

for (const f of [squares, counting, flood, sorting]) {
  const t = performance.now();
  const result = f();
  console.log(f.name, (performance.now() - t).toFixed(1), result);
}
