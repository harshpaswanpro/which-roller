// The same search as in src/foil/model.py. A test checks that both give equal results.
export const turn = (c, i) => Math.PI * c.rollers[i]
export function fit(c, holes, i) {
  const step = turn(c, i); let best = { score: -1e9, hit: 0, n: 1, start: 0 }
  for (const h of holes) { const start = h % step, n = Math.floor((c.view - start) / step) + 1; let hit = 0; for (let k = 0; k < n; k++) if (holes.some(x => Math.abs(start + k * step - x) <= c.close)) hit++; const score = hit - .5 * (n - hit); if (score > best.score) best = { score, hit, n, start } }
  return best
}
export function comb(c, holes) { if (!holes.length) return -1; const f = c.rollers.map((_, i) => fit(c, holes, i)); let i = 0; f.forEach((q, k) => { if (q.score > f[i].score) i = k }); return f[i].hit / f[i].n >= c.least && f[i].hit >= 4 ? i : -1 }
