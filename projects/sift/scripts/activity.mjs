import { existsSync, readdirSync } from "node:fs";
import { readFileSync, writeFileSync, renameSync } from "node:fs";
const get = (key) => JSON.parse(readFileSync("data/" + key + ".json"));
const archive = existsSync("data/activity.json") ? get("activity") : {};
function prepare(key) {
  const { ids, rows } = key === "reposts" ? mergeReposts() : get(key);
  const seen = new Map();
  for (const p of [...(archive[key] || []), ...rows]) {
    if (!/^\d+$/.test(p.id) || !p.handle || seen.has(p.id)) continue;
    seen.set(p.id, p);
  }
  console.log(key, {
    loaded: ids.length,
    entries: rows.length,
    unique: seen.size,
    protected: [...seen.values()].filter(
      (t) => t.protected || t.quote?.protected,
    ).length,
  });
  return [...seen.values()];
}
const out = { likes: prepare("likes"), reposts: prepare("reposts") };
writeFileSync("data/activity.tmp", JSON.stringify(out), { mode: 0o600 });
renameSync("data/activity.tmp", "data/activity.json");

function mergeReposts() {
  const pages = [
    "reposts",
    "older",
    ...readdirSync("data")
      .filter((f) => /^early[0-9]*\.json$/.test(f))
      .map((f) => f.slice(0, -5)),
  ]
    .filter((k) => existsSync("data/" + k + ".json"))
    .map(get);
  const rows = pages
    .flatMap((p) => p.rows)
    .sort((a, b) =>
      a.entry.length === b.entry.length
        ? b.entry.localeCompare(a.entry)
        : b.entry.length - a.entry.length,
    );
  return { ids: [...new Set(pages.flatMap((p) => p.ids))], rows };
}
