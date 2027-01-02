// Only included in the Vercel Authentication protected deployment.
import { createClient } from "@libsql/client/web";

export default {
  async fetch(request) {
    if (request.method !== "GET") return new Response(null, { status: 405 });
    const db = createClient({
      url: process.env.TURSO_DATABASE_URL,
      authToken: process.env.TURSO_AUTH_TOKEN,
    });
    try {
      const { rows } = await db.execute(
        "SELECT kind,body FROM sift_items WHERE kind IN ('playlist','video') ORDER BY kind,position",
      );
      const lists = new Map();
      for (const row of rows) {
        const value = JSON.parse(row.body);
        if (row.kind === "playlist")
          lists.set(value.id, { ...value, entries: [] });
        else lists.get(value.playlistId).entries.push(value);
      }
      return Response.json(
        { playlists: [...lists.values()] },
        {
          headers: {
            "cache-control": "private, no-store",
            "x-robots-tag": "noindex",
          },
        },
      );
    } finally {
      db.close();
    }
  },
};
