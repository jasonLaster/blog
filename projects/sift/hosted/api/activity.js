import { get } from "@vercel/blob";
import { Readable } from "node:stream";
import { createGunzip } from "node:zlib";
export default {
  async fetch() {
    const payload = await get("activity.gz", {
      access: "private",
      useCache: false,
    });
    if (!payload) return new Response(null, { status: 503 });
    return new Response(
      Readable.toWeb(Readable.fromWeb(payload.stream).pipe(createGunzip())),
      {
        headers: {
          "content-type": "application/json",
          "cache-control": "private, no-store",
        },
      },
    );
  },
};
