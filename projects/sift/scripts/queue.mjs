import { existsSync, readFileSync, writeFileSync, renameSync } from "node:fs";
import { visible } from "./audience.mjs";
import { InsufficientEvidenceError, research } from "./provider.mjs";
const get = (path, fallback) =>
  existsSync(path) ? JSON.parse(readFileSync(path)) : fallback;
function save(path, value) {
  writeFileSync(path + ".tmp", JSON.stringify(value, null, 2), { mode: 0o600 });
  renameSync(path + ".tmp", path);
}
export function startQueue(
  posts,
  { researchPost = research, schedule = setInterval, concurrency = 1 } = {},
) {
  const file = "data/queue.json";
  let state = get(file, {
    paused: false,
    priority: [],
    failed: {},
    until: 0,
    errors: 0,
  });
  const running = new Set();
  state.context ??= {};
  if (!Number.isInteger(concurrency) || concurrency < 1 || concurrency > 48)
    throw new Error("Invalid worker count");
  for (let p of posts) p.brief = get("data/briefs/" + p.id + ".json", null);
  const eligible = (p) =>
    visible(p) && !running.has(p.id) && !p.brief && !state.failed[p.id];
  // Only bookmarks enter the automatic queue. Resolve a related post from
  // the local snapshot when an authenticated reader explicitly prioritizes it.
  const extras = get("data/extra-briefs.json", {});
  function lookup(id) {
    if (!/^\d{1,21}$/.test(id) || extras[id]) return;
    const saved = posts.find((p) => p.id === id);
    if (saved) return saved;
    const quote = posts.find((p) => p.quote?.id === id)?.quote;
    if (quote) return quote;
    const { likes, reposts } = get("data/activity.json", {
      likes: [],
      reposts: [],
    });
    for (const list of [likes, reposts]) {
      for (const p of list) {
        if (p.id === id) return p;
        if (p.quote?.id === id) return p.quote;
      }
    }
  }
  function change(action, id) {
    if (action === "pause") state.paused = true;
    else if (action === "resume") {
      state.paused = false;
      state.until = 0;
      state.errors = 0;
    } else if (action === "next" && visible(lookup(id)) && !running.has(id)) {
      if (state.failed[id] === "Insufficient verifiable evidence")
        state.context[id] = true;
      delete state.failed[id];
      state.priority = [id, ...state.priority.filter((i) => i !== id)];
    }
    save(file, state);
  }
  const status = () => ({
    active: running.values().next().value ?? null,
    running: [...running],
    paused: state.paused,
    until: state.until,
    priority: state.priority,
    failed: Object.keys(state.failed),
    extras: Object.keys(extras).length,
    ready: posts.filter((p) => p.brief).length,
  });
  function run() {
    const jobs = [];
    while (
      !state.paused &&
      running.size < concurrency &&
      state.until <= Date.now()
    ) {
      const post = take();
      if (!post) break;
      jobs.push(processPost(post));
    }
    return Promise.all(jobs);
  }
  function take() {
    let post;
    while (!eligible(post) && state.priority.length) {
      const id = state.priority.shift();
      post = lookup(id);
    }
    if (!eligible(post)) post = posts.find(eligible);
    return post;
  }
  async function processPost(post) {
    const active = post.id;
    running.add(active);
    try {
      const brief = await researchPost(post, {
        context: !!state.context[active],
      });
      if (posts.includes(post)) {
        save("data/briefs/" + active + ".json", brief);
        post.brief = brief;
      } else {
        const { searches, ...rest } = brief;
        extras[active] = rest;
        save("data/extra-briefs.json", extras);
      }
      state.errors = 0;
      delete state.context[active];
      console.log(new Date(), active, "ready", brief.searches.length);
    } catch (e) {
      console.error(new Date(), active, e.message);
      if (/limit|quota|too many requests|429/i.test(e.message)) {
        state.until = Date.now() + 3600000;
        state.priority.unshift(active);
      } else if (
        e instanceof InsufficientEvidenceError &&
        !state.context[active] &&
        posts.includes(post)
      ) {
        // Give the subject a single, explicitly contextual research pass.
        state.context[active] = true;
        state.priority.push(active);
        state.errors = 0;
      } else {
        state.failed[active] = e.message;
        // The provider ran successfully but could not substantiate this post.
        // Leave it for review without stopping unrelated research.
        if (e instanceof InsufficientEvidenceError) state.errors = 0;
        else if (++state.errors >= 3) state.paused = true;
      }
    } finally {
      running.delete(active);
      save(file, state);
    }
  }
  schedule(run, 1500);
  return { change, status, extras };
}
