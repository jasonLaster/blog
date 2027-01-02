import { readFileSync } from "node:fs";
const known = new Map();
export function ext(key) {
  if (!known.has(key)) {
    const format = { 255: ".jpg", 137: ".png", 71: ".gif", 82: ".webp" }[
      readFileSync("data/media/" + key)[0]
    ];
    if (!format) throw Error("Unknown image type");
    known.set(key, format);
  }
  return known.get(key);
}
