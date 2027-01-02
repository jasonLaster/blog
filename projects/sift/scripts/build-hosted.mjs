import { collection } from "./collection.mjs";
import {
  mkdirSync,
  readFileSync,
  writeFileSync,
  copyFileSync,
  rmSync,
  existsSync,
} from "node:fs";
import { createHash } from "node:crypto";
import { ext } from "./image-format.mjs";
import { visible } from "./audience.mjs";
const archive = collection();
for (const folder of ["hosted", "reader"]) {
  const isPublic = folder === "reader";
  const output = folder + "/public/";
  rmSync(output, { force: true, recursive: true });
  mkdirSync(output + "media", { recursive: true });
  if (isPublic) {
    rmSync("reader/api", { force: true, recursive: true });
    mkdirSync("reader/api");
    for (const path of [".vercelignore", "package.json", "package-lock.json"])
      copyFileSync("hosted/" + path, "reader/" + path);
    for (const path of ["api/feed.js", "api/status.js", "api/activity.js"]) {
      const source = readFileSync("hosted/" + path, "utf8").replace(
        'get("',
        'get("public/',
      );
      writeFileSync("reader/" + path, source);
    }
    const { rewrites, ...config } = JSON.parse(
      readFileSync("hosted/vercel.json"),
    );
    writeFileSync("reader/vercel.json", JSON.stringify(config, null, 2));
  }
  for (const name of ["index.html", "style.css", "app.js"])
    copyFileSync("public/" + name, output + name);
  for (const [source, name] of [
    ["lucide/dist/umd/lucide.min.js", "icons.js"],
    [
      "@fontsource-variable/inter/files/inter-latin-wght-normal.woff2",
      "inter.woff2",
    ],
    [
      "@fontsource-variable/source-serif-4/files/source-serif-4-latin-wght-normal.woff2",
      "serif.woff2",
    ],
  ])
    copyFileSync("node_modules/" + source, output + name);
  const posts = isPublic ? archive.filter(visible) : archive;
  const urls = new Set(
    posts
      .flatMap((p) => [p, p.quote].filter(Boolean))
      .flatMap((p) => [p.avatar, ...p.media.map((m) => m.url)])
      .filter(Boolean),
  );
  for (const url of urls) {
    const key = createHash("sha256").update(url).digest("hex").slice(0, 24);
    const path = "data/media/" + key;
    if (existsSync(path))
      copyFileSync(path, output + "media/" + key + ext(key));
  }
  console.log(folder, posts.length, "bookmarks");
}
