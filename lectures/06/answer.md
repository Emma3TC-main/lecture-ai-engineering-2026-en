# Lecture 06 Answers

## Exercises

### STEP 1 — Tool Discovery

I compared the tools exposed by the original learning agent and the MCP-based agent.

The original agent (`app.agent`) exposed the directly registered `search_materials` tool.

The MCP agent (`app.mcp_agent`) started the local glossary server with `uv run python -m app.mcp_server` and discovered the following tool:

- **Tool name:** `glossary_search_glossary`
- **Argument:** `query` (string)
- **Purpose:** Search the course glossary and retrieve definitions and related lecture information.

Both approaches expose tools to the model. However, MCP separates the server that implements the tool from the client that discovers and invokes it.

### STEP 2 — Local Glossary MCP Server

**Question:** What are the three homework levels in the AIE2026 course?

**Observed trace:**

```text
[tool call]   glossary_search_glossary({'query': 'homework levels'})
[tool return] glossary_search_glossary -> [{"term": "3 homework levels", "lecture": 1, "definition": "The structure of AIE2026 homework. There are three levels: …
[usage] input 615 tokens / output 166 tokens / model responses 2
```

**Result:** The agent successfully invoked the MCP glossary tool and used the returned definition to explain the Basic, Implementation, and Advanced levels.

The two model responses correspond to the tool-use cycle: requesting information and then generating an answer from the result.

**Observation:** The final response also made a general statement about homework grading that was not independently verified by the recorded tool trace. Successful tool execution should therefore be distinguished from the factual accuracy of the final response.

### STEP 3 — Published Fetch MCP Server

I added the published Fetch server to `app/mcp_servers.json`:

- **Command:** `uvx`
- **Package:** `mcp-server-fetch==2026.11.11`
- **Option:** `--no-readability-js`

After configuration, the agent discovered two tools: `glossary_search_glossary` and `fetch_fetch`.

**Question:** Summarize the opening of https://modelcontextprotocol.io/ in three lines of English.

**Observed trace:**

```text
[tool call]   fetch_fetch({'url': 'https://modelcontextprotocol.io/'})
[tool return] fetch_fetch -> Contents of https://modelcontextprotocol.io/:
[usage] input 2,136 tokens / output 127 tokens / model responses 2
```

**Result:** The Fetch server retrieved external documentation. The HTTP log showed successful `robots.txt` requests, a 307 redirect, and a final HTTP 200 response. The agent summarized the retrieved content in three lines.

**Observation:** The externally supplied Fetch tool description included statements about the agent's internet access and behavior. Although no harmful behavior was observed, this illustrates why tool descriptions from external servers must be reviewed and should not be treated as higher-priority instructions.

### STEP 4 — Remote AWS Knowledge MCP Server

I connected the MCP agent to the remote endpoint:

`https://knowledge-mcp.global.api.aws`

The agent discovered **seven tools across three configured MCP servers**: Glossary, Fetch, and AWS Knowledge.

**Question:** Search the AWS documentation and explain Amazon S3 versioning in two lines.

**Observed trace from the second execution:**

```text
[tool call]   aws_aws___search_documentation({'topics': ['general'], 'search_phrase': 'Amazon S3 versioning overview'})
[tool return] aws_aws___search_documentation -> {'content': {'result': [{'rank_order': 1, 'title': 'Amazon S3 FAQs', 'context': '#### What is Versioning?\n\nVersioning …
[usage] input 6,253 tokens / output 92 tokens / model responses 2
```

**Result:** The agent invoked the remote AWS documentation search tool and received information about Amazon S3 versioning. Its final answer explained how object versions help recover from accidental overwrites or deletions.

I executed the same question twice:

| Metric | First execution | Second execution |
|---|---:|---:|
| Input tokens | 6,253 | 6,253 |
| Output tokens | 94 | 92 |
| Model responses | 2 | 2 |
| Successful AWS tool call | Yes | Yes |

Both responses were consistent in their main explanation, although their wording differed slightly. Two executions are insufficient for statistical conclusions about response stability.

The second execution overwrote the local log file, but both outputs were recorded during the experiment.

**Observation:** Both final answers appended "Lecture 1" even though the question referred to external AWS documentation. This suggests that the agent's general instruction to end answers with a lecture reference may be inappropriate for some external-information queries.

### Exercise Conclusions

The laboratory successfully demonstrated three MCP integration approaches:

1. **Local server:** The agent launched the glossary MCP server through `uv` using stdio.
2. **Published server:** The agent launched the Fetch MCP server through `uvx`, without directly implementing its tools.
3. **Remote server:** The agent connected to AWS Knowledge through an HTTPS endpoint.

In each case, I checked tool discovery, actual invocation, returned information, and the resulting model answer.

The experiments also highlighted practical considerations: external tool descriptions require scrutiny, model responses may contain unsupported claims, and general agent instructions can become inappropriate when tools access unrelated information.

The CLI abbreviates tool-return content, so the displayed traces do not reproduce the complete responses from the servers.

**Environment:** GitHub Codespaces, Python 3.14.2, Pydantic AI 2.57.0, and `gemini-3.5-flash-lite`.

**Baseline validation:** `65 passed, 1 warning` before modifying the MCP server for Homework.

---

## Homework

<!-- Complete the homework only after implementing and verifying the selected levels. -->

- **Level attempted (Basic / Implementation / Advanced):** Pending
- **What you did:** Pending
- **Results:** Pending
- **Observations and questions:** Pending