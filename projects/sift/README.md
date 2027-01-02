# Sift

[Browse public bookmarks](https://sift.jlast.io/) or [sign in to the full library](https://bookmarks-private.jlast.io/) with the Vercel account for jlasters-projects. The public Projects page links to the reader, which includes [Liked](https://sift.jlast.io/?view=likes) and [Retweeted](https://sift.jlast.io/?view=reposts). Protected posts and queue controls require sign-in. Both sites remain readable when the Mac is offline. Queue requests wait until it reconnects.

## Automatic imports

The T3 scheduled task **Sift · Import X activity and YouTube playlists** runs every six hours. It checks YouTube once a day and retries failed sources on the next run. It needs the Mac online with T3 running and its default browser signed in to both sites. It opens temporary visible tabs and closes them afterward. Keep the expected X handle without the @ in the private file `data/.x-account`. Use T3 Settings to pause the task or run it early. The schedule lives in T3 and needs to be recreated if moving to a new environment.

For a manual pull, run this in T3 `functions.exec` from the Sift directory on the worker Mac.

```js
const workdir = (await tools.exec_command({cmd:"pwd -P"})).output.trim();
const source = await tools.exec_command({workdir, cmd:"cat scripts/pull.js", max_output_tokens:18000});
if (source.exit_code !== 0) throw Error("Sift collector unavailable");
text(await eval(source.output)(tools, workdir));
```

- The collector checks the active X account and selected tab, scrolls with overlapping windows and stops after matching four IDs from the first 80 saved in that collection. It prepends unseen originals, retaining prior posts, briefs, and order. A missing overlap, expired session or malformed capture leaves that source untouched. If the gap exceeds the scroll limit, review the capture and run a full import.
- The collector verifies playlist counts, order, visibility of unavailable entries and repeated video IDs. It checks previous playlists and their owners before promotion. A missing playlist or video holds the YouTube update for review. Inspect the new `data/youtube/run-*/coverage.json` and compare it with the working library before accepting intentional removals. Playlists stay private.
- See the scheduled run report for capture errors. The local `data/pull-*/result.json` records additions or holds per completed source. A failed database upload leaves validated changes on disk for the worker to retry. The worker starts on demand, picks up new bookmarks, queues public ones for research, refreshes labels and publishes both filtered and private snapshots. New media can load from X until the next static build.
- `npm run test:refresh` checks incomplete captures, repeated pulls, protected posts, additions to playlists, duplicate entries and interrupted writes. Imports use the local SQLite writer lock and finish interrupted file replacements on the next sync.

## SQLite and sync

Run these commands from `projects/sift` with Node 26. This package has its own lockfile and deployments. Only source belongs in the blog Git repository. Its ignored `data/` holds private inputs, the worker state and credentials. Never add this directory to a deployment or commit a database dump.

The private Vercel project `bookmarks` owns the `sift-library` Turso integration. Its production credentials are `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN`. Use environment variables for the CLI or place just those two settings in `data/.turso.env` with mode 0600 for the local worker. The blog front end and public Sift deployment have no database credentials.

- `npm run sync` mirrors verified imports to SQLite. The running worker checks local files every minute and skips unchanged snapshots. The T3 schedule handles account access separately. For legacy raw activity exports, run `node scripts/activity.mjs`. Use `npm run labels` to regenerate labels manually.
- `npm run sync:check` downloads every row and checks its key, position, content and revision against the local library. `npm run test:db` uses synthetic data and in-memory SQLite.
- `npm run restore` downloads a verified copy into a new ignored `data/restore-*/data/` folder. It leaves the running collection alone. Restore covers the merged X records, complete research and source lists, labels, playlist metadata and ordered video entries. Preview image bytes, account capture files, credentials and queue state are local. Keep backups of those files. Use `node scripts/media.mjs` to recache available X media.
- Only one writer should change a library. SQLite receives changed rows in batches and applies them in one transaction. A conflicting revision aborts the update. If a capture removes rows, check the import and use `npm run sync -- --allow-removals` for intentional removals. This flag does not bypass revision or capture checks.

The SQLite views `x_posts`, `research`, `tweet_labels` and `youtube_entries` expose the collections for queries. IDs are text. The underlying X sort keys count back from the oldest entry so additions leave older keys stable. The `x_posts` view exposes one-based positions. A playlist entry is keyed by playlist and position to preserve repeated videos and unavailable entries. The original media URLs and quoted X posts are embedded in the post JSON. Search labels start with the brief topic and use explicit terms from the post, quote and headline. They are generated, not hand curated.

### YouTube

[Private playlist JSON](https://bookmarks-private.jlast.io/api/playlists) reads SQLite behind Vercel Authentication. It is excluded from the public reader. Visibility on YouTube never makes a playlist public in Sift.

The collector in `scripts/youtube/import.js` uses the signed-in T3 browser and takes an absolute path to the ignored `data/youtube` folder. It writes a fresh timestamped capture under that directory. It runs the adjacent normalization and verification scripts in that capture. Check `coverage.json` for gaps before promoting a capture. Retain the previous export until the next sync verifies. A valid import includes `index.json` and the corresponding `playlists/<id>.json` files, including unavailable positions. No video files are downloaded.

To capture YouTube alone without changing the live library, open a T3 thread in `projects/sift` and run this in `functions.exec`. Keep the preview tab visible so YouTube can render the full playlist grid. The collector closes its tab when it finishes.

```js
const setup = await tools.exec_command({
  cmd: "umask 077 && git check-ignore -q data/youtube/library.json && mkdir -p data/youtube && cd data/youtube && pwd -P",
});
if (setup.exit_code !== 0) throw Error("Check the Sift directory and Git ignore rules");
const source = await tools.exec_command({
  cmd: "cat scripts/youtube/import.js",
  max_output_tokens: 15000,
});
if (source.exit_code !== 0) throw Error("Cannot read the YouTube collector");
const collect = eval(source.output);
text(await collect(tools, setup.output.trim()));
```

## Using the library

Choose a collection on the left, or use the menu button on narrow screens. Search by name, handle, words, quoted phrase, post ID, or research text. Use **/** to focus search, **J** or **K** to move through results and **Esc** to leave reading view. All posts combines the available collections and removes duplicates by original post ID. Topic categories use keyword matches and can overlap.

Original posts shows the distinct sources of bookmarked quotes and linked X videos. Choose **View original** to follow the connection, then **Referenced by** to go back. Extra activity is imported separately from bookmarks. Its media previews use X's image hosts and may disappear. Videos play on X.

## Sources and limits

The December 31, 2026 import matched all 1,207 unique bookmark IDs in the order shown on X. X did not provide save timestamps. The source snapshot includes 1,206 public bookmarks and one protected bookmark. Visibility reflects X's protection flags at import. Scheduled imports add new posts. They do not reconcile removals, later visibility changes or deleted and inaccessible posts omitted by X.

The signed-in Likes timeline determines membership, including older entries where X omits the heart flag. The signed-in Reposts timeline and older dated X searches identify the original posts. The capture matched 10,653 Likes entries through the end of the displayed list. Repost collection covered the visible timeline and overlapping search windows back to June 2011, yielding 2,332 distinct originals. The original public lists contained 10,646 likes and 2,262 reposts after removing protected posts and quotes. X can omit entries from history or search, so completeness beyond what X returned is unknown. Source IDs, media, archive, activity exports and briefs are in the private data directory. The bookmark collector in scripts/collect.js depends on X's current page structure.

## Research

This Mac processes eligible bookmarks with the signed-in Codex CLI. By default it runs one job at a time. To run a parallel batch, set `SIFT_WORKERS` to an integer from 1 to 48 when launching the server. Each slot runs an independent research session. One queue reserves post IDs and publishes all results. New jobs use GPT-6 Luna at low effort and live search. The worker sends the public post, its quoted text and up to three cached previews to the model. Research and searches consume Codex usage. The signed-in view supports **Research next** for bookmarks and **Research this post** for other eligible posts. Additional briefs stay private. Protected posts and posts quoting them are excluded from automatic research. The protected bookmark has a separate general background brief based on public sources.

Haiku and Helium can research batches of public posts in their dedicated threads. Store a candidate source or search term in `data/leads/<post-id>.json` with a `model` field (`claude-haiku-5-5` or `gemini-helium-low`) and a short `hint` string (up to 800 characters). The worker reads these optional files at the start of each job. Luna receives the hint as unverified input and must perform its own live search. Only the contributing model name is recorded on the brief. Adding a lead does not initiate a job. Use **Research next** to retry a failed post with new information.

Each automatic brief must have recorded search activity, at least two source links, and valid source numbers for its findings. Check citations before relying on the results. When the direct evidence is insufficient, the queue makes one additional attempt covering the identifiable background. The brief must distinguish that background from proof of the original claim. Unresolved posts stay in **Needs review** while research continues on other bookmarks. Three consecutive technical failures pause research. A detected usage limit triggers a one-hour wait. Use the progress menu to pause after the current jobs. Pauses persist across restarts. Run `node scripts/test-queue.mjs` to test these controls with synthetic posts in a temporary directory.

Run `node scripts/verify-briefs.mjs` after publication to compare the public feed with the saved briefs, check source URLs and citation indices, and confirm every public bookmark has a brief. Add `--progress` during a batch to allow missing briefs. These checks do not verify the content of linked pages.

## Local operation

[Open Sift locally](http://127.0.0.1:4317/). If stopped, double-click **Open Sift.command**. Closing the browser leaves research running. Keep the Mac awake and connected to continue processing.

Use Node 26, npm and a signed-in Codex CLI. Run `npm ci` and `npm ci --prefix hosted` to reinstall dependencies. Run `npm start` in the foreground when stopped. Run `npm test` with Chrome installed against the running app. The server binds to loopback without sign-in. Keep this port off public networks. Keep data/ private and back it up to preserve the collection. To stop the server, pause research, wait for all active jobs to finish (the local status endpoint reports an empty `running` list), and stop the Node process listening on 127.0.0.1 port 4317.

## Release

The Mac publishes distinct snapshots to two separate private Vercel Blob stores. Local server credentials in data/.blob.env and data/.reader.env must remain private. The public snapshot includes only explicitly public bookmarks with public quotes. Its status also excludes private IDs. The public activity endpoint reads only a separately filtered, sanitized snapshot. It omits protected posts, posts with protected quotes, and account interaction flags. There are no public queue routes. The full store and commands are available only through the separate bookmarks project. Keep Vercel Authentication enabled on all deployments for that project, including its custom domain.

For code changes, run `node scripts/build-hosted.mjs` followed by `node scripts/test-audience.mjs`. Deploy hosted/ only to bookmarks on bookmarks-private.jlast.io. Deploy generated reader/ only to sift-public on sift.jlast.io. Run `vercel deploy --prod --yes --scope jlasters-projects` from each linked directory after verifying the project name. Never upload the workspace root. Verify signed-out access to the public feed, sign-in redirects for the private feed and activity, and the absence of protected IDs and media on the public site.

Run `node scripts/activity.mjs` after replacing local activity exports. It deduplicates the original posts. The worker detects activity changes automatically. Reload a private tab to refresh the lists. Run `node scripts/test-public.mjs` to verify the signed-out site on desktop and mobile. Rebuild both web apps after recaching static media. Routine imports do not require a deployment.
