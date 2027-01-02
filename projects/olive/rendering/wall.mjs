import { loadSculta } from "sculta-3d";
import fs from "node:fs";
const engine = await loadSculta(),
  parts = [];
function block(mat, a, b, r = 0.035) {
  const size = a.map((v, i) => Math.abs(b[i] - v)),
    c = a.map((v, i) => (v + b[i]) / 2);
  const s = engine.createSession();
  try {
    const code =
      "panel=box(" +
      size +
      ') | bevel("all",' +
      Math.min(r, Math.min(...size) * 0.22) +
      ") | move(" +
      c +
      ")";
    const m = s.eval(code, { strict: true, unit: "in" }).parts.panel;
    if (!m.watertight || m.size.some((v, i) => Math.abs(v - size[i]) > 0.001))
      throw Error(code);
    const obj = new TextDecoder()
      .decode(s.exportBytes("obj", { part: "panel" }))
      .split("\n");
    const rows = (p) =>
      obj
        .filter((x) => x.startsWith(p + " "))
        .map((x) => x.split(" ").slice(1).map(parseFloat));
    parts.push({
      mat,
      code,
      v: rows("v"),
      f: rows("f").map((t) => t.map((k) => k - 1)),
    });
  } finally {
    s.free();
  }
}
for (const right of [false, true]) {
  const xyz = (u, d, z) => (right ? [169 - d, 131 - u, z] : [u, 131 - d, z]);
  function board(mat, u, d, z, w, t, h, r) {
    block(mat, xyz(u, d, z), xyz(u + w, d + t, z + h), r);
  }
  let start = right ? 17.5 : 73.5;
  for (const w of right ? [30, 24] : [30, 30, 18]) {
    board("case", start, 0.375, 4.5, w, 14.75, 30);
    const n = w === 18 ? 1 : 2;
    for (let i = 0; i < n; i++) {
      const u = start + (i * w) / n + 0.08,
        width = w / n - 0.16,
        x = u + (i ? 1.5 : width - 1.5);
      board("white", u, 15.125, 4.58, width, 0.625, 29.84);
      board("brass", x - 0.16, 16.845, 25.3, 0.32, 0.155, 5.625, 0.05);
      for (const h of [25.582, 30.643])
        board("brass", x - 0.12, 15.75, h - 0.12, 0.24, 1.13, 0.24);
    }
    start += w;
  }
  board("white", right ? 16 : 73.5, 0, 0, right ? 55.5 : 80.5, 12.75, 4.5);
  if (!right) board("white", start, 0, 4.5, 2.5, 15.75, 30);
  const oak = right ? "end" : "oak";
  board(oak, right ? 17 : 73, 0, 34.5, right ? 55 : 96, 17, 1.5, 0.075);
  for (const h of [50, 67])
    board(oak, right ? 22.875 : 90.875, 0, h - 2, 43.25, 10.25, 2, 0.08);
}
block("white", [153.25, 113.5, 4.5], [154, 115.25, 34.5]);
block("white", [152, 5, 16.75], [169, 59.5, 17.5]);
block("end", [152, 5, 16.72], [152.76, 59.5, 17.52]);
block("white", [154, 5, 0], [169, 59.5, 4.5]);
block("white", [152.75, 5, 4.5], [169, 59.5, 5.25]);
for (const y of [5, 21.75, 38.5, 55.25])
  block("white", [152.75, y, 5.25], [169, y + 0.75, 16.75]);
block("white", [152.75, 56, 4.5], [169, 59.5, 16.75]);
block("white", [153.5, 113.45, 0], [158, 119.5, 4.5]);
fs.writeFileSync("wall.json", JSON.stringify(parts));
console.log(parts.length, "strict solids");
