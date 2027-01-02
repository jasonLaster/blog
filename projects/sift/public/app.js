const $ = (s) => document.querySelector(s);
const feed = $("#feed"),
  reader = $("#reader"),
  query = $("#query"),
  tools = $("#tools");
const esc = (s) =>
  String(s ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const clean = (s) =>
  String(s || "")
    .replaceAll("&amp;", "&")
    .replaceAll("&lt;", "<")
    .replaceAll("&gt;", ">");
const icon = (name, size = 18) =>
  '<i data-lucide="' +
  name +
  '" width="' +
  size +
  '" height="' +
  size +
  '"></i>';
const draw = () => {
  if (!document.querySelector("i[data-lucide]")) return;
  lucide.createIcons({ attrs: { "stroke-width": 1.8 } });
  for (const el of document.querySelectorAll("svg[data-lucide]"))
    el.removeAttribute("data-lucide");
};
const num = (n) =>
  new Intl.NumberFormat("en", {
    notation: "compact",
    maximumFractionDigits: 1,
  }).format(n || 0);
const date = (s, y = false) =>
  new Date(s).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year:
      y || new Date(s).getFullYear() !== new Date().getFullYear()
        ? "numeric"
        : undefined,
  });
const link = (url, inner, cls = "", label = "") =>
  /^https?:\/\//i.test(url)
    ? '<a rel="noopener noreferrer" target="_blank" href="' +
      esc(url) +
      '" class="' +
      cls +
      '" title="' +
      esc(label || url) +
      '">' +
      inner +
      "</a>"
    : inner;
const original = (p) => "https://x.com/" + p.handle + "/status/" + p.id;
const btn = (id, name, label) =>
  '<button class="icon" id="' +
  id +
  '" title="' +
  label +
  '" aria-label="' +
  label +
  '">' +
  icon(name) +
  "</button>";
let focusedId = null,
  section = "bookmarks",
  activity = { likes: [], reposts: [] },
  collections = [],
  byId = new Map(),
  origins = new Map();
const topics = [
  [
    "AI & coding",
    "code-xml",
    /\b(ai|llms?|agents?|codex|claude|software|programming|typescript|javascript|react|github|openai|gpt|developer|models?|machine learning|devtools)\b/i,
  ],
  [
    "Health & science",
    "microscope",
    /\b(cancer|clinical|trial|trials|therap\w+|oncolog\w+|drug\w*|biolog\w+|cell\w*|tumou?r\w*|vaccine\w*|research|patients?|biotech|medicine|breast|health|protein\w*|immun\w+|genom\w+|pathology)\b/i,
  ],
  [
    "Design & making",
    "pencil-ruler",
    /\b(wood\w*|furniture|table|design\w*|architecture|chair|cabinet|cnc|jig|interior|3d print\w*|fabrication|typography|prototype)\b/i,
  ],
  [
    "Business",
    "chart-no-axes-combined",
    /\b(startup\w*|founder\w*|business|growth|pricing|customers?|invest\w*|econom\w*|revenue|fund\w*|companies|company|product|valuation|market\w*)\b/i,
  ],
  [
    "Politics",
    "landmark",
    /\b(trump|politic\w*|election\w*|biden|government|president|congress|senate|democrats?|republicans?|immigration|democracy|gop|policy|court)\b/i,
  ],
];
const privateHome = "https://bookmarks-private.jlast.io/";
let activityLoading = true,
  extraBriefs = {};
