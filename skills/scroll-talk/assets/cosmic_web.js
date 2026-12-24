/* Zel'dovich approximation: a cosmic web cheap enough to grow live in the browser.
   A particle at unperturbed position q sits at q + D*psi(q). Only the scalar D changes with time, so the whole
   film is one uniform in the vertex shader. cosmicWeb() returns web (= q, re-centred) and psi for D = 1 (today),
   plus dens (0..1), the density around each particle today, used for colour and size. Fixed seeds: same web every time. */
function cosmicWeb(n0, opt = {}) {
  const box = opt.box || [4.4, 2.6, 2.2], n = [110, 65, 55], m = [21, 13, 11], kc = 13, TAU = 2 * Math.PI;
  const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 };
  const r = rng(opt.seed || 9), R = rng(7), g = () => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(TAU * r());
  // 1. random displacement modes, psi_k ~ k/|k|^2 * delta_k, with a smooth small-scale cut
  const M = m.map(v => 2 * v + 1), coef = [0, 1, 2].map(() => new Float64Array(M[0] * M[1] * M[2] * 2));
  for (let a = -m[0]; a <= m[0]; a++) for (let b = -m[1]; b <= m[1]; b++) for (let c = -m[2]; c <= m[2]; c++) {
    const K = [TAU * a / box[0], TAU * b / box[1], TAU * c / box[2]], k = Math.hypot(...K), g1 = g(), g2 = g(); if (!k) continue;
    const A = k ** -1.75 * Math.exp(-(k * k) / (2 * kc * kc)), j = ((a + m[0]) * M[1] + b + m[1]) * M[2] + c + m[2];
    K.forEach((q, d) => { coef[d][2 * j] = A * q / k * g1; coef[d][2 * j + 1] = A * q / k * g2 });
  }
  // 2. separable inverse transform, one axis at a time (about 0.3 s in total)
  const F = coef.map(C => { let sh = M.slice(), X = C;
    for (let ax = 2; ax >= 0; ax--) { const out = sh.slice(); out[ax] = n[ax]; const Y = new Float64Array(out[0] * out[1] * out[2] * 2), co = [], si = [];
      for (let i = 0; i < n[ax]; i++) for (let q = 0; q < M[ax]; q++) { const p = TAU * (q - m[ax]) * i / n[ax]; co.push(Math.cos(p)); si.push(Math.sin(p)) }
      const st = [sh[1] * sh[2], sh[2], 1], so = [out[1] * out[2], out[2], 1], o1 = (ax + 1) % 3, o2 = (ax + 2) % 3;
      for (let u = 0; u < sh[o1]; u++) for (let v = 0; v < sh[o2]; v++) { const bi = u * st[o1] + v * st[o2], bo = u * so[o1] + v * so[o2];
        for (let i = 0; i < n[ax]; i++) { let x = 0, y = 0; for (let q = 0; q < M[ax]; q++) { const j = 2 * (bi + q * st[ax]), c = co[i * M[ax] + q], s = si[i * M[ax] + q]; x += X[j] * c - X[j + 1] * s; y += X[j] * s + X[j + 1] * c } const j = 2 * (bo + i * so[ax]); Y[j] = x; Y[j + 1] = y } }
      sh = out; X = Y }
    const f = new Float32Array(X.length / 2); for (let i = 0; i < f.length; i++) f[i] = X[2 * i]; return f });
  let s2 = 0; for (const f of F) for (const v of f) s2 += v * v;
  const nm = (opt.rms || .15) / Math.sqrt(s2 / F[0].length); // rms displacement today, in box units
  const at = (f, p) => { const i = p.map(Math.floor), t = p.map((v, d) => v - i[d]); let s = 0; for (let c = 0; c < 8; c++) { const a = c & 1, b = c >> 1 & 1, e = c >> 2; s += f[(((i[0] + a) % n[0]) * n[1] + (i[1] + b) % n[1]) * n[2] + (i[2] + e) % n[2]] * (a ? t[0] : 1 - t[0]) * (b ? t[1] : 1 - t[1]) * (e ? t[2] : 1 - t[2]) } return s };
  // 3. particles, density today, and a shift that puts the richest knot in the middle
  const web = new Float32Array(n0 * 3), psi = new Float32Array(n0 * 3), dens = new Float32Array(n0), H = [80, 47, 40], hist = new Float32Array(H[0] * H[1] * H[2]), Q = new Float32Array(n0 * 3);
  const cell = i => { let j = 0; for (let d = 0; d < 3; d++) { let x = (Q[3 * i + d] + psi[3 * i + d]) / box[d]; x -= Math.floor(x); j = j * H[d] + Math.min(H[d] - 1, Math.floor(x * H[d])) } return j };
  for (let i = 0; i < n0; i++) { const u = [R(), R(), R()]; for (let d = 0; d < 3; d++) { Q[3 * i + d] = u[d] * box[d]; psi[3 * i + d] = nm * at(F[d], u.map((v, e) => v * n[e])) } hist[cell(i)]++ }
  let best = 0; hist.forEach((v, i) => { if (v > hist[best]) best = i });
  const c = [Math.floor(best / (H[1] * H[2])), Math.floor(best / H[2]) % H[1], best % H[2]].map((v, d) => (v + .5) / H[d] * box[d]), mean = n0 / hist.length;
  for (let i = 0; i < n0; i++) { dens[i] = Math.min(1, Math.log(1 + hist[cell(i)] / mean) / 3.2);
    for (let d = 0; d < 3; d++) { let x = (Q[3 * i + d] + psi[3 * i + d] - c[d]) / box[d] + .5; x -= Math.floor(x); web[3 * i + d] = (x - .5) * box[d] - psi[3 * i + d] } }
  return { web, psi, dens };
}
/* Linear growth factor D(z), normalised to 1 today (Carroll, Press & Turner 1992 fit), and cosmic age in Gyr. */
const COSMO = { Om: .3089, h: .6774 };
const growth = (() => { const { Om } = COSMO, c = z => { const E = Om * (1 + z) ** 3 + 1 - Om, o = Om * (1 + z) ** 3 / E, l = (1 - Om) / E; return 2.5 * o / (o ** (4 / 7) - l + (1 + o / 2) * (1 + l / 70)) / (1 + z) }, n = c(0); return z => c(z) / n })();
const ageGyr = z => { const { Om, h } = COSMO, H0 = 100 * h / 977.8; return 2 / (3 * H0 * Math.sqrt(1 - Om)) * Math.asinh(Math.sqrt((1 - Om) / Om) * (1 + z) ** -1.5) };
