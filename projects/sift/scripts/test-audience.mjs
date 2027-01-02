import { strict as assert } from "node:assert";
import { createHash } from "node:crypto";
import { readdirSync, existsSync } from "node:fs";
import { visible, publicView, publicActivity } from "./audience.mjs";
import { collection } from "./collection.mjs";
const privatePost = {
  id: "hidden",
  protected: true,
  brief: { title: "secret" },
};
const sample = { id: "open", protected: false };
assert(!visible({ ...sample, quote: privatePost }));
assert(!visible({ id: "unknown" }));
assert(!visible({ ...sample, quote: { id: "unknown" } }));
const status = {
  active: "hidden",
  priority: ["hidden"],
  failed: ["hidden"],
  paused: false,
};
const output = publicView({
  posts: [sample, privatePost],
  extraBriefs: { hidden: {} },
  status,
});
assert.deepEqual(output.posts, [sample]);
assert(!JSON.stringify(output).includes("hidden"));
assert.equal(output.status.ready, 0);
if (existsSync("reader/public/media")) {
  const posts = collection().filter(visible);
  const referenced = new Set();
  for (const post of posts.flatMap((p) => [p, p.quote].filter(Boolean))) {
    for (const url of [post.avatar, ...post.media.map((m) => m.url)].filter(
      Boolean,
    )) {
      const key = createHash("sha256").update(url).digest("hex").slice(0, 24);
      if (existsSync("data/media/" + key)) referenced.add(key);
    }
  }
  const files = new Set(
    readdirSync("reader/public/media").map((name) => name.split(".")[0]),
  );
  assert.deepEqual(files, referenced);
  assert.deepEqual(readdirSync("reader/api").sort(), [
    "activity.js",
    "feed.js",
    "status.js",
  ]);
  console.log("Public media matches all", posts.length, "public bookmarks");
}
const example = {
  ...sample,
  media: [],
  text: "sample",
  handle: "example",
  liked: true,
  bookmarked: true,
};
const secret = { ...example, handle: "private", protected: true, id: "hidden" };
const out = publicActivity({
  likes: [example, secret],
  reposts: [{ ...example, quote: secret }],
});
assert.equal(out.likes.length, 1);
assert.equal(out.reposts.length, 0);
assert(!("liked" in out.likes[0]));
assert(!("bookmarked" in out.likes[0]));
