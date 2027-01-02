import { put } from "@vercel/blob";
import { randomUUID } from "node:crypto";
export default {
  async fetch(request) {
    const url = new URL(request.url);
    const op =
      url.searchParams.get("op") || url.pathname.replace(/^\/queue\//, "");
    if (
      request.method !== "POST" ||
      request.headers.get("origin") !== "https://bookmarks-private.jlast.io" ||
      request.headers.get("x-sift") !== "1" ||
      !/^(pause|resume|next\/\d{15,21})$/.test(op)
    )
      return new Response(null, { status: 403 });
    await put(
      "commands/" + Date.now() + "-" + randomUUID() + ".json",
      JSON.stringify({ op }),
      { access: "private", contentType: "application/json" },
    );
    return Response.json({ accepted: true }, { status: 202 });
  },
};
