import { Metadata } from "next";
import { projects, type Project } from "./data";

export const metadata: Metadata = {
  title: "Projects",
  description: "Projects by Jason Laster",
  alternates: {
    canonical: "/projects",
  },
};

const groups = [
  { title: "Starred", projects: projects.filter((p) => p.starred) },
  { title: "Everything else", projects: projects.filter((p) => !p.starred) },
];

// Same rows as the posts list: title and description, then category.
function ProjectsList({ projects }: { projects: Project[] }) {
  return (
    <ul className="border-t border-zinc-100 dark:border-zinc-800">
      {projects.map((project) => (
        <li key={project.href}>
          <a
            href={project.href}
            target="_blank"
            rel="noopener noreferrer"
            className="block border-b border-zinc-200 py-3 hover:bg-zinc-100 md:flex md:gap-2 md:py-2 dark:border-zinc-800 dark:hover:bg-zinc-800"
          >
            <p className="mb-1 md:mb-0 md:grow md:pl-1">
              <span className="text-neutral-900 dark:text-neutral-100 tracking-tight">
                {project.title}
              </span>
              <span className="block text-sm text-neutral-500 md:inline md:text-base dark:text-neutral-400">
                <span className="hidden md:inline">{" — "}</span>
                {project.description}
              </span>
            </p>
            <p className="text-sm text-neutral-500 md:w-[90px] md:shrink-0 md:self-center md:pl-1 dark:text-neutral-400">
              {project.category}
            </p>
          </a>
        </li>
      ))}
    </ul>
  );
}

export default function ProjectsPage() {
  return (
    <section aria-labelledby="projects-heading" className="flex flex-col gap-10">
      <h1 id="projects-heading" className="sr-only">
        Projects
      </h1>

      {groups.map((group) => (
        <div key={group.title}>
          <h2 className="text-sm text-neutral-500 dark:text-neutral-400 mb-2 pl-1">
            {group.title}
          </h2>
          <ProjectsList projects={group.projects} />
        </div>
      ))}
    </section>
  );
}
