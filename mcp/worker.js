import { McpServer } from "@modelcontextprotocol/server";
import { createMcpHandler } from "agents/mcp/server";
import { z } from "zod";

const SERVER_VERSION = "0.1.0";
const MAX_ISSUE_FILES = 24;
const MAX_SHARDS = 15;
const MAX_EXCERPT = 2400;
const CACHE_LIMIT = 48;
const STOP = new Set(
  "the a an and or of to in on at by for with from as is was were be been are it its this that these those he she they his her their we our you your i me my not no but so if then than there here which who whom what when where how all any each also into over out up down about after before more most such only own same can could would should will just very had has have do did does one two".split(" "),
);
const jsonCache = new Map();

function fold(value) {
  return String(value ?? "")
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();
}

function tokens(value) {
  return fold(value).match(/[a-z0-9]+/g)?.filter((word) => word.length > 1 && !STOP.has(word)) ?? [];
}

function unique(values) {
  return [...new Set(values)];
}

function intersect(lists) {
  if (!lists.length || lists.some((list) => !list.length)) return [];
  const sorted = [...lists].sort((a, b) => a.length - b.length);
  let result = sorted[0];
  for (const list of sorted.slice(1)) {
    const set = new Set(list);
    result = result.filter((value) => set.has(value));
    if (!result.length) break;
  }
  return result;
}

function excerpt(text, terms = [], maxLength = 420) {
  const source = String(text ?? "").replace(/\s+/g, " ").trim();
  if (source.length <= maxLength) return source;
  const folded = fold(source);
  const positions = terms.map((term) => folded.indexOf(fold(term))).filter((position) => position >= 0);
  const matchAt = positions.length ? Math.min(...positions) : 0;
  const start = Math.max(0, Math.min(matchAt - Math.floor(maxLength / 3), source.length - maxLength));
  const end = Math.min(source.length, start + maxLength);
  return (start ? "…" : "") + source.slice(start, end) + (end < source.length ? "…" : "");
}

function phraseTokens(value) {
  return tokens(value).join(" ");
}

function phrasesFrom(value) {
  return [...String(value).matchAll(/"([^"]+)"|“([^”]+)”/g)]
    .map((match) => phraseTokens(match[1] ?? match[2]))
    .filter(Boolean);
}

function parseVariant(value) {
  const phrases = phrasesFrom(value);
  const withoutPhrases = String(value).replace(/"[^"]*"|“[^”]*”/g, " ");
  const terms = unique([...tokens(withoutPhrases), ...phrases.flatMap((phrase) => phrase.split(" "))]);
  if (!terms.length) throw new Error("La variante inglese non contiene termini ricercabili.");
  if (terms.length > 5) throw new Error("Ogni variante inglese può contenere al massimo cinque termini significativi.");
  return { source: value, terms, phrases };
}

function phraseMatches(text, phrases) {
  if (!phrases.length) return true;
  const normalized = tokens(text).join(" ");
  return phrases.every((phrase) => normalized.includes(phrase));
}

function makeResult(data) {
  return {
    content: [{ type: "text", text: JSON.stringify(data) }],
    structuredContent: data,
  };
}

function makeError(error) {
  return {
    isError: true,
    content: [{ type: "text", text: error instanceof Error ? error.message : "Errore interno del connettore." }],
  };
}

async function readJson(env, key) {
  if (!env.CORPUS) throw new Error("Archivio del corpus non configurato.");
  const prefix = String(env.CORPUS_PREFIX || "dev").replace(/^\/+|\/+$/g, "");
  const objectKey = prefix + "/" + key;
  if (jsonCache.has(objectKey)) {
    const cached = jsonCache.get(objectKey);
    jsonCache.delete(objectKey);
    jsonCache.set(objectKey, cached);
    return cached;
  }
  const object = await env.CORPUS.get(objectKey);
  if (!object) throw new Error("Dato del corpus non disponibile: " + key);
  const parsed = await object.json();
  jsonCache.set(objectKey, parsed);
  while (jsonCache.size > CACHE_LIMIT) jsonCache.delete(jsonCache.keys().next().value);
  return parsed;
}