function buildLibrary() {
  byId = new Map();
  origins = new Map();
  for (const p of posts) {
    p.saved = true;
    byId.set(p.id, p);
  }
  const savedQuotes = new Map();
  for (const p of [...posts, ...activity.likes, ...activity.reposts]) {
    if (!byId.has(p.id)) byId.set(p.id, p);
    if (p.quote) {
      let q = p.quote;
      if (!byId.has(q.id)) byId.set(q.id, q);
      if (!origins.has(q.id)) origins.set(q.id, new Set());
      origins.get(q.id).add(p.id);
      if (p.saved) savedQuotes.set(q.id, byId.get(q.id));
    }
  }
  for (const p of byId.values()) {
    if (!p.saved && extraBriefs[p.id] && p.brief !== extraBriefs[p.id]) {
      p.brief = extraBriefs[p.id];
      p.index = null;
    }
    if (!p.index) indexPost(p);
  }
  const rows = (list) => list.map((p) => byId.get(p.id));
  const unique = [...byId.values()];
  collections = [
    ["bookmarks", "Bookmarks", "bookmark", posts],
    ["likes", "Liked", "heart", rows(activity.likes)],
    ["reposts", "Retweeted", "repeat-2", rows(activity.reposts)],
    ["sources", "Original posts", "quote", [...savedQuotes.values()]],
    ["all", "All posts", "layers", unique],
    ["protected", "Protected", "lock", unique.filter(isPrivate)],
    ["briefs", "Research", "sparkles", unique.filter((p) => p.brief)],
    ...topics.map(([label, ic, re], i) => [
      "topic" + i,
      label,
      ic,
      posts.filter((p) => re.test(p.index)),
    ]),
  ];
  if (!collections.some((c) => c[0] === section)) section = "bookmarks";
  sidebar();
}
function sidebar() {
  const nav = $("#sidebar");
  nav.innerHTML =
    "<h5>Library</h5>" +
    collections
      .map(([key, label, ic, list]) => {
        const locked = status.public && key === "protected";
        let item =
          icon(ic, 18) +
          "<span>" +
          label +
          "</span>" +
          (locked
            ? icon("lock", 13)
            : "<small>" +
              (activityLoading && ["likes", "reposts"].includes(key)
                ? "…"
                : list.length.toLocaleString()) +
              "</small>");
        return (
          (key === "topic0" ? "<h5>Bookmark topics</h5>" : "") +
          (locked
            ? '<a title="Sign in to view" href="' +
              privateHome +
              "?view=" +
              key +
              '">' +
              item +
              "</a>"
            : '<button data-section="' +
              key +
              '" aria-pressed="' +
              (key === section) +
              '">' +
              item +
              "</button>")
        );
      })
      .join("");
  $("#access").innerHTML = status.public
    ? '<a href="' +
      privateHome +
      '" title="Sign in for the private collection">' +
      icon("lock-keyhole", 16) +
      "<span>Sign in</span></a>"
    : status.hosted
      ? '<a href="https://sift.jlast.io/" title="Return to public bookmarks">' +
        icon("globe", 16) +
        "<span>Public view</span></a>"
      : '<span class="avatar" title="Local collection">JL</span>';
  const current = collections.find((c) => c[0] === section);
  $("h1").textContent = current[1];
  query.placeholder =
    section === "bookmarks"
      ? "Search bookmarks and research"
      : "Search " + current[1].toLowerCase();
  orders[0] =
    section === "likes"
      ? "Recently liked"
      : section === "reposts"
        ? "Recently reposted"
        : section === "bookmarks"
          ? "Recently saved"
          : "Default order";
  orders[1] = "Reverse order";
}
function toggleCollections(
  open = !document.body.classList.contains("navopen"),
) {
  document.body.classList.toggle("navopen", open);
  $("#navButton").setAttribute("aria-expanded", String(open));
}
function switchSection(key, id) {
  section = key;
  const path = new URL(location.href);
  if (key === "bookmarks") path.searchParams.delete("view");
  else path.searchParams.set("view", key);
  history.replaceState(null, "", path);
  focusedId = null;
  query.value = "";
  filter = 0;
  order = 0;
  toggleCollections(false);
  document.body.classList.remove("detail", "focus");
  sidebar();
  setResults();
  queueView();
  if (id) {
    const p = byId.get(id);
    if (p) {
      focusedId = id;
      setResults();
      select(id, true);
    }
  }
}
function relatedPost(p) {
  const waiting = status.priority.includes(p.id) || status.active === p.id;
  const offer = !status.public && !isPrivate(p) && !p.brief;
  const action = offer
    ? '<button data-action="next" class="primary extra" ' +
      (waiting ? "disabled" : "") +
      ">" +
      icon("sparkles", 16) +
      (status.active === p.id
        ? "Research in progress"
        : waiting
          ? "Queued for research"
          : status.failed.includes(p.id)
            ? "Retry research"
            : "Research this post") +
      "</button>"
    : "";

  const sourceIds = [...(origins.get(p.id) || [])];
  return (
    '<div class="related"><div class="meta"><span>' +
    (sourceIds.length ? "Original post" : "Post details") +
    "</span><time>" +
    date(p.date, true) +
    "</time></div><h2>" +
    esc(p.name) +
    '</h2><div class="text">' +
    body(p.text) +
    "</div>" +
    media(p) +
    link(original(p), "Open on X " + icon("external-link", 15), "more") +
    action +
    (p.brief ? brief(p.brief) : "") +
    (sourceIds.length
      ? "<h3>Referenced by</h3>" +
        sourceIds
          .map((id) => {
            const parent = byId.get(id);
            return (
              '<button class="suggest" data-related="' +
              id +
              '">@' +
              esc(parent.handle) +
              " · " +
              esc(parent.text.slice(0, 120)) +
              icon("arrow-up-right") +
              "</button>"
            );
          })
          .join("")
      : "") +
    "</div>"
  );
}

