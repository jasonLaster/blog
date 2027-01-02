const source = "https://github.com/jasonLaster/blog";
const prompt = `Help me work on Window office at https://office.jlast.io. If I haven’t specified a change, ask what I’d like to try.

Use the blog repo at ${source}. Start in public/office/ with index.html for the 360° tour, 3D model and floor plan, and finishes.html for the desk comparison. The repo includes exported geometry and rendered images. Ask for the Blender scene if the change needs new renders.

From the repo root, run python3 -m http.server 8000 --bind 127.0.0.1 --directory public and open http://127.0.0.1:8000/office/index.html and /office/finishes.html directly. The production shortcuts / and /finishes depend on the host rules in next.config.ts.

Keep the plywood edges consistent across Maple, Olive, Midnight and Marine. Treat the room dimensions and 45° stair door angle as estimates. Test the change on desktop and mobile, then show me the result locally.`;

const section = document.getElementById("project-prompt");
section.innerHTML = `
  <details>
    <summary>Work on this project</summary>
    <p>Paste this prompt into a coding assistant to get started.</p>
    <blockquote></blockquote>
    <a href="${source}/tree/main/public/office">View source on GitHub ↗</a>
  </details>
  <button type="button">
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true">
      <rect x="8" y="8" width="13" height="13" rx="2"/>
      <path d="M15 5V4a1 1 0 0 0-1-1H5a2 2 0 0 0-2 2v9a1 1 0 0 0 1 1h1"/>
    </svg>
    <span aria-live="polite">Copy prompt</span>
  </button>`;

const text = section.querySelector("blockquote");
text.textContent = prompt;
const label = section.querySelector("button span");
let reset;
section.querySelector("button").addEventListener("click", async () => {
  clearTimeout(reset);
  try {
    await navigator.clipboard.writeText(prompt);
    label.textContent = "Copied";
  } catch {
    section.querySelector("details").open = true;
    window.getSelection().selectAllChildren(text);
    section.querySelector("p").textContent =
      "Copy the selected prompt and paste it into your coding assistant.";
    text.scrollIntoView({ block: "nearest" });
  }
  reset = setTimeout(() => (label.textContent = "Copy prompt"), 2000);
});
