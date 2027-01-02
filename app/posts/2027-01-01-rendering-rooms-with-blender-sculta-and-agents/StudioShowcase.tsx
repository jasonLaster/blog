"use client";

import React, { useState } from "react";

type RenderShot = {
  label: string;
  src: string;
  alt: string;
  caption: string;
};

type StudioProject = {
  id: string;
  tabLabel: string;
  title: string;
  stack: string;
  summary: string;
  liveUrl?: string;
  liveLabel?: string;
  modelUrl: string;
  modelHint: string;
  modelSizeNote: string;
  shots: RenderShot[];
};

const PROJECTS: StudioProject[] = [
  {
    id: "rug",
    tabLabel: "Dining Room",
    title: "Dining Room Rug Studio",
    stack: "Blender Cycles · Baked UV Lightmaps",
    summary:
      "Compare 11 rugs across Overcast, Sunny, and Evening lighting in both Cycles stills and a live 3D room.",
    liveUrl: "https://rug.jlast.io",
    liveLabel: "rug.jlast.io",
    modelUrl: "https://rug.jlast.io/#rug=lahjargold&light=overcast&view=windows",
    modelHint: "Drag to orbit · Switch rugs, lighting, or cameras inside the viewer",
    modelSizeNote: "Loads live WebGL room + Cycles lightmaps from rug.jlast.io",
    shots: [
      {
        label: "Gold · Overcast",
        src: "/blender-rendering/rug-gold-overcast.jpg",
        alt: "Blender Cycles render of the dining room with Lahjar Gold rug in overcast daylight.",
        caption: "Lahjar Gold (7'6\" × 9'6\") in overcast light — matched to a calibrated room photo.",
      },
      {
        label: "Navy · Overcast",
        src: "/blender-rendering/rug-navy-overcast.jpg",
        alt: "Blender Cycles render of the dining room with Lahjar Navy rug in overcast daylight.",
        caption: "Lahjar Navy from the exact same camera and locked exposure.",
      },
      {
        label: "Sunny",
        src: "/blender-rendering/rug-gold-sunny.jpg",
        alt: "Blender Cycles render of the dining room with Lahjar Gold rug in sunny daylight.",
        caption: "Direct afternoon sun streaming across the oak table and rug pile.",
      },
      {
        label: "Evening",
        src: "/blender-rendering/rug-gold-evening.jpg",
        alt: "Blender Cycles render of the dining room with Lahjar Gold rug in warm evening light.",
        caption: "Warm pendant lighting at night — where dark rugs often crush to black if uncalibrated.",
      },
    ],
  },
  {
    id: "office",
    tabLabel: "Window Office",
    title: "Window Office",
    stack: "Blender Cycles · 360° Panos · Non-WebGL Cutaway",
    summary:
      "Explore four matte plywood-edge desktop finishes under three lighting presets, plus a 360° tour and zero-WebGL 3D cutaway.",
    liveUrl: "https://office.jlast.io",
    liveLabel: "office.jlast.io",
    modelUrl: "/office/index.html#model",
    modelHint: "Drag to orbit · Switch to 360° tour, 3D model, or Walls inside the viewer",
    modelSizeNote: "Loads a 255 KB gzipped cutaway mesh (no WebGL required)",
    shots: [
      {
        label: "Maple · Overcast",
        src: "/office/finishes/Maple-Window-Overcast.jpg",
        alt: "Window Office Cycles render with Maple desktop in overcast daylight.",
        caption: "Brick-red Maple (#91402E) in overcast daylight with birch plywood edge detail.",
      },
      {
        label: "Maple · Evening",
        src: "/office/finishes/Maple-Window-Evening.jpg",
        alt: "Window Office Cycles render with Maple desktop in evening light.",
        caption: "Same Maple finish under warm ceiling wash in the evening.",
      },
      {
        label: "Olive",
        src: "/office/finishes/Olive-Window-Overcast.jpg",
        alt: "Window Office Cycles render with Olive desktop in overcast daylight.",
        caption: "Olive (#686D45) under locked exposure — walls and floor stay identical.",
      },
      {
        label: "Marine",
        src: "/office/finishes/Marine-Window-Overcast.jpg",
        alt: "Window Office Cycles render with Marine desktop in overcast daylight.",
        caption: "Marine blue (#144073) with the same low-sheen roughness and subtle bump.",
      },
    ],
  },
  {
    id: "olive",
    tabLabel: "Oak & Olive",
    title: "Oak & Olive Built-ins",
    stack: "Sculta 61 Solids · Mitsuba 3 · Three.js GLB",
    summary:
      "Five shallow IKEA SEKTION cabinets, an oak-plywood L counter, and an open window bench — rendered in Mitsuba 3 and verified against 108 geometry checks.",
    modelUrl: "/blender-rendering/olive-viewer.html",
    modelHint: "Drag to orbit · Use the Doors slider and Walls toggle at the bottom",
    modelSizeNote: "Loads an interactive Three.js viewer and 8.5 MB room GLB on demand",
    shots: [
      {
        label: "Cabinet wall",
        src: "/blender-rendering/olive-cabinet-studio.webp",
        alt: "Mitsuba 3 and Sculta render of the Oak and Olive IKEA cabinet wall and window bench.",
        caption: "61 Sculta solids path-traced in Mitsuba 3 using three linear-light studio passes.",
      },
      {
        label: "Desk wall",
        src: "/blender-rendering/olive-desk-context.webp",
        alt: "Mitsuba 3 render of the Oak and Olive desk wall with brass sconces and olive paint.",
        caption: "Dark olive workstation wall with plug-in brass sconces and sycamore slab.",
      },
      {
        label: "Window bench",
        src: "/blender-rendering/olive-open-bench.webp",
        alt: "Mitsuba 3 render of the open three-cubby window bench with cushions.",
        caption: "Open floor-supported window bench tied to the cabinet toe kick.",
      },
      {
        label: "Desk slab",
        src: "/blender-rendering/olive-finished-slab.webp",
        alt: "Mitsuba 3 close-up render of the finished sycamore desktop slab.",
        caption: "Isolated desktop slab showing the 3/8-inch roundover and underside bevel.",
      },
    ],
  },
  {
    id: "prints",
    tabLabel: "3D Prints",
    title: "Parametric 3D Prints",
    stack: "Manifold WASM · Sculta WASM · Three.js",
    summary:
      "Client-side CAD booleans for woodworking jigs and shop hardware, with deterministic Sculta shaded and cross-section mesh checks in a Web Worker.",
    liveUrl: "https://prints.jlast.io/?model=miter-sled-bracket",
    liveLabel: "prints.jlast.io",
    modelUrl: "https://prints.jlast.io/?model=miter-sled-bracket",
    modelHint: "Drag to orbit · Tweak live dimensions or run Sculta STL review",
    modelSizeNote: "Loads interactive Three.js + Manifold WASM workspace from prints.jlast.io",
    shots: [
      {
        label: "Bracket · Shaded",
        src: "/blender-rendering/sculta-shaded.png",
        alt: "Sculta four-view orthographic shaded render of a miter sled bracket.",
        caption: "Four-view shaded quad exported by Sculta WASM for the miter sled bracket.",
      },
      {
        label: "Bracket · Section",
        src: "/blender-rendering/sculta-section.png",
        alt: "Sculta four-view orthographic cross-section render of a miter sled bracket.",
        caption: "Cross-section cut exposing wall thickness, ribs, and fastener pockets.",
      },
      {
        label: "Push stick",
        src: "/blender-rendering/sculta-pushstick-shaded.png",
        alt: "Sculta four-view shaded render of a parametric push stick.",
        caption: "Medium push stick checked for 0.001 mm parity against Three.js STLLoader.",
      },
      {
        label: "Rack · Section",
        src: "/blender-rendering/sculta-caddy-section.png",
        alt: "Sculta four-view cross-section render of a slotted push stick rack.",
        caption: "Slotted rack cross-section verifying internal clearances before slicing.",
      },
    ],
  },
];

