"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { FiSearch } from "react-icons/fi";

export type Destination = {
  title: string;
  kind: "Post" | "Note" | "Project";
  href: string;
  standalone?: boolean;
};

export function QuickJump({ destinations }: { destinations: Destination[] }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    function onShortcut(event: KeyboardEvent) {
      if (
        !(event.metaKey || event.ctrlKey) ||
        event.altKey ||
        event.shiftKey ||
        event.key.toLowerCase() !== "o" ||
        event.defaultPrevented
      )
        return;

      event.preventDefault();
      if (!event.repeat) setOpen(true);
    }
    window.addEventListener("keydown", onShortcut);
    return () => window.removeEventListener("keydown", onShortcut);
  }, []);

  useEffect(() => {
    if (open) dialog.current?.showModal();
  }, [open]);

  return (
    <>
      <button
        type="button"
        aria-label="Quick jump"
        aria-keyshortcuts="Meta+O Control+O"
        title="Quick jump (⌘O / Ctrl+O)"
        className="flex items-center gap-1.5 cursor-pointer hover:text-zinc-700 dark:hover:text-zinc-300"
        onClick={() => setOpen(true)}
      >
        <FiSearch size={16} />
        <kbd className="hidden sm:inline text-xs font-sans">⌘O</kbd>
      </button>
      <dialog
        ref={dialog}
        aria-label="Quick jump"
        className="fixed mx-auto mt-[12dvh] w-[32rem] max-w-[92vw] rounded-xl bg-white text-zinc-900 shadow-xl backdrop:bg-black/35 dark:bg-zinc-900 dark:text-zinc-100"
        onClick={(event) => {
          if (event.target === event.currentTarget) dialog.current?.close();
        }}
        onClose={() => setOpen(false)}
      >
        {open && (
          <Picker
            destinations={destinations}
            close={() => dialog.current?.close()}
          />
        )}
      </dialog>
    </>
  );
}

function Picker({
  destinations,
  close,
}: {
  destinations: Destination[];
  close: () => void;
}) {
  const router = useRouter();
  const [query, setQuery] = useState("");
  const [index, setIndex] = useState(0);
  const selected = useRef<HTMLLIElement>(null);
  const terms = query.trim().toLowerCase().split(/\s+/);
  const results = destinations.filter(({ title, kind }) => {
    const label = `${title} ${kind}s`.toLowerCase();
    return terms.every((term) => label.includes(term));
  });

  useEffect(() => {
    selected.current?.scrollIntoView({ block: "nearest" });
  }, [index, query]);

  function jump({ kind, href, standalone }: Destination) {
    close();
    if (kind === "Project") window.open(href, "_blank", "noopener,noreferrer");
    else if (standalone) window.location.assign(href);
    else router.push(href);
  }

  return (
    <div>
      <div className="flex items-center gap-3 border-b border-zinc-200 px-4 dark:border-zinc-700">
        <FiSearch className="text-zinc-500" />
        <input
          role="combobox"
          aria-label="Search by title or type"
          aria-expanded="true"
          aria-controls="jump-results"
          aria-activedescendant={results.length ? `jump-${index}` : undefined}
          placeholder="Jump to…"
          className="min-w-0 flex-1 py-4 text-base outline-none"
          value={query}
          onChange={(event) => {
            setQuery(event.target.value);
            setIndex(0);
          }}
          onKeyDown={(event) => {
            if (!results.length || event.nativeEvent.isComposing) return;
            if (event.key === "Enter") jump(results[index]);
            if (event.key === "ArrowDown" || event.key === "ArrowUp") {
              event.preventDefault();
              const step = event.key === "ArrowDown" ? 1 : -1;
              setIndex((index + step + results.length) % results.length);
            }
          }}
        />
        <button
          onClick={close}
          aria-label="Close"
          className="cursor-pointer rounded border border-zinc-300 px-1.5 text-xs text-zinc-500 dark:border-zinc-700 dark:text-zinc-400"
        >
          Esc
        </button>
      </div>
      <ul
        id="jump-results"
        role="listbox"
        aria-label="Destinations"
        className="max-h-[55dvh] overflow-y-auto overscroll-contain p-2 empty:hidden"
      >
        {results.map((item, i) => (
          <li
            key={item.href}
            id={`jump-${i}`}
            role="option"
            aria-selected={i === index}
            ref={i === index ? selected : null}
            className="flex cursor-pointer items-center justify-between gap-4 rounded-lg px-3 py-2.5 text-sm aria-selected:bg-zinc-100 dark:aria-selected:bg-zinc-800"
            onMouseMove={() => setIndex(i)}
            onClick={() => jump(item)}
          >
            <span>{item.title}</span>
            <span className="shrink-0 text-xs text-zinc-500 dark:text-zinc-400">
              {item.kind}
              {item.kind === "Project" && " ↗"}
            </span>
          </li>
        ))}
      </ul>
      {!results.length && (
        <p role="status" className="p-6 text-center text-sm">
          No matches found
        </p>
      )}
    </div>
  );
}
