const ALLOWED_ORIGIN = "https://kh-sandbox.github.io";
const ELEMENTARY_URL = "https://www.dictionaryapi.com/api/v3/references/sd2/json/";
const LEARNERS_URL = "https://www.dictionaryapi.com/api/v3/references/learners/json/";
const POSITIVE_TTL = 86400;
const NEGATIVE_TTL = 900;

function corsHeaders(origin) {
  return {
    "Access-Control-Allow-Origin": origin === ALLOWED_ORIGIN ? ALLOWED_ORIGIN : "null",
    "Access-Control-Allow-Methods": "GET, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin"
  };
}

function json(data, status, origin) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      ...corsHeaders(origin)
    }
  });
}

function extractEntry(payload) {
  if (!Array.isArray(payload)) return null;
  const entry = payload.find(item =>
    item && typeof item === "object" && Array.isArray(item.shortdef) && item.shortdef.length
  );
  if (!entry) return null;
  return {
    found: true,
    headword: entry.meta?.id?.split(":")[0] || entry.hwi?.hw || "",
    partOfSpeech: entry.fl || "",
    definitions: entry.shortdef.filter(value => typeof value === "string").slice(0, 3)
  };
}

async function queryDictionary(baseUrl, key, word) {
  if (!key) throw new Error("Dictionary API key is not configured");
  const response = await fetch(baseUrl + encodeURIComponent(word) + "?key=" + encodeURIComponent(key), {
    headers: { "Accept": "application/json" }
  });
  if (!response.ok) throw new Error("Dictionary provider returned " + response.status);
  return response.json();
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin") || "";

    if (request.method === "OPTIONS") {
      if (origin !== ALLOWED_ORIGIN) return new Response(null, { status: 403 });
      return new Response(null, { status: 204, headers: corsHeaders(origin) });
    }
    if (request.method !== "GET") return json({ error: "Method not allowed" }, 405, origin);
    if (origin && origin !== ALLOWED_ORIGIN) return json({ error: "Origin not allowed" }, 403, origin);

    if (url.pathname === "/health") {
      return json({
        ok: true,
        elementaryConfigured: Boolean(env.MW_ELEMENTARY_API_KEY),
        learnersConfigured: Boolean(env.MW_LEARNERS_API_KEY)
      }, 200, origin);
    }
    if (url.pathname !== "/define") return json({ error: "Not found" }, 404, origin);

    const rawWord = url.searchParams.get("word") || "";
    const word = rawWord.normalize("NFKC").trim().toLocaleLowerCase("en");
    const level = url.searchParams.get("level") === "7" ? "7" : "10";
    if (!/^[\\p{L}][\\p{L}'’\\-]{0,49}$/u.test(word)) {
      return json({ error: "Provide one word (1–50 letters)." }, 400, origin);
    }

    // One cache record per normalized word, with independent dictionary results.
    // Da (10) uses Learner's; Ib (7) uses Elementary.
    const dictionary = level === "7" ? "elementary" : "learners";
    const key = dictionary === "elementary" ? env.MW_ELEMENTARY_API_KEY : env.MW_LEARNERS_API_KEY;
    const baseUrl = dictionary === "elementary" ? ELEMENTARY_URL : LEARNERS_URL;
    if (!key) return json({ error: "Dictionary service is not configured." }, 503, origin);

    const cacheKey = new Request("https://dictionary-cache.internal/v2/" + encodeURIComponent(word));
    const cache = caches.default;
    let record = {};
    const cached = await cache.match(cacheKey);
    if (cached) {
      try { record = await cached.json(); } catch (_) { record = {}; }
    }

    const cachedEntry = record[dictionary];
    if (cachedEntry && Number(cachedEntry.expiresAt) > Date.now()) {
      return json(cachedEntry.result, cachedEntry.result.found ? 200 : 404, origin);
    }

    try {
      const payload = await queryDictionary(baseUrl, key, word);
      const entry = extractEntry(payload);
      const result = entry
        ? { ...entry, source: dictionary }
        : { found: false, headword: word, partOfSpeech: "", definitions: [], source: dictionary };
      const ttl = result.found ? POSITIVE_TTL : NEGATIVE_TTL;

      record[dictionary] = { result, expiresAt: Date.now() + ttl * 1000 };
      const cacheResponse = new Response(JSON.stringify(record), {
        headers: { "Content-Type": "application/json", "Cache-Control": "public, max-age=" + POSITIVE_TTL }
      });
      await cache.put(cacheKey, cacheResponse);
      return json(result, result.found ? 200 : 404, origin);
    } catch (_) {
      return json({ error: "Dictionary lookup failed." }, 502, origin);
    }
  }
};