export default function StudioShowcase() {
  const [activeId, setActiveId] = useState<string>("rug");
  const [modeById, setModeById] = useState<Record<string, "renders" | "3d">>({});
  const [shotById, setShotById] = useState<Record<string, number>>({});
  const [loaded3d, setLoaded3d] = useState<Record<string, boolean>>({});

  const project = PROJECTS.find((p) => p.id === activeId) ?? PROJECTS[0];
  const mode = modeById[project.id] ?? "renders";
  const shotIndex = shotById[project.id] ?? 0;
  const activeShot = project.shots[shotIndex] ?? project.shots[0];
  const is3dLoaded = Boolean(loaded3d[project.id]);

  function open3d(id: string) {
    setModeById((prev) => ({ ...prev, [id]: "3d" }));
    setLoaded3d((prev) => ({ ...prev, [id]: true }));
  }

  function openRenders(id: string) {
    setModeById((prev) => ({ ...prev, [id]: "renders" }));
  }

  return (
    <section
      aria-label="Project gallery and interactive 3D models"
      className="my-6 rounded-xl border border-zinc-200 dark:border-zinc-800 bg-zinc-50/70 dark:bg-zinc-900/50 overflow-hidden"
    >
      {/* Project Tabs */}
      <div
        role="tablist"
        aria-label="Studios"
        className="grid grid-cols-2 sm:grid-cols-4 border-b border-zinc-200 dark:border-zinc-800 bg-white/70 dark:bg-zinc-950/50"
      >
        {PROJECTS.map((item) => {
          const selected = item.id === project.id;
          return (
            <button
              key={item.id}
              type="button"
              role="tab"
              aria-selected={selected}
              onClick={() => setActiveId(item.id)}
              className={`px-2.5 py-2.5 text-xs sm:text-[13px] font-medium transition-colors cursor-pointer border-b-2 -mb-px ${
                selected
                  ? "border-zinc-900 dark:border-zinc-100 text-zinc-900 dark:text-zinc-100 bg-zinc-50/80 dark:bg-zinc-900/80"
                  : "border-transparent text-zinc-500 dark:text-zinc-400 hover:text-zinc-800 dark:hover:text-zinc-200"
              }`}
            >
              {item.tabLabel}
            </button>
          );
        })}
      </div>

      {/* Header + Renders / Interactive 3D Toggle */}
      <div className="px-3.5 pt-3 pb-2.5 flex flex-wrap items-center justify-between gap-2">
        <div className="min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <span className="text-sm font-medium text-zinc-900 dark:text-zinc-100">
              {project.title}
            </span>
            {project.liveUrl && (
              <a
                href={project.liveUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="text-xs text-blue-600 dark:text-zinc-400 hover:underline"
              >
                {project.liveLabel} ↗
              </a>
            )}
          </div>
          <div className="text-[11px] text-zinc-500 dark:text-zinc-400">
            {project.stack}
          </div>
        </div>

        <div
          role="group"
          aria-label="Display mode"
          className="inline-flex rounded-lg border border-zinc-200 dark:border-zinc-700 bg-white dark:bg-zinc-950 p-0.5 text-xs"
        >
          <button
            type="button"
            aria-pressed={mode === "renders"}
            onClick={() => openRenders(project.id)}
            className={`px-2.5 py-1 rounded-md font-medium transition-colors cursor-pointer ${
              mode === "renders"
                ? "bg-zinc-900 text-white dark:bg-zinc-100 dark:text-zinc-900"
                : "text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200"
            }`}
          >
            Renders
          </button>
          <button
            type="button"
            aria-pressed={mode === "3d"}
            onClick={() => open3d(project.id)}
            className={`px-2.5 py-1 rounded-md font-medium transition-colors cursor-pointer ${
              mode === "3d"
                ? "bg-zinc-900 text-white dark:bg-zinc-100 dark:text-zinc-900"
                : "text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200"
            }`}
          >
            Interactive 3D
          </button>
        </div>
      </div>

      {/* Viewport */}
      <div className="px-3.5 pb-3.5">
        {mode === "renders" ? (
          <div>
            <div className="relative overflow-hidden rounded-lg border border-zinc-200/80 dark:border-zinc-800 bg-zinc-100 dark:bg-zinc-950 aspect-[4/3]">
              <img
                src={activeShot.src}
                alt={activeShot.alt}
                className="w-full h-full object-contain m-0 rounded-none"
              />
              <button
                type="button"
                onClick={() => open3d(project.id)}
                className="absolute bottom-2.5 right-2.5 rounded-full bg-zinc-900/85 hover:bg-zinc-900 text-white text-xs font-medium px-3 py-1.5 backdrop-blur-sm border border-white/15 cursor-pointer transition-colors"
              >
                Explore 3D model →
              </button>
            </div>

            {/* Thumbnail strip */}
            <div className="mt-2 grid grid-cols-4 gap-1.5">
              {project.shots.map((shot, idx) => {
                const isSelected = idx === shotIndex;
                return (
                  <button
                    key={shot.src}
                    type="button"
                    onClick={() =>
                      setShotById((prev) => ({ ...prev, [project.id]: idx }))
                    }
                    className={`group text-left rounded-md overflow-hidden border transition-all cursor-pointer p-0.5 ${
                      isSelected
                        ? "border-zinc-900 dark:border-zinc-100 bg-white dark:bg-zinc-800"
                        : "border-zinc-200 dark:border-zinc-800 opacity-75 hover:opacity-100"
                    }`}
                  >
                    <div className="aspect-[4/3] overflow-hidden rounded-[4px] bg-zinc-100 dark:bg-zinc-950">
                      <img
                        src={shot.src}
                        alt=""
                        loading="lazy"
                        className="w-full h-full object-cover m-0 rounded-none"
                      />
                    </div>
                    <div className="px-1 py-0.5 text-[10px] truncate text-zinc-700 dark:text-zinc-300 font-medium">
                      {shot.label}
                    </div>
                  </button>
                );
              })}
            </div>

            <p className="mt-2.5 mb-0 text-xs text-zinc-600 dark:text-zinc-400 leading-relaxed">
              {activeShot.caption}
            </p>
          </div>
        ) : (
          <div>
            <div className="relative overflow-hidden rounded-lg border border-zinc-200/80 dark:border-zinc-800 bg-zinc-100 dark:bg-zinc-950 h-[440px]">
              {is3dLoaded ? (
                <iframe
                  key={project.id}
                  src={project.modelUrl}
                  title={`${project.title} interactive 3D viewer`}
                  className="w-full h-full border-0 block"
                  allow="fullscreen"
                />
              ) : (
                <div className="w-full h-full flex flex-col items-center justify-center gap-2 p-4 text-center">
                  <button
                    type="button"
                    onClick={() => open3d(project.id)}
                    className="rounded-lg bg-zinc-900 dark:bg-zinc-100 text-white dark:text-zinc-900 px-3.5 py-2 text-xs font-medium cursor-pointer"
                  >
                    Load interactive 3D model
                  </button>
                  <span className="text-xs text-zinc-500 dark:text-zinc-400">
                    {project.modelSizeNote}
                  </span>
                </div>
              )}
            </div>
            <div className="mt-2 flex items-center justify-between gap-2 text-xs text-zinc-500 dark:text-zinc-400">
              <span>{project.modelHint}</span>
              {project.liveUrl && (
                <a
                  href={project.liveUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="shrink-0 text-blue-600 dark:text-zinc-300 hover:underline"
                >
                  Open full screen ↗
                </a>
              )}
            </div>
          </div>
        )}

        <p className="mt-2 mb-0 text-xs text-zinc-500 dark:text-zinc-400 border-t border-zinc-200/70 dark:border-zinc-800 pt-2">
          {project.summary}
        </p>
      </div>
    </section>
  );
}
