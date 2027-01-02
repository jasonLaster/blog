// A public record must be explicitly public, including every quoted post.
export function visible(post) {
  return post?.protected === false && (!post.quote || visible(post.quote));
}
export function publicView(snapshot) {
  const posts = snapshot.posts.filter(visible);
  const ids = new Set(posts.map((p) => p.id));
  const s = snapshot.status;
  const status = {
    public: true,
    hosted: true,
    paused: s.paused,
    active: ids.has(s.active) ? s.active : null,
    priority: [],
    failed: s.failed.filter((id) => ids.has(id)),
    ready: posts.filter((p) => p.brief).length,
  };
  return { imported: snapshot.imported, posts, status };
}

export function publicActivity(activity) {
  const protectedIds = new Set(),
    protectedHandles = new Set(),
    protectedMedia = new Set();
  for (const t of [...activity.likes, ...activity.reposts].flatMap((p) =>
    [p, p.quote].filter(Boolean),
  )) {
    if (t.protected !== false) {
      protectedIds.add(t.id);
      protectedHandles.add(t.handle?.toLowerCase());
      for (const url of [t.avatar, ...t.media.map((m) => m.url)].filter(
        Boolean,
      ))
        protectedMedia.add(url);
    }
  }
  function allowed(t) {
    return (
      visible(t) &&
      !protectedIds.has(t.id) &&
      !protectedHandles.has(t.handle?.toLowerCase()) &&
      (!t.quote || allowed(t.quote)) &&
      ![t.avatar, ...t.media.map((m) => m.url)].some((url) =>
        protectedMedia.has(url),
      ) &&
      !Array.from(t.text.matchAll(/\/status\/(\d+)/g)).some((m) =>
        protectedIds.has(m[1]),
      )
    );
  }
  function sanitize(t) {
    const {
      id,
      name,
      handle,
      verified,
      avatar,
      date,
      text,
      media,
      article,
      card,
      quote,
      replies,
      likes,
      reposts,
      views,
    } = t;
    return {
      id,
      name,
      handle,
      verified,
      avatar,
      protected: false,
      date,
      text,
      media,
      article,
      card,
      quote: quote && sanitize(quote),
      replies,
      likes,
      reposts,
      views,
    };
  }
  return {
    likes: activity.likes.filter(allowed).map(sanitize),
    reposts: activity.reposts.filter(allowed).map(sanitize),
  };
}
