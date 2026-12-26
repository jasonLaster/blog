export type Project = {
  title: string;
  description: string;
  date: string;
  href?: string;
};

export const projects: Project[] = [
  {
    title: "ETF tracker",
    description: "Track performance + reverse-engineer component weights",
    date: "2025",
    href: "https://ebi.jlast.io",
  },
  {
    title: "Photo journal",
    description: "Collage of personal photos",
    date: "2026",
    href: "https://journal.jlast.io",
  },
  {
    title: "Parameterized prints",
    description: "3D Print design tool visualizing selecting the ideal params",
    date: "2026",
    href: "https://prints.jlast.io",
  },
  {
    title: "Dining table",
    description: "Mid-century modern dining table woodworking walkthrough",
    date: "Coming soon",
  },
];
