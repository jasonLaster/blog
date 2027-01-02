// Keep the vocabulary derived from the saved post and its main subject.
// Incidental references in source lists or research caveats are excluded.
import { existsSync, readFileSync, writeFileSync, renameSync } from "node:fs";
import { collection } from "./collection.mjs";
import { visible } from "./audience.mjs";
import { pathToFileURL } from "node:url";
const rules = [
  ["AI agents", /\b(agents?|agentic|multi-agent)\b/i],
  [
    "Developer tools",
    /\b(IDE|developer tools?|devtools|debugging|coding assistants?|CLI|MCP|SDK|typescript|Vercel|Cursor|Claude Code|Codex)\b/i,
  ],
  ["Prompt engineering", /\b(prompting|prompts?|prompt engineering)\b/i],
  [
    "Language models",
    /\b(LLMs?|language models?|ChatGPT|GPT-\d|Claude|Gemini|Grok)\b/i,
  ],
  [
    "Clinical trials",
    /\b(clinical trials?|randomi[zs]ed trial|phase (1|2|3|I|II|III) trial)\b/i,
  ],
  [
    "Cancer research",
    /\b(cancer|oncology|tumou?rs?|chemotherapy|immunotherapy|carcinoma|melanoma|lymphoma|TNBC)\b/i,
  ],
  ["Genomics", /\b(genomics?|genomes?|sequencing|RNA-seq|transcriptomics)\b/i],
  [
    "Startups",
    /\b(startups?|founders?|fundraising|seed round|series [abc]|venture capital)\b/i,
  ],
  [
    "Product design",
    /\b(Figma|UX|UI|user interface|design systems?|typography)\b/i,
  ],
  [
    "Woodworking",
    /\b(woodworking|joinery|cabinetry|furniture|CNC|dovetails?)\b/i,
  ],
  ["Climate", /\b(climate|global warming|el ni[nñ]o|greenhouse gases)\b/i],
  ["Open source", /\bopen[- ]source\b/i],
  ["Research paper", /\b(arxiv|biorxiv|medrxiv|pubmed|preprints?|doi\.org)\b/i],
  ["Tutorial", /\b(tutorial|walkthrough|how to|step.by.step)\b/i],
  ["Thread", /🧵|\bthread below\b/i],
];
export function labelsFor(posts) {
  const out = {};
  for (const p of posts.filter(visible)) {
    const path = "data/briefs/" + p.id + ".json";
    const b = existsSync(path) ? JSON.parse(readFileSync(path)) : null;
    const text = [
      p.text,
      p.quote?.text,
      p.article?.title,
      p.card,
      b?.title,
      b?.topic,
    ]
      .filter(Boolean)
      .join(" ");
    const labels = [
      b?.topic,
      ...rules
        .filter(([, pattern]) => pattern.test(text))
        .map(([name]) => name),
    ];
    for (const m of p.media) if (m.type === "video") labels.push("Video");
    out[p.id] = [...new Set(labels.filter(Boolean))];
  }
  return out;
}
export function updateLabels() {
  const labels = labelsFor(collection());
  if (
    existsSync("data/labels.json") &&
    JSON.stringify(JSON.parse(readFileSync("data/labels.json"))) ===
      JSON.stringify(labels)
  )
    return;
  writeFileSync("data/labels.json.next", JSON.stringify(labels), {
    mode: 0o600,
  });
  renameSync("data/labels.json.next", "data/labels.json");
}
if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(process.argv[1]).href
) {
  const out = labelsFor(collection());
  writeFileSync("data/labels.json.tmp", JSON.stringify(out, null, 2), {
    mode: 0o600,
  });
  renameSync("data/labels.json.tmp", "data/labels.json");
  console.log(
    "Labeled public bookmarks",
    Object.values(out).filter((l) => l.length).length,
  );
}
