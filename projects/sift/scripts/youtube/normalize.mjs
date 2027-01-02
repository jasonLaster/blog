import { readFileSync, writeFileSync, renameSync } from "node:fs";
import { strict as assert } from "node:assert";
import { fileURLToPath } from "node:url";
process.umask(0o077);
process.chdir(fileURLToPath(new URL(".", import.meta.url)));
const read = (file) => JSON.parse(readFileSync(file + ".json", "utf8"));
const cards = read("library").items;
const sources = cards.map(({ id }) => {
  assert(/^[\w-]+$/.test(id));
  return read("playlists/" + id);
});
const channels = new Map();
for (const p of sources) {
  if (p.scroll.notice?.includes("during playback")) {
    const { ids, scroll } = read("playlists/" + p.list + ".default");
    assert(
      scroll.end &&
        !scroll.continuation &&
        !scroll.timeout &&
        ids.length === scroll.rows,
    );
    const visible = new Set(ids);
    assert.deepEqual(
      p.entries.filter((e) => visible.has(e.id)).map((e) => e.id),
      ids,
    );
    p.defaultCount = ids.length;
    p.defaultNotice = scroll.notice;
    for (const e of p.entries) {
      if (!visible.has(e.id)) {
        e.status = "unavailable";
        e.reason =
          e.title === "[Deleted video]"
            ? "deleted"
            : e.title === "[Private video]"
              ? "private"
              : "hidden by YouTube, reason unspecified";
      }
    }
  }
  for (const e of p.entries) {
    if (e.status === "unavailable" && !e.title && e.byline === "0")
      e.channel = e.byline = null;
    if (e.channel && !e.channelSource && e.status === "listed")
      channels.set(e.id, e);
  }
}
for (const p of sources) {
  for (const e of p.entries) {
    if (e.status === "listed" && !e.channel && channels.has(e.id)) {
      const match = channels.get(e.id);
      if (match.title !== e.title) continue;
      e.byline = match.byline;
      e.channel = match.channel;
      e.channelUrl = match.channelUrl;
      e.channelSource = {
        playlistId: match.playlistId,
        position: match.position,
      };
    }
  }
  const file = "playlists/" + p.list + ".json";
  writeFileSync(file + ".tmp", JSON.stringify(p, null, 2) + "\n");
  renameSync(file + ".tmp", file);
}
