import assert from "node:assert/strict";
import test from "node:test";
import worker from "./worker.js";

const prefix = "test-corpus";
const pages = [
  {
    id: 1001,
    issue: 1,
    year: 1993,
    index: 1,
    ref: "5",
    page: "5",
    label: "Jurassic Park",
    articleId: "1",
    articleTitle: "Jurassic Park: The Dinosaurs Return",
    author: "Jane Example",
    text: "Jurassic Park combined animatronic dinosaurs with computer-generated imagery.",
    readerUrl: "https://espdav.github.io/cinefex-reader-ita/issues/1/index.html?reading=text#page=5",
  },
];
const objects = {
  [prefix + "/meta.json"]: {
    schemaVersion: 1,
    language: "en",
    version: "test",
    issueCount: 1,
    pageCount: 1,
    termCount: 6,
    issues: {
      "1": {
        date: "June 1993",
        year: 1993,
        pageCount: 1,
        articles: [{ id: "1", title: "Jurassic Park: The Dinosaurs Return", author: "Jane Example" }],
      },
    },
  },
  [prefix + "/words/ju.json"]: { jurassic: [1001] },
  [prefix + "/words/pa.json"]: { park: [1001] },
  [prefix + "/issues/1.json"]: {
    issue: 1,
    date: "June 1993",
    year: 1993,
    articles: [{ id: "1", title: "Jurassic Park: The Dinosaurs Return", author: "Jane Example", pageRefs: ["5"] }],
    pages,
  },
};

const env = {
  CORPUS_PREFIX: prefix,
  CORPUS: {
    async get(key) {
      if (!(key in objects)) return null;
      const value = objects[key];
      return { json: async () => structuredClone(value) };
    },
  },
};
const ctx = { waitUntil() {} };

async function sendRpc(body, protocolVersion) {
  const headers = {
    "content-type": "application/json",
    accept: "application/json, text/event-stream",
  };
  if (protocolVersion) headers["MCP-Protocol-Version"] = protocolVersion;
  const response = await worker.fetch(
    new Request("https://cinefex-test.workers.dev/mcp", {
      method: "POST",
      headers,
      body: JSON.stringify(body),
    }),
    env,
    ctx,
  );
  const raw = await response.text();
  let payload;
  try {
    payload = JSON.parse(raw);
  } catch {
    throw new Error("Expected JSON MCP response, received: " + raw.slice(0, 300));
  }
  return { response, payload };
}

async function initialize() {
  const { response, payload } = await sendRpc({
    jsonrpc: "2.0",
    id: 1,
    method: "initialize",
    params: {
      protocolVersion: "2025-03-26",
      capabilities: {},
      clientInfo: { name: "cinefex-worker-test", version: "0.1.0" },
    },
  });
  assert.equal(response.status, 200);
  assert.equal(payload.jsonrpc, "2.0");
  assert.ok(payload.result?.protocolVersion);
  return payload.result.protocolVersion;
}

test("health exposes the versioned English corpus inventory", async () => {
  const response = await worker.fetch(
    new Request("https://cinefex-test.workers.dev/health"),
    env,
    ctx,
  );
  assert.equal(response.status, 200);
  const payload = await response.json();
  assert.equal(payload.status, "ok");
  assert.equal(payload.language, "en");
  assert.equal(payload.issueCount, 1);
});

test("MCP handshake and tool discovery expose the four read-only tools", async () => {
  const version = await initialize();
  const { response, payload } = await sendRpc(
    { jsonrpc: "2.0", id: 2, method: "tools/list", params: {} },
    version,
  );
  assert.equal(response.status, 200);
  const names = payload.result.tools.map((tool) => tool.name).sort();
  assert.deepEqual(names, ["get_article", "get_issue", "get_page", "search_catalog"]);
});

test("search_catalog returns a grounded page and Reader URL", async () => {
  const version = await initialize();
  const { response, payload } = await sendRpc(
    {
      jsonrpc: "2.0",
      id: 3,
      method: "tools/call",
      params: {
        name: "search_catalog",
        arguments: { query: "Trova Jurassic Park", query_variants: ["Jurassic Park"] },
      },
    },
    version,
  );
  assert.equal(response.status, 200);
  assert.equal(payload.error, undefined);
  const result = JSON.parse(payload.result.content[0].text);
  assert.equal(result.total, 1);
  assert.equal(result.results[0].issue, 1);
  assert.equal(result.results[0].page, "5");
  assert.match(result.results[0].readerUrl, /#page=5$/);
});

test("get_page and get_article return bounded indexed excerpts", async () => {
  const version = await initialize();
  const pageCall = await sendRpc(
    {
      jsonrpc: "2.0",
      id: 4,
      method: "tools/call",
      params: { name: "get_page", arguments: { issue: 1, page: "5" } },
    },
    version,
  );
  assert.equal(pageCall.response.status, 200);
  const pageResult = JSON.parse(pageCall.payload.result.content[0].text);
  assert.equal(pageResult.articleId, "1");
  assert.match(pageResult.readerUrl, /#page=5$/);

  const articleCall = await sendRpc(
    {
      jsonrpc: "2.0",
      id: 5,
      method: "tools/call",
      params: { name: "get_article", arguments: { issue: 1, article_id: "1" } },
    },
    version,
  );
  assert.equal(articleCall.response.status, 200);
  const articleResult = JSON.parse(articleCall.payload.result.content[0].text);
  assert.equal(articleResult.article, "Jurassic Park: The Dinosaurs Return");
  assert.equal(articleResult.pages.length, 1);
});
