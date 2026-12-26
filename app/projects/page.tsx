import { Metadata } from "next";
import { formatDate } from "../utils/date";
import { projects } from "./data";

export const metadata: Metadata = {
  title: "Projects",
  description: "Projects by Jason Laster",
  alternates: {
    canonical: "/projects",
  },
};

// Same rows as the posts list: year, title and description, category.
export default function ProjectsPage() {
  return (
    <section aria-labelledby="projects-heading">
      <h1 id="projects-heading" className="sr-only">
        Projects
      </h1>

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
              <p className="text-neutral-400 dark:text-neutral-400 w-[65px] shrink-0 tabular-nums text-sm self-center pl-1">
                {formatDate(project.date, false)}
              </p>
              <p className="grow">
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
              <div className="flex gap-3 text-sm text-neutral-400 dark:text-neutral-400">
                <span className="tabular-nums">
                  {formatDate(project.date, false)}
                </span>
                <span>{project.category}</span>
              </div>
            </a>
          ))}
        </div>
      </div>
    </section>
  );
}
