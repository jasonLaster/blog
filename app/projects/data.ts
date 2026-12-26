export type Project = {
  title: string;
  description: string;
  // ISO date the project started; the list shows its year, like posts.
  date: string;
  category: string;
  href: string;
};

// Newest first, matching the posts list.
export const projects: Project[] = [
  {
    title: "Puzzle stool",
    description: "Design a hardwood puzzle stool in 3D",
    date: "2026-12-25",
    category: "Woodworking",
    href: "https://stool.jlast.io",
  },
  {
    title: "Rug studio",
    description: "Try rugs under the dining table",
    date: "2026-12-25",
    category: "Home",
    href: "https://rug.jlast.io",
  },
  {
    title: "OnCo",
    description: "Cancers, drugs, trials and papers in one graph",
    date: "2026-12-16",
    category: "Health",
    href: "https://onco.jlast.io",
  },
  {
    title: "NYC crime",
    description: "How NYC crime compares with other cities",
    date: "2026-12-12",
    category: "Data",
    href: "https://nyc-crime.jlast.io",
  },
  {
    title: "Cherry waterfall console",
    description: "Choose the thickness and edge of a console",
    date: "2026-12-08",
    category: "Woodworking",
    href: "https://cherry-waterfall.jlast.io",
  },
  {
    title: "Read aloud",
    description: "Listen to any article",
    date: "2026-12-04",
    category: "Tools",
    href: "https://aloud.jlast.io",
  },
  {
    title: "T3 Code PRs",
    description: "Open T3 Code PRs grouped by theme",
    date: "2026-11-26",
    category: "Tools",
    href: "https://t3code.jlast.io",
  },
  {
    title: "Olive",
    description: "A ChatGPT app",
    date: "2026-10-03",
    category: "AI",
    href: "https://olive.jlast.io",
  },
  {
    title: "Tables",
    description: "A ChatGPT app",
    date: "2026-09-15",
    category: "AI",
    href: "https://tables.jlast.io",
  },
  {
    title: "Jig",
    description: "Parametric woodworking models and plans",
    date: "2026-08-08",
    category: "Woodworking",
    href: "https://jig.jlast.io",
  },
  {
    title: "Photo journal",
    description: "A collection of my photos",
    date: "2026-07-05",
    category: "Photos",
    href: "https://journal.jlast.io",
  },
  {
    title: "Parametric prints",
    description: "Pick the right parameters for 3D prints",
    date: "2026-06-30",
    category: "3D printing",
    href: "https://prints.jlast.io",
  },
  {
    title: "BART commute",
    description: "Live BART times for my commute",
    date: "2025-05-23",
    category: "Tools",
    href: "https://bart.jlast.io",
  },
  {
    title: "Onco Twitter",
    description: "The oncology accounts I follow",
    date: "2024-10-21",
    category: "Health",
    href: "https://twitter.jlast.io",
  },
];
