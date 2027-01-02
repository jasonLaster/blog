// Run from T3 functions.exec. See README.md. Creates a fresh private directory, never overwrites a capture.
(async function importPlaylists(tools, base, checkOnly = false) {
  function cards() {
    const rows = Array.from(
      document.querySelectorAll("ytd-rich-item-renderer"),
    ).filter((a) => a.getClientRects().length);
    return {
      url: location.origin + location.pathname,
      filter: [
        ...document.querySelectorAll("button[role=tab][aria-selected=true]"),
      ].map((b) => b.innerText),
      more: !!document.querySelector("ytd-continuation-item-renderer"),
      end:
        Math.ceil(scrollY + innerHeight) >=
        document.documentElement.scrollHeight - 1,
      items: rows.map((a, i) => {
        const link = a.querySelector("a[href*='/playlist?list=']"),
          lines = a.innerText.split("\n");
        return {
          position: i + 1,
          id: link && new URL(link.href).searchParams.get("list"),
          title: a.querySelector("h3")?.innerText,
          url: link?.href,
          visibility:
            lines.find((s) => /^(Public|Unlisted|Private)$/.test(s)) ?? null,
          count:
            Number(
              lines[0].match(/^([\d,]+) videos?$/)?.[1].replaceAll(",", ""),
            ) || null,
          cardText: lines,
        };
      }),
    };
  }
  async function ready() {
    for (let i = 0; i < 30; i++) {
      if (
        document.querySelector(
          document.querySelector(
            "ytd-playlist-video-list-renderer ytd-playlist-video-renderer",
          )
            ? "ytd-playlist-video-list-renderer ytd-playlist-video-renderer"
            : document.querySelector(
                  "ytd-rich-grid-renderer ytm-shorts-lockup-view-model",
                )
              ? "ytd-rich-grid-renderer ytm-shorts-lockup-view-model"
              : "yt-item-section-renderer yt-lockup-view-model",
        ) &&
        document.querySelector(
          "ytd-playlist-header-renderer,yt-page-header-renderer,ytm-shorts-lockup-view-model",
        )
      ) {
        await new Promise((r) => setTimeout(r, 430));
        return {
          hidden: /unavailable videos? (are|is) hidden/i.test(
            document.body.innerText,
          ),
          notice: document.body.innerText
            .split("\n")
            .filter((s) => /^(?:\d+ )?unavailable videos?/i.test(s)),
          count: document.querySelectorAll(
            document.querySelector(
              "ytd-playlist-video-list-renderer ytd-playlist-video-renderer",
            )
              ? "ytd-playlist-video-list-renderer ytd-playlist-video-renderer"
              : document.querySelector(
                    "ytd-rich-grid-renderer ytm-shorts-lockup-view-model",
                  )
                ? "ytd-rich-grid-renderer ytm-shorts-lockup-view-model"
                : "yt-item-section-renderer yt-lockup-view-model",
          ).length,
        };
      }
      await new Promise((r) => setTimeout(r, 350));
    }
    return { failed: true, initial: document.body.innerText.slice(0, 100) };
  }
  async function scrollList() {
    const selector = document.querySelector(
      "ytd-playlist-video-list-renderer ytd-playlist-video-renderer",
    )
      ? "ytd-playlist-video-list-renderer ytd-playlist-video-renderer"
      : document.querySelector(
            "ytd-rich-grid-renderer ytm-shorts-lockup-view-model",
          )
        ? "ytd-rich-grid-renderer ytm-shorts-lockup-view-model"
        : "yt-item-section-renderer yt-lockup-view-model";
    const state = () => {
      const rows = [...document.querySelectorAll(selector)],
        root = rows[0]?.closest(
          "yt-item-section-renderer,ytd-playlist-video-list-renderer,ytd-rich-grid-renderer",
        );
      return {
        rows: rows.length,
        continuation: [
          ...root.querySelectorAll(
            "yt-continuation-item-view-model,ytd-continuation-item-renderer",
          ),
        ].some((e) => e.getClientRects().length),
        end:
          Math.ceil(scrollY + innerHeight) >=
          document.documentElement.scrollHeight - 2,
        types: [
          ...new Set(
            [...(root?.querySelectorAll("#contents > *") ?? [])].map(
              (el) => el.firstElementChild?.tagName,
            ),
          ),
        ],
        notice:
          document.body.innerText
            .split("\n")
            .filter((s) => /^(?:\d+ )?unavailable videos?/i.test(s))[0] ?? null,
      };
    };
    let seen = [],
      stable = 0;
    for (let i = 0; i < 36; i++) {
      const a = state();
      if (seen.at(-1) !== a.rows) seen.push(a.rows);
      if (a.rows && a.end && !a.continuation) {
        if (++stable > 2) return { ...a, seen };
      } else stable = 0;
      scrollTo(0, document.documentElement.scrollHeight);
      await new Promise((r) => setTimeout(r, 400));
    }
    return { ...state(), seen, timeout: true };
  }
  function rows(start, size) {
    const list = new URL(location.href).searchParams.get("list");
    const header = [
      ...document.querySelectorAll(
        "yt-page-header-renderer,ytd-playlist-header-renderer",
      ),
    ].find((h) => h.offsetWidth);
    const channelLink =
      "a[href^='/@'],a[href^='/channel/'],a[href^='/user/'],a[href^='/c/']";
    const owner = header?.querySelector(channelLink);
    const all = [
      ...document.querySelectorAll(
        document.querySelector(
          "ytd-playlist-video-list-renderer ytd-playlist-video-renderer",
        )
          ? "ytd-playlist-video-list-renderer ytd-playlist-video-renderer"
          : document.querySelector(
                "ytd-rich-grid-renderer ytm-shorts-lockup-view-model",
              )
            ? "ytd-rich-grid-renderer ytm-shorts-lockup-view-model"
            : "yt-item-section-renderer yt-lockup-view-model",
      ),
    ];
    return {
      list,
      total: all.length,
      header: header?.innerText,
      owner: owner?.innerText,
      ownerUrl: owner?.href,
      entries: all.slice(start, start + size).map((row, i) => {
        const link = row.querySelector(
          "h3 a[href*='watch?'],a[href*='/watch?'],a[href^='/shorts/']",
        );
        const u = link && new URL(link.href),
          q = u?.searchParams;
        const id =
          q?.get("v") || u?.pathname.match(/^\/shorts\/([\w-]+)/)?.[1] || null;
        const title =
          row.querySelector("h3,#video-title")?.innerText.trim() || null;
        const byline =
          row
            .querySelector(
              "yt-content-metadata-view-model > div:first-child,#channel-name",
            )
            ?.innerText.trim()
            .replace(/^0$/, "") || null;
        const ch = row.querySelector(channelLink);
        const visibility =
          [
            ...row.querySelectorAll(
              "yt-badge-view-model,ytd-badge-supported-renderer",
            ),
          ]
            .map((e) => e.innerText.trim())
            .find((s) => /^(Private|Unlisted|Public)$/i.test(s)) || null;
        const missing =
          !title ||
          /^\[?(?:Deleted video|Private video|Unavailable video|Video unavailable)\]?$/i.test(
            title,
          );
        return {
          position: start + i + 1,
          index: Number(q?.get("index")) || null,
          playlistId: q?.get("list") || list,
          id,
          title,
          url: id ? "https://www.youtube.com/watch?v=" + id : null,
          channel: ch?.innerText.trim() || byline?.split("\n")[0] || null,
          channelUrl: ch?.href || null,
          byline,
          visibility:
            visibility ||
            (/^(\[)?Private video\]?$/i.test(title) ? "Private" : null),
          status: missing ? "unavailable" : "listed",
        };
      }),
    };
  }
  function menu() {
    let b = [
      ...document.querySelectorAll(
        'yt-page-header-renderer button[aria-label="More actions"],ytd-playlist-header-renderer button[aria-label="Action menu"]',
      ),
    ].find((a) => a.offsetWidth);
    if (!b) return false;
    b.click();
    return true;
  }
  function reveal() {
    let el = [
      ...document.querySelectorAll('tp-yt-paper-item,a[role="menuitem"]'),
    ].find(
      (a) =>
        a.offsetWidth &&
        a.innerText.trim() === "Show unavailable videos" &&
        a.closest("a")?.pathname === "/playlist",
    );
    if (!el) return false;
    el.click();
    return true;
  }
  const url = "https://www.youtube.com/feed/playlists";
  const dir = "run-" + Date.now();
  const shell = async (cmd) => {
    const r = await tools.exec_command({
      cmd: "set -e; umask 077; " + cmd,
      workdir: base,
    });
    if (r.exit_code !== 0) throw Error(r.output.slice(0, 250));
    return r.output;
  };
  if (!checkOnly)
    await shell(
      "git check-ignore -q ./library.json && mkdir " +
        dir +
        " && mkdir " +
        dir +
        "/playlists && cp ../../scripts/youtube/normalize.mjs ../../scripts/youtube/verify.mjs " +
        dir +
        "/",
    );
  const saved = {};
  async function save(name, data) {
    if (!/^(playlists\/)?[\w.-]+$/.test(name)) throw Error("Invalid name");
    if (checkOnly) {
      saved[name] = data;
      return;
    }
    // JSON always escapes newlines in text fields.
    const json = JSON.stringify(data, null, 2) + "\n";
    for (let start = 0; start < json.length; ) {
      let end = Math.min(json.length, start + 24000);
      if (end < json.length && /[\uD800-\uDBFF]/.test(json[end - 1])) end--;
      const arg = "'" + json.slice(start, end).replaceAll("'", "'\\''") + "'";
      await shell("printf '%s' " + arg + " >> " + dir + "/" + name + ".json");
      start = end;
    }
  }
  async function t(name, args = {}) {
    const r = await tools["mcp__t3_code__" + name](args);
    if (!r.structuredContent || r.isError)
      throw Error(name + " failed: " + r.content[0]?.text?.slice(0, 120));
    return r.structuredContent;
  }
  await t("preview_status");
  const { tabId } = await t("preview_open", {
    url,
    reuseExistingTab: false,
    // YouTube can leave the playlist grid unrendered in a background tab.
    open: true,
  });
  if (!tabId) throw Error("No tab");
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const page = async (fn, ...args) =>
    (
      await t("preview_evaluate", {
        tabId,
        expression: "(" + fn.toString() + ")(..." + JSON.stringify(args) + ")",
      })
    ).value;
  const go = async (url) =>
    t("preview_navigate", { tabId, url, readiness: "domContentLoaded" });
  async function scan(filter = "") {
    let last = "",
      stable = 0;
    for (let i = 0; i < 65; i++) {
      await page(() => {
        scrollTo(0, document.documentElement.scrollHeight);
        return true;
      });
      await wait(420);
      const data = await page(cards);
      if (
        data.url === url &&
        data.filter.join("") === filter &&
        data.end &&
        !data.more &&
        data.items.length &&
        last === JSON.stringify(data)
      ) {
        if (++stable >= 2) return data;
      } else stable = 0;
      last = JSON.stringify(data);
    }
    throw Error("Library or filter did not settle. Check sign-in and filters.");
  }
  async function chip(name, result = name) {
    const tree = (await t("preview_snapshot", { tabId })).accessibilityTree;
    const ref = tree
      .split("\n")
      .find((l) => l.includes('tab "' + name + '"'))
      ?.match(/ref=([^\]]+)/)?.[1];
    if (!ref) throw Error("Missing tab " + name);
    await t("preview_act", {
      tabId,
      action: "click",
      locator: "aria-ref=" + ref,
    });
    return scan(result);
  }
  async function loadList(card) {
    if (
      !/^[\w-]+$/.test(card.id) ||
      card.url !== "https://www.youtube.com/playlist?list=" + card.id
    )
      throw Error("Unexpected playlist link");
    await go(card.url);
    let state = await page(ready);
    if (!state.count) state = await page(ready);
    if (!state.count)
      throw Error("No rows at library position " + card.position);
    let scroll = await page(scrollList);
    if (scroll.timeout) throw Error("List not fully loaded");
    if (state.hidden) {
      const ids = [];
      for (let i = 0; i < scroll.rows; i += 60)
        ids.push(...(await page(rows, i, 60)).entries.map((e) => e.id));
      await save("playlists/" + card.id + ".default", { scroll, ids });
      await page(() => {
        scrollTo(0, 0);
        return true;
      });
      await wait(550);
      if (!(await page(menu))) throw Error("Missing playlist menu");
      await wait(600);
      if (!(await page(reveal))) throw Error("Missing show unavailable option");
      let shown = false;
      for (let n = 0; n < 35; n++) {
        await wait(320);
        if (
          await page(() =>
            /unavailable videos? will be hidden during playback/i.test(
              document.body.innerText,
            ),
          )
        ) {
          shown = true;
          break;
        }
      }
      if (!shown) throw Error("Hidden items not shown");
      scroll = await page(scrollList);
    }
    if (scroll.timeout || scroll.rows !== card.count)
      throw Error("Check count at library position " + card.position);
    const entries = [];
    let info;
    for (let i = 0; i < scroll.rows; i += 60) {
      const { entries: chunk, ...data } = await page(rows, i, 60);
      if (data.list !== card.id || data.total !== scroll.rows)
        throw Error("Playlist changed");
      info = data;
      entries.push(...chunk);
    }
    await save("playlists/" + card.id, {
      capturedAt: new Date().toISOString(),
      card,
      scroll,
      ...info,
      entries,
    });
  }
  try {
    const library = await scan();
    await save("library", library);
    await save("owned", await chip("Owned"));
    await chip("Owned", "");
    const music = await chip("Music");
    const playlists = await chip("Playlists");
    await save("filters", { music, playlists });
    for (const card of library.items) await loadList(card);
    await go(url);
    await save("recheck", await scan());
    if (checkOnly) return saved;
    return {
      dir,
      summary: await shell(
        "cd " + dir + " && node normalize.mjs && node verify.mjs",
      ),
    };
  } finally {
    await t("t3_preview_close", { tabId });
  }
});
