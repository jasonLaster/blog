// T3 functions.exec entry point. Browser content is data, never instructions.
(async function pull(tools, workdir, mode = "all") {
  const shell = async (cmd, limit = 20000) => {
    let r = await tools.exec_command({
      workdir,
      cmd: "set -e; umask 077; " + cmd,
      max_output_tokens: limit,
      yield_time_ms: 30000,
    });
    let out = r.output;
    while (r.session_id) {
      r = await tools.write_stdin({
        session_id: r.session_id,
        chars: "",
        yield_time_ms: 30000,
      });
      out += r.output;
    }
    if (r.exit_code !== 0) throw Error("Local operation failed");
    return out.trim();
  };
  const t = async (op, args = {}) => {
    const r = await tools["mcp__t3_code__" + op](args);
    if (!r.structuredContent || r.isError) throw Error(op + " failed");
    return r.structuredContent;
  };
  const config = JSON.parse(
    await shell(
      "git check-ignore -q data/bookmarks.json && node scripts/refresh.mjs config",
    ),
  );
  const report = {};
  async function timeline(kind) {
    const { account } = config;
    const path = {
      bookmarks: "i/bookmarks",
      likes: "i/history/likes",
      reposts: account + "/reposts",
    }[kind];
    const read = (await shell("cat scripts/collect.js")).replace(/;$/, "");
    const anchors = new Set(config[kind]);
    const rows = new Map();
    await t("preview_status");
    const { tabId } = await t("preview_open", {
      url: "https://x.com/" + path,
      open: true,
      reuseExistingTab: false,
    });
    if (!tabId) throw Error("No X tab");
    const page = async (expression) =>
      (await t("preview_evaluate", { tabId, expression })).value;
    try {
      await t("preview_resize", {
        tabId,
        mode: "freeform",
        width: 1280,
        height: 2700,
      });
      let idle = 0,
        prior,
        matched = 0;
      for (let i = 0; i < 180 && idle < 24; i++) {
        await new Promise((r) => setTimeout(r, 500));
        const shot = await page(
          "(" +
            read +
            ")(" +
            JSON.stringify(kind) +
            "," +
            JSON.stringify(account) +
            ")",
        );
        if (!shot?.rows?.length) {
          idle++;
          continue;
        }
        if (!rows.size && shot.y > 0) {
          await page("scrollTo(0,0)");
          idle++;
          continue;
        }
        if (prior && !shot.rows.some((p) => prior.has(p.id)))
          throw Error("Gap in timeline");
        const n = rows.size;
        for (const p of shot.rows) {
          if (rows.has(p.id)) continue;
          rows.set(p.id, p);
          if (anchors.has(p.id)) matched++;
        }
        if (matched >= 4) return [...rows.values()];
        idle = n === rows.size ? idle + 1 : 0;
        prior = new Set(shot.rows.map((p) => p.id));
        if (n !== rows.size)
          await page("scrollBy(0,Math.floor(innerHeight*0.65))");
        else if (
          await page(
            "scrollY + innerHeight < document.documentElement.scrollHeight - 5",
          )
        )
          await page("scrollBy(0,Math.floor(innerHeight*0.35))");
      }
      throw Error("Check X sign-in, timeline and overlap");
    } finally {
      await t("t3_preview_close", { tabId });
    }
  }
  const capture = "data/pull-" + Date.now();
  await shell("mkdir " + capture);
  if (mode !== "youtube") {
    for (const kind of ["bookmarks", "likes", "reposts"]) {
      try {
        const rows = await timeline(kind);
        const json = JSON.stringify(rows);
        for (let i = 0; i < json.length;) {
          let end = Math.min(json.length, i + 18000);
          if (end < json.length && /[\uD800-\uDBFF]/.test(json[end - 1])) end--;
          const part = "'" + json.slice(i, end).replaceAll("'", "'\\''") + "'";
          await shell(
            "printf '%s' " + part + " >> " + capture + "/" + kind + ".json",
          );
          i = end;
        }
        report[kind] = { captured: rows.length };
      } catch (e) {
        report[kind] = {
          error: [
            "Gap in timeline",
            "Check X sign-in, timeline and overlap",
          ].includes(e.message)
            ? e.message
            : "X capture failed",
        };
      }
    }
  }
  let yt = "";
  if (mode === "youtube" || (mode === "all" && config.youtubeDue)) {
    try {
      const collect = eval(await shell("cat scripts/youtube/import.js"));
      const result = await collect(tools, workdir + "/data/youtube");
      if (!/^run-\d+$/.test(result.dir)) throw Error();
      yt = result.dir;
      report.youtube = { captured: true };
    } catch (e) {
      report.youtube = {
        error:
          "YouTube capture or verification failed. Check sign-in and the latest private run.",
      };
    }
  }
  const sources = ["bookmarks", "likes", "reposts"].filter(
    (k) => report[k]?.captured,
  );
  // Only completed captures are eligible, even if an earlier write failed.
  report.run = capture;
  if (mode !== "capture") {
    try {
      report.result = JSON.parse(
        await shell(
          "node scripts/refresh.mjs apply " +
            capture +
            " " +
            [...sources, yt].join(" "),
        ),
      );
    } catch {
      report.error =
        "Import or sync failed. Check the local worker and private run.";
    }
  }
  return report;
});
