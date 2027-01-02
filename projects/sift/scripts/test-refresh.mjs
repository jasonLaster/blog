import { strict as assert } from "node:assert";
import {
  mkdirSync,
  mkdtempSync,
  rmSync,
  readFileSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { merge, prepare, youtubeChanges } from "./refresh.mjs";
import { withWriter, install } from "./writer.mjs";
import { visible } from "./audience.mjs";
const tmp = mkdtempSync(join(tmpdir(), "sift-refresh-"));
const start = process.cwd();
try {
  process.chdir(tmp);
  const save = (k, v) => writeFileSync(k + ".json", JSON.stringify(v));
  const read = (k) => JSON.parse(readFileSync(k + ".json"));
  const post = (id) => ({
    id: String(id),
    protected: false,
    text: "video",
    handle: "user",
    media: [],
  });
  const old = [4, 3, 2, 1].map(post);
  const secret = { ...post(5), protected: true };
  const quote = { ...post(6), quote: secret };
  const head = [post(7), quote, secret, ...old];
  assert.deepEqual(merge(old, head), head);
  assert.deepEqual(merge(head, head), head);
  assert.deepEqual(merge(head, old), head);
  assert.throws(() => merge(old, head.slice(0, 5)), /Incomplete/);
  assert.throws(() => merge(old, [...old, old[0]]), /Duplicate/);
  assert.throws(() =>
    merge(old, [{ ...post(5), protected: undefined }, ...old]),
  );
  assert.throws(() =>
    merge(old, [{ ...post(5), avatar: "file:///etc/passwd" }, ...old]),
  );
  mkdirSync("data/youtube/playlists", { recursive: true });
  mkdirSync("data/youtube/run-1/playlists", { recursive: true });
  mkdirSync("data/pull-1");
  save("data/bookmarks", old);
  save("data/activity", { likes: old, reposts: old });
  save("data/labels", {});
  save("data/pull-1/bookmarks", head);
  save("data/pull-1/likes", head.slice(0, 3));
  save("data/pull-1/reposts", head);
  const run = "data/youtube/run-1";
  const card = (id, count) => ({
    id,
    count,
    file: "playlists/" + id + ".json",
    kind: "created",
    ownerUrl: "user",
  });
  const manifest = (playlists, total) => ({
    playlists,
    counts: {
      playlists: playlists.length,
      total,
      expected: total,
      listsWithGaps: 0,
    },
  });
  const list = (list, ids) => ({
    list,
    entries: ids.map((id, i) => ({
      position: i + 1,
      playlistId: list,
      id: id.repeat(11),
    })),
  });
  save("data/youtube/index", manifest([card("one", 2)], 2));
  save("data/youtube/playlists/one", list("one", ["a", "a"]));
  save(run + "/index", manifest([card("one", 3), card("two", 1)], 4));
  for (const file of [
    "membership",
    "coverage",
    "library",
    "recheck",
    "filters",
    "owned",
  ])
    save(run + "/" + file, {});
  save(run + "/playlists/two", list("two", ["z"]));
  save(run + "/playlists/one", list("one", ["a", "b", "b"]));
  assert.throws(() => youtubeChanges(run), /removed/);
  save(run + "/playlists/one", list("one", ["b", "a", "a"]));
  const sources = ["likes", "reposts", "bookmarks", "run-1"];
  const { files, result } = prepare("data/pull-1", sources);
  assert.deepEqual(result, {
    likes: "held for review",
    reposts: 3,
    bookmarks: 3,
    youtube: "updated",
  });
  await withWriter(() => install(files));
  assert.equal(read("data/youtube/index").playlists.length, 2);
  assert.deepEqual(read("data/activity").likes, old);
  assert.deepEqual(read("data/bookmarks").filter(visible), [post(7), ...old]);
  assert.deepEqual(Object.keys(read("data/labels")), ["1", "2", "3", "4", "7"]);
  assert.equal(prepare("data/pull-1", sources).files.size, 1); // timestamp only
  writeFileSync("data/resume.json.next", "true");
  save("data/.pending", ["data/resume.json"]);
  await withWriter(() => assert.equal(read("data/resume"), true));
  console.log(
    "Refresh overlap, idempotence, privacy, partial captures, playlist order and recovery passed",
  );
} finally {
  process.chdir(start);
  rmSync(tmp, { recursive: true, force: true });
}