async function searchCatalog(env, args) {
  const meta = await readJson(env, "meta.json");
  const variants = (args.query_variants?.length ? args.query_variants : [args.query]).slice(0, 3).map(parseVariant);
  const shardNames = unique(variants.flatMap((variant) => variant.terms.map((term) => term.slice(0, 2))));
  if (shardNames.length > MAX_SHARDS) throw new Error("La ricerca richiede troppe partizioni: riduci le varianti inglesi.");
  const shardEntries = await Promise.all(
    shardNames.map(async (name) => [name, await readJson(env, "words/" + name + ".json")]),
  );
  const shardMap = new Map(shardEntries);
  const candidates = new Map();

  for (const variant of variants) {
    const lists = variant.terms.map((term) => shardMap.get(term.slice(0, 2))?.[term] ?? []);
    for (const pageId of intersect(lists)) {
      const issue = Math.floor(pageId / 1000);
      if (args.issue && issue !== args.issue) continue;
      const issueMeta = meta.issues[String(issue)];
      if (!issueMeta || (args.year && issueMeta.year !== args.year)) continue;
      if (!candidates.has(pageId)) candidates.set(pageId, []);
      candidates.get(pageId).push(variant);
    }
  }

  if (!candidates.size) {
    return makeResult({
      query: args.query,
      queryVariants: variants.map((variant) => variant.source),
      corpusLanguage: "en",
      total: 0,
      results: [],
      nextCursor: null,
      truncated: false,
    });
  }

  const issueNumbers = unique([...candidates.keys()].map((id) => Math.floor(id / 1000)));
  const allTerms = unique(variants.flatMap((variant) => variant.terms));
  const titleScore = (issue) => {
    const titles = (meta.issues[String(issue)]?.articles ?? []).map((article) => fold(article.title));
    return allTerms.reduce((score, term) => score + (titles.some((title) => title.includes(term)) ? 1 : 0), 0);
  };
  issueNumbers.sort((a, b) => titleScore(b) - titleScore(a) || a - b);
  const selectedIssues = issueNumbers.slice(0, MAX_ISSUE_FILES);
  const truncated = issueNumbers.length > selectedIssues.length;

  const issueData = await Promise.all(
    selectedIssues.map(async (issue) => [issue, await readJson(env, "issues/" + issue + ".json")]),
  );
  const pageLookup = new Map();
  for (const [, data] of issueData) {
    for (const page of data.pages ?? []) pageLookup.set(page.id, page);
  }

  const results = [];
  for (const [pageId, pageVariants] of candidates) {
    const page = pageLookup.get(pageId);
    if (!page) continue;
    const matchedVariant = pageVariants.find((variant) => phraseMatches(page.text, variant.phrases));
    if (!matchedVariant) continue;
    const textFolded = fold(page.text);
    const frequency = matchedVariant.terms.reduce((sum, term) => {
      const escaped = term.replace(/[.*+?^$()|[\]\\]/g, "\\$&");
      return sum + (textFolded.match(new RegExp("\\b" + escaped + "\\b", "g")) ?? []).length;
    }, 0);
    const titleFolded = fold(page.articleTitle);
    const titleMatches = matchedVariant.terms.filter((term) => titleFolded.includes(term)).length;
    const phraseBonus = matchedVariant.phrases.length ? 40 : 0;
    const score = matchedVariant.terms.length * 100 + titleMatches * 25 + frequency + phraseBonus;
    results.push({
      issue: page.issue,
      date: meta.issues[String(page.issue)]?.date ?? "",
      year: page.year,
      articleId: page.articleId,
      article: page.articleTitle,
      author: page.author,
      page: page.page,
      pageLabel: page.label,
      language: "en",
      type: "page_text",
      excerpt: excerpt(page.text, matchedVariant.terms),
      readerUrl: page.readerUrl,
      score,
    });
  }

  results.sort((a, b) => b.score - a.score || a.issue - b.issue || String(a.page).localeCompare(String(b.page), undefined, { numeric: true }));
  const offset = args.cursor ? Number(args.cursor) : 0;
  if (!Number.isInteger(offset) || offset < 0 || offset > 500) throw new Error("Cursore di paginazione non valido.");
  const limit = args.limit ?? 10;
  const pageResults = results.slice(offset, offset + limit);
  const nextCursor = offset + limit < results.length ? String(offset + limit) : null;

  return makeResult({
    query: args.query,
    queryVariants: variants.map((variant) => variant.source),
    corpusLanguage: "en",
    total: results.length,
    results: pageResults,
    nextCursor,
    truncated,
    truncationNote: truncated
      ? "La ricerca ha trovato corrispondenze in " + issueNumbers.length + " fascicoli; questa pagina considera i primi " + selectedIssues.length + " fascicoli candidati. Restringi per anno o fascicolo per una ricerca più mirata."
      : null,
  });
}

async function getIssueData(env, issue) {
  if (issue < 1 || issue > 172) throw new Error("Numero di fascicolo fuori intervallo.");
  return readJson(env, "issues/" + issue + ".json");
}

async function getArticle(env, args) {
  const data = await getIssueData(env, args.issue);
  const titleQuery = args.title ? fold(args.title) : "";
  const article = (data.articles ?? []).find((item) =>
    args.article_id
      ? String(item.id) === String(args.article_id)
      : fold(item.title) === titleQuery || fold(item.title).includes(titleQuery),
  );
  if (!article) throw new Error("Articolo non trovato nel fascicolo indicato.");
  const pages = (data.pages ?? []).filter((page) => page.articleId === article.id);
  const maxPages = args.max_pages ?? 12;
  return makeResult({
    issue: data.issue,
    date: data.date,
    articleId: article.id,
    article: article.title,
    author: article.author,
    language: "en",
    pageCount: pages.length,
    truncated: pages.length > maxPages,
    pages: pages.slice(0, maxPages).map((page) => ({
      page: page.page,
      pageLabel: page.label,
      excerpt: excerpt(page.text, [], 700),
      readerUrl: page.readerUrl,
    })),
  });
}

