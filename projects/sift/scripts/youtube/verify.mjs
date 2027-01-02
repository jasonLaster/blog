import { readFileSync, writeFileSync, renameSync } from "node:fs";
import { strict as assert } from "node:assert";
import { fileURLToPath } from "node:url";
process.umask(0o077);
process.chdir(fileURLToPath(new URL(".", import.meta.url)));
const read = (file) => JSON.parse(readFileSync(file + ".json", "utf8"));
const write = (file, x) => {
  writeFileSync(file + ".tmp", JSON.stringify(x, null, 2) + "\n");
  renameSync(file + ".tmp", file + ".json");
};
const lib = read("library"),
  owned = read("owned"),
  filters = read("filters"),
  repeat = read("recheck");
const ids = lib.items.map((c) => c.id);
assert.equal(new Set(ids).size, ids.length);
for (const scan of [lib, owned, filters.playlists, filters.music, repeat]) {
  assert(scan.end && !scan.more);
  assert(scan.items.every((c) => ids.includes(c.id)));
}
assert.deepEqual(lib.items, repeat.items);
assert.deepEqual(owned.filter, ["Owned"]);
assert.deepEqual(filters.playlists.filter, ["Playlists"]);
assert.deepEqual(filters.music.filter, ["Music"]);
assert(!lib.filter.length && !repeat.filter.length);
const playlists = [],
  membership = new Map(),
  unavailable = [],
  gaps = [];
let total = 0,
  listed = 0,
  expected = 0;
for (const card of lib.items) {
  assert(/^[\w-]+$/.test(card.id) && card.title && card.count !== null);
  const src = "playlists/" + card.id;
  const p = read(src);
  assert.deepEqual(card, p.card);
  assert.equal(p.list, card.id);
  assert(p.scroll.end && !p.scroll.continuation && !p.scroll.timeout);
  assert.equal(p.entries.length, p.total);
  assert.equal(p.entries.length, p.scroll.rows);
  const owner = owned.items.some((c) => c.id === card.id);
  const kind = ["LL", "YS", "WL"].includes(card.id)
    ? "system"
    : owner
      ? "created"
      : "saved";
  const issues = [];
  expected += card.count;
  if (card.count !== p.total)
    issues.push({ type: "count", expected: card.count, captured: p.total });
  for (const [i, e] of p.entries.entries()) {
    assert.equal(e.position, i + 1);
    assert.equal(e.playlistId, p.list);
    if (e.index !== null && e.index !== e.position)
      issues.push({ type: "index", position: e.position, index: e.index });
    if (e.id) {
      assert(/^[a-zA-Z0-9_-]{11}$/.test(e.id));
      assert.equal(e.url, "https://www.youtube.com/watch?v=" + e.id);
      if (!membership.has(e.id)) membership.set(e.id, []);
      membership.get(e.id).push({ playlistId: p.list, position: e.position });
    } else issues.push({ type: "missing ID", position: e.position });
    if (e.status === "unavailable") unavailable.push(e);
    else {
      assert(e.status === "listed" && e.title);
      if (!e.channel || e.channel === "0")
        issues.push({ type: "missing channel", position: e.position });
      listed++;
    }
    total++;
  }
  if (issues.length) gaps.push({ playlistId: card.id, issues });
  playlists.push({
    ...card,
    owner: p.owner?.replace(/^by /, "") || null,
    ownerUrl: p.ownerUrl ?? null,
    ownedFilter: owner,
    kind,
    file: src + ".json",
    captured: p.total,
    unavailable: p.entries.filter((e) => e.status === "unavailable").length,
    issues,
  });
}
const counts = {
  playlists: ids.length,
  ownedFilter: owned.items.length,
  created: playlists.filter((p) => p.kind === "created").length,
  system: playlists.filter((p) => p.kind === "system").length,
  saved: playlists.filter((p) => p.kind === "saved").length,
  expected,
  total,
  listed,
  unavailable: unavailable.length,
  uniqueIds: membership.size,
  sharedAcrossPlaylists: [...membership.values()].filter(
    (a) => new Set(a.map((e) => e.playlistId)).size > 1,
  ).length,
  listsWithGaps: gaps.length,
};
write("membership", Object.fromEntries(membership));
write("coverage", { counts, gaps, unavailable });
write("index", { source: lib.url, counts, playlists });
console.log(counts, gaps);
if (gaps.length) process.exitCode = 1;
