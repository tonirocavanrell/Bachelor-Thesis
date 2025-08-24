import express from "express";
import bodyParser from "body-parser";
import fetch from "node-fetch";
import Ajv from "ajv";
import addFormats from "ajv-formats"; 

import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

const app = express();
app.use(bodyParser.json());

const OLLAMA = process.env.OLLAMA_BASE_URL || "http://localhost:11434";
const MCP_COMMAND = process.env.MCP_COMMAND || "python";
const MCP_ARGS = ["-u","/app/mcp_server/mcp_server.py"]

const ajv = new Ajv({ allErrors: true, strict: false });
addFormats(ajv);

const inputSchema = {
  type: "object",
  properties: {
    search_text: { type: "string" },
    regions: { type: "array", items: { type: "string" } },
    licences: { type: "array", items: { type: "string" } },
    languages: { type: "array", items: { type: "string" } },
    libraries: { type: "array", items: { type: "string" } },
    tasks: { type: "array", items: { type: "string" } },
    pipeline_tags: { type: "array", items: { type: "string" } },
    other_tags: { type: "array", items: { type: "string" } },
    datasets: { type: "array", items: { type: "string" } },
    date_min: { type: "string", format: "date-time" },
    date_max: { type: "string", format: "date-time" },
    downloads_min: { type: "integer", minimum: 0 },
    downloads_max: { type: "integer", minimum: 0 },
    likes_min: { type: "integer", minimum: 0 },
    likes_max: { type: "integer", minimum: 0 },
    sort_field: { type: "string", enum: ["repository_id","created_at","downloads","likes"], default: "repository_id" },
    sort_order: { type: "string", enum: ["asc","desc"], default: "asc" },
    limit: { type: "integer", minimum: 1, default: 10 },
    offset: { type: "integer", minimum: 0, default: 0 }
  }
};

const validateInput = ajv.compile(inputSchema);

const transport = new StdioClientTransport({
  command: "node",
  args: ["/app/mcp_server/mcpServer.js"]
});

const client = new Client(
  {
    name: "chatbot-client",
    version: "1.0.0"
  }
);
console.log("About to connect to ", transport)
await client.connect(transport);
console.log("✅ Connected to MCP");
const { tools } = await client.listTools();
console.log("🧰 Tool names:", tools.map(t => t.name));

const r = await client.callTool("echo", { msg: "hi" });
console.log(r);

// // (b) Now the test call
// const testResult = await client.callTool("search_models", {
//   downloads_min: 100,
//   sort_field: "downloads",
//   sort_order: "desc",
//   limit: 3
// });
// console.log("🧪 Test tool result:", testResult);

const buildJsonPrompt = (userText) => `
You are a strict JSON generator. Given the user's request, respond with valid JSON that matches this schema:

{"tool":"search_models","input":{...}}

Schema:
${JSON.stringify(inputSchema)}

Rules:
- Output ONLY the JSON. No preamble, no explanation.
- No markdown formatting.
- "input" must include only relevant fields.
- Dates must be in ISO 8601 format.
- Language is spoken language, not programing language
- DO NOT include triple backticks or any surrounding text.

User request:
${userText}
`;

async function askOllama(prompt, model="llama3.2:3b") {
  const body = {
    model,
    prompt,
    options: { temperature: 0.2 },
    stream: false
  };

  console.log("📤 Sending prompt to Ollama:\n", prompt);

  const r = await fetch(`${OLLAMA}/api/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body)
  });

  const data = await r.json().catch((err) => {
    console.error("❌ Error parsing JSON:", err);
    return {};
  });

  console.log("📥 Raw response from Ollama:\n", data);

  return data.response;
}

app.post("/chat", async (req, res) => {
  const userMessage = String(req.body.message ?? "");
  try {
    const raw = await askOllama(buildJsonPrompt(userMessage));
    console.log("LLM RAW RESPONSE:\n", raw);
    let call;
    try { call = JSON.parse(raw); }
    catch { return res.status(400).json({ error: "LLM did not return a valid JSON.", raw }); }

    if (call?.tool !== "search_models" || typeof call?.input !== "object") {
      return res.status(400).json({ error: "Unexpected JSON Output.", call });
    }
    if (!validateInput(call.input)) {
      return res.status(400).json({ error: "Invalid Input for the tool.", details: validateInput.errors, input: call.input });
    }

    console.log("📣 About to call tool with input:", call.input);
    const result = await client.callTool("search_models", call.input);
    console.log("✅ Received result:", result);
    return res.json({ result });
  } catch (e) {
    console.error(e);
    return res.status(500).json({ error: "Internal error." });
  }
});

app.get("/mcp/health", async (_req, res) => {
  try {
    const { tools } = await client.listTools();
    res.json({ ok: true, tools });
  } catch (e) {
    console.error(e);
    res.status(500).json({ ok: false, error: String(e) });
  }
});

app.listen(3001, () => console.log("Host ready in port :3001"));