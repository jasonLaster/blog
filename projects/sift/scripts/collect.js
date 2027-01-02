// Evaluated on the signed-in timeline. Only return fields used by Sift.
(function collect(kind, account) {
  const selected = document
    .querySelector("[role=tab][aria-selected=true]")
    ?.innerText.trim();
  const profile = document.querySelector(
    "[data-testid=AppTabBar_Profile_Link]",
  )?.pathname;
  if (
    location.origin !== "https://x.com" ||
    profile !== "/" + account ||
    selected !==
      { bookmarks: "Bookmarks", likes: "Likes", reposts: "Reposts" }[kind] ||
    location.pathname !==
      {
        bookmarks: "/i/history",
        likes: "/i/history/likes",
        reposts: profile + "/reposts",
      }[kind]
  )
    return { waiting: true };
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
      protected: u.protected !== false,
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

  const rows = [];
  for (const a of document.querySelectorAll("article[data-testid=tweet]")) {
    let tweet, entry;
    for (
      let f = a[Object.keys(a).find((k) => k.startsWith("__reactFiber"))];
      f;
      f = f.return
    ) {
      const p = f.memoizedProps;
      if (p?.tweet?.id_str) tweet ??= p.tweet;
      if (p?.entry?.entryId) entry ??= p.entry.entryId;
    }
    if (!tweet || !entry) return { waiting: true };
    if (!entry.startsWith("tweet-")) continue;
    if (entry !== "tweet-" + tweet.id_str) return { waiting: true };
    if (kind === "bookmarks" && !tweet.bookmarked) continue;
    if (
      kind === "reposts" &&
      (!tweet.retweeted_status || tweet.user?.screen_name !== account)
    )
      continue;
    const original = tweet.retweeted_status || tweet;
    const row = post(original);
    if (kind !== "bookmarks") {
      row.entry = tweet.id_str;
      row.liked = !!original.favorited;
      row.bookmarked = !!original.bookmarked;
      row.reposted = !!original.retweeted;
      if (kind === "reposts")
        row.repostedAt = new Date(tweet.created_at).toISOString();
    }
    rows.push(row);
  }
  return { rows, y: scrollY };
});
