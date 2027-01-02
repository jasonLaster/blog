import { readFileSync, existsSync } from "node:fs";
export function collection() {
  const posts = JSON.parse(readFileSync("data/bookmarks.json"));
  if (existsSync("data/linked.json")) {
    const source = JSON.parse(readFileSync("data/linked.json"));
    for (const post of posts) {
      if (!post.quote && post.text.includes("/status/" + source.id)) {
        post.quote = source;
        post.linked = true;
      }
    }
  }
  return posts;
}
