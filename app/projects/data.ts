export type Project = {
  title: string;
  description: string;
  category: string;
  href: string;
  starred?: boolean;
};

// Newest first. Starred projects show in their own group at the top.
export const projects: Project[] = [
  {
    title: "Sift",
    description: "Search my X bookmarks and read the research behind each post (private)",
    category: "Tools",
    href: "https://bookmarks.jlast.io",
  },
  {
    title: "Woodshop",
    description: "Furniture I’ve made, work in progress and ideas",
    category: "Woodworking",
    href: "https://woodshop.jlast.io",
    starred: true,
  },
  {
    title: "Puzzle stool",
    description: "Design a hardwood puzzle stool in 3D",
    category: "Woodworking",
    href: "https://stool.jlast.io",
  },
  {
    title: "Rug studio",
    description: "Try rugs under the dining table",
    category: "Home",
    href: "https://rug.jlast.io",
  },
  {
    title: "OnCo",
    description: "Cancers, drugs, trials and papers in one graph",
    category: "Health",
    href: "https://onco.jlast.io",
    starred: true,
  },
  {
    title: "Onco Twitter",
    description: "Oncology and biotech posts by topic, drug, trial and target",
    category: "Health",
    href: "https://tweets.oncobase.io",
  },
  {
    title: "NYC crime",
    description: "How NYC crime compares with other cities",
    category: "Data",
    href: "https://nyc-crime.jlast.io",
  },
  {
    title: "Cherry waterfall console",
    description: "Choose the thickness and edge of a console",
    category: "Woodworking",
    href: "https://cherry-waterfall.jlast.io",
  },
  {
    title: "Read aloud",
    description: "Listen to any article",
    category: "Tools",
    href: "https://aloud.jlast.io",
  },
  {
    title: "T3 Code PRs",
    description: "Open T3 Code PRs grouped by theme",
    category: "Tools",
    href: "https://t3code.jlast.io",
  },
  {
    title: "Olive",
    description: "Redesigned office",
    category: "Home",
    href: "https://olive.jlast.io",
  },
  {
    title: "Tables",
    description: "Parametric design tool for dining tables",
    category: "Woodworking",
    href: "https://tables.jlast.io",
  },
  {
    title: "Jig",
    description: "Parametric woodworking models and plans",
    category: "Woodworking",
    href: "https://jig.jlast.io",
  },
  {
    title: "Photo journal",
    description: "A collection of my photos",
    category: "Photos",
    href: "https://journal.jlast.io",
    starred: true,
  },
  {
    title: "Parametric prints",
    description: "Pick the right parameters for 3D prints",
    category: "3D printing",
    href: "https://prints.jlast.io",
    starred: true,
  },
  {
    title: "BART commute",
    description: "Live BART times for my commute",
    category: "Tools",
    href: "https://bart.jlast.io",
  },
  {
    title: "Followers",
    description: "Browse my Twitter followers",
    category: "Data",
    href: "https://followers.jlast.io",
  },
];
