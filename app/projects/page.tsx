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
    <div className="border-t border-zinc-100 dark:border-zinc-800">
      {/* Desktop version */}
      <div className="hidden md:block">
        {projects.map((project) => (
          <a
            key={project.href}
            href={project.href}
            target="_blank"
            rel="noopener noreferrer"
            className="flex flex-row space-x-2 border-b border-zinc-200 dark:border-zinc-800 py-2 hover:bg-zinc-100 dark:hover:bg-zinc-800"
          >
            <p className="grow pl-1">
              <span className="text-neutral-900 dark:text-neutral-100 tracking-tight">
                {project.title}
              </span>
              <span className="text-neutral-500 dark:text-neutral-400">
                {" — "}
                {project.description}
              </span>
            </p>
            <p className="text-neutral-400 dark:text-neutral-400 w-[90px] shrink-0 text-sm self-center pl-1">
              {project.category}
            </p>
          </a>
        ))}
      </div>

      {/* Mobile version */}
      <div className="block md:hidden">
        {projects.map((project) => (
          <a
            key={project.href}
            href={project.href}
            target="_blank"
            rel="noopener noreferrer"
            className="block border-b border-zinc-200 dark:border-zinc-800 py-3 hover:bg-zinc-100 dark:hover:bg-zinc-800"
          >
            <p className="text-neutral-900 dark:text-neutral-100 tracking-tight">
              {project.title}
            </p>
            <p className="text-sm text-neutral-500 dark:text-neutral-400 mb-1">
              {project.description}
            </p>
            <div className="text-sm text-neutral-400 dark:text-neutral-400">
              {project.category}
            </div>
          </a>
        ))}
      </div>
    </div>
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
