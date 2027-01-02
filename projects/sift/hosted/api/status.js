import { get } from "@vercel/blob";
export default {
  async fetch() {
    const payload = await get("status.json", {
      access: "private",
      useCache: false,
    });
    if (!payload) return new Response(null, { status: 503 });
    return new Response(payload.stream, {
      headers: {
        "content-type": "application/json",
        "cache-control": "private, no-store",
      },
    });
  },
};