async function getPage(env, args) {
  const data = await getIssueData(env, args.issue);
  const page = (data.pages ?? []).find((item) => String(item.page) === String(args.page));
  if (!page) throw new Error("Pagina non trovata tra i testi inglesi indicizzati del fascicolo.");
  return makeResult({
    issue: page.issue,
    date: data.date,
    articleId: page.articleId,
    article: page.articleTitle,
    author: page.author,
    page: page.page,
    pageLabel: page.label,
    language: "en",
    type: "page_text",
    text: page.text.slice(0, MAX_EXCERPT),
    truncated: page.text.length > MAX_EXCERPT,
    readerUrl: page.readerUrl,
  });
}

async function getIssue(env, args) {
  const data = await getIssueData(env, args.issue);
  return makeResult({
    issue: data.issue,
    date: data.date,
    year: data.year,
    language: "en",
    pageCount: data.pages?.length ?? 0,
    articles: (data.articles ?? []).map((article) => ({
      id: article.id,
      title: article.title,
      author: article.author,
      pageCount: article.pageRefs?.length ?? 0,
      pages: article.pageRefs ?? [],
    })),
  });
}

function createServer(env) {
  const server = new McpServer({
    name: "cinefex-reader",
    version: SERVER_VERSION,
  });
  const readOnly = {
    readOnlyHint: true,
    destructiveHint: false,
    idempotentHint: true,
    openWorldHint: false,
  };

  server.registerTool(
    "search_catalog",
    {
      description:
        "Search the English Cinefex article corpus. The user's question may be Italian or English, but this server searches English text only. For an Italian question, preserve the original in query and supply up to three concise English semantic variants in query_variants; keep film titles, names, studios and technical terms. Each English variant should contain at most five significant terms. Results cite issue, article, author, page, a short English excerpt and the verified Reader URL. Search is page-level and does not distinguish prose from captions.",
      inputSchema: z.object({
        query: z.string().min(2).max(300),
        query_variants: z.array(z.string().min(2).max(100)).max(3).optional(),
        issue: z.number().int().min(1).max(172).optional(),
        year: z.number().int().min(1980).max(2026).optional(),
        limit: z.number().int().min(1).max(25).default(10),
        cursor: z.string().max(8).optional(),
      }),
      annotations: readOnly,
    },
    async (args) => {
      try {
        return await searchCatalog(env, args);
      } catch (error) {
        return makeError(error);
      }
    },
  );

  server.registerTool(
    "get_article",
    {
      description:
        "Retrieve the indexed English page excerpts and verified Reader links for one article in a specified Cinefex issue. Use article_id when known; otherwise provide its original English title. This does not return a full article.",
      inputSchema: z.object({
        issue: z.number().int().min(1).max(172),
        article_id: z.string().min(1).max(32).optional(),
        title: z.string().min(2).max(200).optional(),
        max_pages: z.number().int().min(1).max(30).default(12),
      }).refine((value) => Boolean(value.article_id || value.title), {
        message: "Provide article_id or title.",
      }),
      annotations: readOnly,
    },
    async (args) => {
      try {
        return await getArticle(env, args);
      } catch (error) {
        return makeError(error);
      }
    },
  );

  server.registerTool(
    "get_page",
    {
      description:
        "Retrieve the indexed English text for one page in a Cinefex issue, with article metadata and a verified Reader URL. Page is the page reference used by the Reader.",
      inputSchema: z.object({
        issue: z.number().int().min(1).max(172),
        page: z.string().min(1).max(12),
      }),
      annotations: readOnly,
    },
    async (args) => {
      try {
        return await getPage(env, args);
      } catch (error) {
        return makeError(error);
      }
    },
  );

  server.registerTool(
    "get_issue",
    {
      description:
        "Retrieve issue metadata and its English article inventory, including original titles, authors, page counts and page references.",
      inputSchema: z.object({
        issue: z.number().int().min(1).max(172),
      }),
      annotations: readOnly,
    },
    async (args) => {
      try {
        return await getIssue(env, args);
      } catch (error) {
        return makeError(error);
      }
    },
  );

  return server;
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === "/health" && request.method === "GET") {
      try {
        const meta = await readJson(env, "meta.json");
        return Response.json({
          status: "ok",
          serverVersion: SERVER_VERSION,
          corpusVersion: meta.version,
          language: meta.language,
          issueCount: meta.issueCount,
          pageCount: meta.pageCount,
          termCount: meta.termCount,
        });
      } catch (error) {
        return Response.json(
          { status: "unavailable", error: error instanceof Error ? error.message : "Corpus unavailable" },
          { status: 503 },
        );
      }
    }
    if (url.pathname !== "/mcp") return new Response("Not found", { status: 404 });
    const length = Number(request.headers.get("content-length") || 0);
    if (length > 32_000) return new Response("Request too large", { status: 413 });
    const handler = createMcpHandler(() => createServer(env), {
      route: "/mcp",
      legacy: "stateless",
      responseMode: "json",
    });
    return handler(request, env, ctx);
  },
};