const orders = ["Recently saved", "Oldest saved", "Most liked", "Newest post"];
const filters = [
  "All posts",
  "With research",
  "Awaiting research",
  "With media",
  "With links",
  "Needs review",
];
let posts = [],
  results = [],
  selected = "",
  order = 0,
  filter = 0,
  status = {},
  shown = 0,
  imported,
  terms = [],
  expanded = new Set();
function marked(t) {
  let text = esc(clean(t));
  if (!terms.length) return text;
  const pattern = terms
    .map((s) => esc(s).replace(/[.*+?^$\x7b\x7d()|[\]\\]/g, "\\$&"))
    .join("|");
  return text.replace(new RegExp(pattern, "gi"), "<mark>$&</mark>");
}
function body(t) {
  return clean(t)
    .split(/(https?:\/\/[^\s<>"]+)/gi)
    .map((s) =>
      /^https?:\/\//i.test(s)
        ? link(
            s,
            marked(
              s
                .replace(/^https?:\/\/(www\.)?/i, "")
                .replace(/\/$/, "")
                .slice(0, 63),
            ) + (s.length > 75 ? "…" : ""),
          )
        : marked(s),
    )
    .join("");
}
const isPrivate = (p) => p.protected || p.quote?.protected;
const av = (p) =>
  p.avatar
    ? '<img loading="lazy" class="pic" src="' + esc(p.avatar) + '" alt="">'
    : '<span class="pic avatar">' + esc(p.name?.[0]) + "</span>";
function media(p) {
  let items = p.media;
  if (!items.length)
    return p.id === "1648750274909986817"
      ? link(original(p), "Video preview unavailable · View on X", "missing")
      : "";
  return (
    '<div class="media m' +
    items.length +
    '" style="--rows:' +
    Math.ceil(items.length / 2) +
    '">' +
    items
      .map((m) =>
        m.type === "photo"
          ? '<button class="preview" title="Enlarge image"><img loading="lazy" src="' +
            esc(m.url) +
            '" alt="' +
            esc(m.alt || "Post image") +
            '"></button>'
          : link(
              original(p),
              '<img loading="lazy" src="' +
                esc(m.url) +
                '" alt="Video preview"><span class="play">' +
                icon("play", 20) +
                "</span>",
              "video",
              "Watch on X",
            ),
      )
      .join("") +
    "</div>"
  );
}
function post(p) {
  const q = p.quote,
    open = expanded.has(p.id),
    long = p.text.length > 395 || p.text.split("\n").length > 10;
  let text =
    long && !open
      ? p.text
          .slice(0, 350)
          .split("\n")
          .slice(0, 9)
          .join("\n")
          .replace(/https?:\/\/\S*$/, "")
          .trim() + "…"
      : p.text;
  return (
    '<article tabindex="0" data-id="' +
    p.id +
    '" aria-current="' +
    (p.id === selected) +
    '">' +
    av(p) +
    '<div class="post"><div class="by"><b>' +
    marked(p.name) +
    "</b>" +
    (p.verified ? icon("badge-check", 17) : "") +
    (p.protected ? icon("lock", 14) : "") +
    '<span class="handle">@' +
    marked(p.handle) +
    "</span> · <time>" +
    date(p.date) +
    "</time>" +
    link(original(p), icon("arrow-up-right", 16), "ext", "Open on X") +
    '</div><div class="text">' +
    body(text) +
    (long
      ? ' <button class="more">' +
        (open ? "Show less" : "Show more") +
        "</button>"
      : "") +
    "</div>" +
    (p.article?.title || p.card
      ? '<div class="card">' + marked(p.article?.title || p.card) + "</div>"
      : "") +
    media(p) +
    (q
      ? '<div class="quote">' +
        av(q) +
        " <b>" +
        esc(q.name) +
        "</b> @" +
        esc(q.handle) +
        "<div>" +
        body(q.text.slice(0, 280)) +
        (q.text.length > 280 ? "…" : "") +
        "</div>" +
        media(q) +
        '<button class="original" data-related="' +
        q.id +
        '">View original ' +
        icon("arrow-up-right", 14) +
        "</button>" +
        "</div>"
      : "") +
    "<footer>" +
    [
      ["message-circle", p.replies, "Replies"],
      ["repeat-2", p.reposts, "Reposts"],
      ["heart", p.likes, "Likes"],
      ["chart-no-axes-column", p.views, "Views"],
    ]
      .map(
        ([i, n, t]) =>
          '<span title="' +
          t +
          '">' +
          icon(i, 16) +
          (n == null ? "–" : num(n)) +
          "</span>",
      )
      .join("") +
    '<span class="saved">' +
    (p.brief
      ? '<span class="ready" title="Research available">' +
        icon("sparkles", 14) +
        "</span>"
      : status.active === p.id
        ? '<span class="ready" title="Researching">' +
          icon("loader-circle", 14) +
          "</span>"
        : "") +
    (p.saved ? icon("bookmark", 17) : "") +
    "</span></footer></div></article>"
  );
}
function append(amount = 18) {
  if (shown >= results.length) return;
  feed.insertAdjacentHTML(
    "beforeend",
    results
      .slice(shown, shown + amount)
      .map(post)
      .join(""),
  );
  shown += amount;
  draw();
}
function setResults(preserve = false) {
  terms =
    query.value
      .toLowerCase()
      .match(/"[^"]+"|\S+/g)
      ?.map((t) => t.replaceAll('"', ""))
      .filter(Boolean) || [];
  results = collections
    .find((c) => c[0] === section)[3]
    .filter(
      (p) =>
        [
          true,
          !!p.brief,
          !p.brief,
          !!(p.media.length || p.quote?.media.length),
          /https?:\/\//.test(p.text),
          status.failed.includes(p.id),
        ][filter] && terms.every((t) => p.index.includes(t)),
    );
  if (focusedId) results = results.filter((p) => p.id === focusedId);
  if (order === 1) results.reverse();
  if (order === 2) results.sort((a, b) => b.likes - a.likes);
  if (order === 3)
    results.sort((a, b) => Date.parse(b.date) - Date.parse(a.date));
  if (!preserve || !results.some((p) => p.id === selected))
    selected = results[0]?.id;
  $("#count").textContent = results.length.toLocaleString();
  $("#sort").innerHTML =
    icon("arrow-down-wide-narrow", 16) +
    "<span>" +
    orders[order] +
    "</span>" +
    icon("chevron-down", 14);
  $("#filter").classList.toggle("on", !!filter);
  let y = feed.scrollTop,
    prevShown = shown;
  feed.innerHTML = filter
    ? '<button class="chip" id="clearfilter">' +
      filters[filter] +
      " " +
      icon("x", 14) +
      "</button>"
    : "";
  if (focusedId)
    feed.innerHTML =
      '<button class="chip" data-section="' +
      section +
      '">' +
      icon("arrow-left", 14) +
      " Back to " +
      esc($("h1").textContent) +
      "</button>";
  shown = 0;
  if (activityLoading && ["likes", "reposts"].includes(section)) {
    feed.innerHTML = '<div class="empty">Loading posts…</div>';
  } else if (!results.length)
    feed.innerHTML +=
      '<div class="empty">No matching posts<br><button id="clear">Clear search and filters</button></div>';
  append();
  if (preserve) {
    if (shown < Math.min(prevShown, results.length)) append(prevShown - shown);
    feed.scrollTop = y;
  } else feed.scrollTop = 0;
  render(preserve);
}
function picker(target, list, n) {
  $("#" + target).innerHTML = list
    .map(
      (v, i) =>
        '<button data-val="' +
        i +
        '">' +
        v +
        (i === n ? icon("check", 15) : "") +
        "</button>",
    )
    .join("");
}
function queueView() {
  const s = status,
    waiting = s.until > Date.now(),
    label = s.paused
      ? "Paused"
      : waiting
        ? "Waiting"
        : s.active
          ? "Researching"
          : s.ready === posts.length
            ? "Complete"
            : "Research";
  $("#progress").innerHTML =
    '<span class="dot ' +
    (s.paused || waiting ? "idle" : "") +
    '"></span><span>' +
    label +
    "</span> " +
    s.ready.toLocaleString() +
    " / " +
    posts.length.toLocaleString() +
    icon("chevron-down", 14);
  $("#queue").innerHTML =
    "<strong>Research queue</strong><p>" +
    s.ready +
    " complete · " +
    s.failed.length +
    ' need review</p><progress value="' +
    s.ready +
    '" max="' +
    posts.length +
    '"></progress><p>' +
    (waiting
      ? "Usage limit reached. Retrying after " +
        new Date(s.until).toLocaleTimeString() +
        "."
      : s.active
        ? "Researching @" +
          esc(byId.get(s.active)?.handle || "…") +
          (s.paused ? " before pausing." : ".")
        : s.paused
          ? "Research is paused."
          : "No active job.") +
    '</p><p>Uses your local Codex session and live web search. Pausing lets the current brief finish.</p><button data-action="' +
    (s.paused || waiting ? "resume" : "pause") +
    '">' +
    icon(s.paused || waiting ? "play" : "pause", 16) +
    (s.paused || waiting ? "Resume" : "Pause") +
    " research</button><small>Imported " +
    date(imported, true) +
    "</small>";
  if (s.public) {
    $("#queue").innerHTML =
      "<strong>Bookmark research</strong><p>" +
      s.ready.toLocaleString() +
      " of " +
      posts.length.toLocaleString() +
      " bookmarks have a research brief. New findings appear as they are ready.</p><small>Imported " +
      date(imported, true) +
      "</small>";
  } else if (s.hosted) {
    const info = $("#queue p:nth-of-type(3)");
    if (info)
      info.textContent =
        Date.now() - s.synced > 240000
          ? "Your Mac is offline. Commands will run when Sift reconnects."
          : "GPT-6 Luna runs web research on your Mac. Changes can take up to 30 seconds.";
  }
  picker("orders", orders, order);
  picker("filters", filters, filter);
  draw();
}
function brief(b) {
  return (
    '<div class="meta"><span>' +
    esc(b.topic) +
    '</span><a href="#sources">' +
    icon("library", 15) +
    b.sources.length +
    " sources</a><time>" +
    date(b.researched, true) +
    "</time></div><h2>" +
    marked(b.title) +
    '</h2><p class="summary">' +
    marked(b.summary) +
    "</p><h3>" +
    icon("list-checks", 20) +
    "Key findings</h3>" +
    b.findings
      .map(
        (f, i) =>
          '<div class="finding"><span class="number">' +
          (i + 1) +
          "</span><div><h4>" +
          marked(f.heading) +
          "</h4><p>" +
          marked(f.detail) +
          " " +
          f.citations
            .map((n) =>
              link(b.sources[n - 1]?.url, n, "cite", b.sources[n - 1]?.title),
            )
            .join(" ") +
          "</p></div></div>",
      )
      .join("") +
    '<div class="caveat"><h4>' +
    icon("scan-eye", 18) +
    "What remains uncertain</h4><p>" +
    marked(b.caveat) +
    '</p></div><h3 id="sources">' +
    icon("library", 19) +
    "Sources</h3>" +
    b.sources
      .map((s, i) =>
        link(
          s.url,
          '<span class="number">' +
            (i + 1) +
            "</span><div><b>" +
            marked(s.publisher) +
            "</b><p>" +
            marked(s.title) +
            "</p></div>" +
            icon("arrow-up-right", 17),
          "source",
        ),
      )
      .join("") +
    '<p class="note">AI-generated research. Check the linked evidence before relying on it.</p>'
  );
}
function pending(p) {
  let active = p.id === status.active,
    failed = status.failed.includes(p.id),
    next = status.priority[0] === p.id;
  let heading = active
    ? "Research in progress"
    : failed
      ? "Research needs review"
      : isPrivate(p)
        ? "Protected post"
        : next
          ? "Next in the queue"
          : "Queued for research";
  let related = posts
    .filter((t) => t.brief && t.id !== p.id)
    .map((t) => [
      t,
      new Set(
        (p.text.toLowerCase().match(/[a-z]{5,}/g) || []).filter((w) =>
          t.index.includes(w),
        ),
      ).size,
    ])
    .sort((a, b) => b[1] - a[1])
    .slice(0, 3);
  return (
    '<div class="pending">' +
    icon(active ? "loader-circle" : failed ? "circle-alert" : "clock-3", 28) +
    "<h2>" +
    heading +
    "</h2><p>" +
    (failed
      ? "The last attempt did not produce a complete sourced brief."
      : isPrivate(p)
        ? "This post is excluded from automatic web research."
        : active
          ? "Checking the post against outside sources. The brief will appear here automatically."
          : "The agent will check this post against outside sources and report its findings here.") +
    "</p>" +
    (!status.public && !active && !isPrivate(p)
      ? '<button class="primary" data-action="next" ' +
        (next ? "disabled" : "") +
        ">" +
        icon("arrow-up-to-line", 16) +
        (next ? "Prioritized" : failed ? "Retry research" : "Research next") +
        "</button>"
      : "") +
    (status.paused && !status.public
      ? '<button data-action="resume">Resume queue</button>'
      : "") +
    "</div><h3>Completed briefs</h3>" +
    related
      .map(
        ([t]) =>
          '<button class="suggest" data-open="' +
          t.id +
          '">' +
          esc(t.brief.title) +
          icon("arrow-up-right") +
          "</button>",
      )
      .join("")
  );
}
function render(keep = false) {
  let p = results.find((p) => p.id === selected),
    y = reader.scrollTop;
  tools.innerHTML =
    btn("back", "arrow-left", "Back to bookmarks") +
    '<div class="researchTitle">' +
    icon("sparkles", 20) +
    (p && !p.saved && !p.brief ? "Post context" : "Deep research") +
    '</div><div class="push"></div>' +
    (p?.brief ? btn("copy", "copy", "Copy brief") : "") +
    (p
      ? link(original(p), icon("external-link"), "icon", "Open post on X")
      : "") +
    btn(
      "expand",
      document.body.classList.contains("focus") ? "minimize-2" : "maximize-2",
      "Toggle reading view",
    );
  reader.innerHTML = p
    ? '<div class="paper">' +
      (!p.saved ? relatedPost(p) : p.brief ? brief(p.brief) : pending(p)) +
      "</div>"
    : '<div class="empty">Select a bookmark to read its research.</div>';
  reader.scrollTop = keep ? y : 0;
  draw();
}
function select(id, scroll = false) {
  if (!id) return;
  const idx = results.findIndex((p) => p.id === id);
  if (idx < 0) {
    if (byId.has(id))
      return switchSection(byId.get(id).saved ? "bookmarks" : "all", id);
    query.value = "";
    filter = 0;
    order = 0;
    setResults();
  }
  let pos = results.findIndex((p) => p.id === id);
  if (pos < 0) return;
  if (shown <= pos) append(pos - shown + 18);
  selected = id;
  feed
    .querySelector("[aria-current=true]")
    ?.setAttribute("aria-current", "false");
  const a = feed.querySelector('[data-id="' + id + '"]');
  a.setAttribute("aria-current", "true");
  if (scroll) a.scrollIntoView({ block: "nearest" });
  document.body.classList.add("detail");
  render();
}
function closeMenus() {
  document.querySelectorAll(".menu").forEach((el) => (el.hidden = true));
  document
    .querySelectorAll(".menuwrap>button")
    .forEach((el) => el.setAttribute("aria-expanded", "false"));
}
async function change(action) {
  const res = await fetch(
    "/queue/" + action + (action === "next" ? "/" + selected : ""),
    { method: "POST", headers: { "x-sift": "1" } },
  );
  if (!res.ok) throw Error("Queue update failed");
  if (res.status === 202) {
    toast("Sent to your Mac. Allow up to 30 seconds.");
    return;
  }
  status = await res.json();
  queueView();
  render(true);
}
function toast(text) {
  $("#toast").textContent = text;
  $("#toast").hidden = false;
  setTimeout(() => ($("#toast").hidden = true), 2100);
}
document.addEventListener("click", async (e) => {
  const b = e.target.closest("button"),
    a = e.target.closest("article"),
    menu = b?.nextElementSibling;
  if (menu?.matches(".menu")) {
    let show = menu.hidden;
    closeMenus();
    menu.hidden = !show;
    b.setAttribute("aria-expanded", String(show));
    return;
  }
  closeMenus();
  if (e.target.closest('a[href="#sources"]')) {
    e.preventDefault();
    $("#sources").scrollIntoView({ behavior: "smooth" });
    return;
  }
  if (e.target.closest("a")) return;
  if (b?.id === "navButton") return toggleCollections();
  if (b?.id === "shade") return toggleCollections(false);
  if (b?.dataset.section) return switchSection(b.dataset.section);
  if (b?.dataset.related) {
    let target = b.dataset.related;
    const key = byId.get(target)?.saved
      ? "bookmarks"
      : collections
            .find((c) => c[0] === "sources")[3]
            .some((t) => t.id === target)
        ? "sources"
        : "all";
    expanded.add(target);
    return switchSection(key, target);
  }
  if (b?.dataset.action) {
    try {
      await change(b.dataset.action);
    } catch {
      toast("Could not change the queue");
    }
    return;
  }
  if (b?.dataset.open) return select(b.dataset.open, true);
  if (b?.dataset.val) {
    focusedId = null;
    if (b.parentElement.id === "orders") order = +b.dataset.val;
    else filter = +b.dataset.val;
    setResults();
    queueView();
    return;
  }
  if (b?.classList.contains("preview")) {
    $("#lightbox img").src = b.firstElementChild.src;
    $("#lightbox").showModal();
    return;
  }
  if (e.target.closest("dialog")) {
    $("#lightbox").close();
    return;
  }
  if (b?.classList.contains("more")) {
    let id = a.dataset.id;
    if (expanded.has(id)) expanded.delete(id);
    else expanded.add(id);
    a.outerHTML = post(results.find((t) => t.id === id));
    draw();
    return;
  }
  if (a) return select(a.dataset.id);
  if (b?.id === "clear" || b?.id === "clearfilter") {
    if (b.id === "clear") query.value = "";
    focusedId = null;
    filter = 0;
    setResults();
    queueView();
  }
  if (b?.id === "back") document.body.classList.remove("detail", "focus");
  if (b?.id === "expand") {
    document.body.classList.toggle("focus");
    render(true);
  }
  if (b?.id === "copy") {
    let r = results.find((p) => p.id === selected).brief;
    try {
      await navigator.clipboard.writeText(
        [
          r.title,
          r.summary,
          ...r.findings.map(
            (f) =>
              f.heading +
              "\n" +
              f.detail +
              " " +
              f.citations.map((n) => "[" + n + "]").join(" "),
          ),
          r.caveat,
          ...r.sources.map(
            (s, i) => "[" + (i + 1) + "] " + s.title + " " + s.url,
          ),
        ].join("\n\n"),
      );
      toast("Brief copied");
    } catch {
      toast("Clipboard access unavailable");
    }
  }
});
query.onfocus = () => {
  if (innerWidth <= 800) document.body.classList.remove("detail", "focus");
};
query.oninput = () => {
  focusedId = null;
  document.body.classList.remove("detail", "focus");
  setResults();
};
document.addEventListener("keydown", (e) => {
  if ($("#lightbox").open) return;
  if (e.key === "Escape") {
    closeMenus();
    toggleCollections(false);
    document.body.classList.remove("focus", "detail");
    query.blur();
    render(true);
  }
  if (e.target === query || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.key === "/") {
    e.preventDefault();
    query.focus();
  }
  if (e.key === "Enter" && e.target.matches("article"))
    select(e.target.dataset.id);
  if (["j", "k"].includes(e.key))
    select(
      results[
        results.findIndex((t) => t.id === selected) + (e.key === "j" ? 1 : -1)
      ]?.id,
      true,
    );
});
feed.onscroll = () => {
  if (feed.scrollTop + feed.clientHeight > feed.scrollHeight - 1100) append();
};
function indexPost(p) {
  const { searches, ...r } = p.brief || {};
  p.index = clean(
    [
      p.id,
      original(p),
      ...(p.labels || []),
      p.name,
      "@" + p.handle,
      p.text,
      p.date,
      p.card,
      p.article?.title,
      p.article?.preview,
      p.quote?.text,
      p.quote?.handle,
      p.quote?.name,
      ...p.media.map((m) => m.alt),
      p.brief
        ? [
            r.topic,
            r.title,
            r.summary,
            r.caveat,
            ...r.findings.flatMap((f) => [f.heading, f.detail]),
            ...r.sources.flatMap((s) => [s.title, s.publisher, s.url]),
          ].join(" ")
        : "",
    ].join(" "),
  ).toLowerCase();
}

async function load(keep = false) {
  const data = await (await fetch("/api/feed")).json();
  posts = data.posts;
  extraBriefs = data.extraBriefs || {};
  status = data.status;
  imported = data.imported;
  if (!keep) {
    const desired = new URLSearchParams(location.search).get("view");
    if (desired && !(status.public && desired === "protected"))
      section = desired;
    fetch("/api/activity")
      .then((r) => {
        if (!r.ok) throw Error();
        return r.json();
      })
      .then((data) => {
        activityLoading = false;
        activity = data;
        buildLibrary();
        setResults(true);
        queueView();
      })
      .catch(() => {
        activityLoading = false;
        toast("Activity could not be loaded.");
        setResults(true);
      });
  }
  buildLibrary();
  setResults(keep);
  queueView();
}
async function poll() {
  try {
    let latest = await (await fetch("/api/status")).json();
    if (latest.ready !== status.ready || latest.extras !== status.extras)
      await load(true);
    else if (JSON.stringify(latest) !== JSON.stringify(status)) {
      status = latest;
      queueView();
      render(true);
    }
  } catch {
    toast("Disconnected. Retrying…");
  } finally {
    setTimeout(poll, status?.public ? 60000 : status?.hosted ? 15000 : 8000);
  }
}
load()
  .then(poll)
  .catch((e) => {
    console.error(e);
    feed.textContent = "Unable to load bookmarks. Reload to retry.";
  });
