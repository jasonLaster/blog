(() => {
  if (
    !document
      .querySelector("[role=tab][aria-selected=true]")
      ?.innerText.includes("Bookmarks")
  )
    throw Error("Open Bookmarks");
  const read = (a) => {
    for (
      let f = a[Object.keys(a).find((k) => k.startsWith("__reactFiber"))];
      f;
      f = f.return
    )
      if (f.memoizedProps?.tweet?.id_str) return f.memoizedProps.tweet;
  };
  function post(t, quote = false) {
    const n = t.note_tweet,
      links = n?.entity_set?.urls || t.entities?.urls || [],
      u = t.user || {},
      article = t.article;
    let body = n?.text || t.full_text || t.text || "";
    for (let l of links) body = body.replace(l.url, l.expanded_url);
    let media = (t.extended_entities?.media || []).map((m) => {
      body = body.replace(m.url, "");
      return { type: m.type, url: m.media_url_https, alt: m.ext_alt_text };
    });
    return {
      id: t.id_str,
      name: u.name,
      handle: u.screen_name,
      verified: !!(u.verified || u.is_blue_verified),
      avatar: u.profile_image_url_https?.replace("_normal.", "_bigger."),
      protected: !!u.protected,
      date: t.created_at,
      text: body.trim(),
      media,
      article: article && {
        title: article.title,
        preview: article.preview_text,
      },
      card: t.card?.binding_values?.title?.string_value,
      quote:
        !quote && t.quoted_status ? post(t.quoted_status, true) : undefined,
      replies: t.reply_count,
      likes: t.favorite_count,
      reposts: t.retweet_count,
      views: t.views?.count,
    };
  }
  let map = new Map(),
    s = (window.bookmarkExport = {
      rows: [],
      idle: 0,
      miss: 0,
      skips: 0,
      done: false,
    });
  function tick() {
    if (
      s.stop ||
      !document
        .querySelector("[role=tab][aria-selected=true]")
        ?.innerText.includes("Bookmarks")
    )
      return;
    let before = map.size,
      y = scrollY;
    for (let a of document.querySelectorAll("article[data-testid=tweet]")) {
      let t = read(a);
      if (!t) {
        s.miss++;
        continue;
      }
      if (!t.bookmarked) {
        s.skips++;
        continue;
      }
      if (!map.has(t.id_str)) {
        let p = post(t);
        map.set(p.id, p);
        s.rows.push(p);
      }
    }
    scrollBy(0, Math.round(innerHeight * 1.25));
    s.idle = before === map.size && scrollY === y ? s.idle + 1 : 0;
    if (s.idle > 32) {
      s.done = true;
      return;
    }
    setTimeout(tick, 320);
  }
  s.resume = () => {
    s.idle = 0;
    s.done = false;
    tick();
  };
  tick();
  return [s.rows.length, s.rows[0]?.text.slice(-350)];
})();
