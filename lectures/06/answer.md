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

- **Environment:** GitHub Codespaces, Python 3.14.2, Pydantic AI 2.57.0, and `gemini-3.5-flash-lite`.

**Baseline validation:** `65 passed, 1 warning` before modifying the MCP server for Homework.

---

## Homework

**Highest level completed:** Advanced

I completed the Basic and Implementation assignments before extending the Advanced research with a practical interoperability experiment using Codex CLI. The work was conducted in GitHub Codespaces on the `lec06` branch.

### 1. Basic — Publishing an Additional MCP Tool

I modified only `app/mcp_server.py` to expose the existing `get_lecture_summary` function:

```python
server.tool()(tools.get_lecture_summary)
```

I did not modify the MCP client or its configuration for this task.

After restarting the agent, the number of available tools increased from seven to eight, including `glossary_get_lecture_summary`.

For the question "What will we learn in Lecture 02?", the agent called:

```text
[tool call] glossary_get_lecture_summary({'lecture': 2})
[tool return] glossary_get_lecture_summary -> # Lecture 02 Fine-Tuning and LoRA
[usage] input 5,774 tokens / output 372 tokens / model responses 2
```

The tool returned the lecture summary, and the model explained the main subjects, including SFT, PEFT, LoRA, QLoRA, quantization, and overfitting.

This confirmed that an MCP client can discover a newly published server-side tool without changing its own source code.

The existing test suite passed: **65 tests passed, one dependency deprecation warning**.

### 2. Implementation — Quiz Tool and Invalid Arguments

I reused the `make_quiz` functionality developed in Lecture 03 and published it through the MCP server.

The new wrapper validates the requested lecture number against the available glossary entries. For unsupported lecture numbers, it returns a corrective message rather than raising an exception or generating an unsupported quiz.

The server then exposed nine tools across the configured MCP connections.

**Valid case — Lecture 02**

```text
[tool call] glossary_make_quiz({'lecture': 2})
[tool return] glossary_make_quiz -> {"question": "What does Overfitting mean?", ...}
[usage] input 5,579 tokens / output 166 tokens / model responses 2
```

The tool returned a valid practice question and answer about overfitting.

**Invalid case — Lecture 99**

```text
[tool call] glossary_make_quiz({'lecture': 99})
[tool return] glossary_make_quiz -> Cannot create a quiz for Lecture 99: this lecture has no available glossary entries.
[usage] input 5,572 tokens / output 84 tokens / model responses 2
```

The server also supplied the available lecture numbers: 01, 02, 03, 04, and 06. These represent lectures with glossary entries available to this tool, not necessarily every lecture for which course materials exist.

The invalid request appeared as a normal `[tool return]`, not a `[tool error]`. The model used the returned message to explain the problem and suggest valid inputs. An exception-based alternative was not executed in this experiment.

I added three automated tests covering MCP tool publication, invalid lecture handling, and the JSON structure of a valid quiz.

**Final validation: 68 tests passed, one dependency deprecation warning.**

### 3. Advanced — MCP Configuration Research and Interoperability

- **Software selected:** OpenAI Codex CLI
- **Version tested:** 0.172.0
- **Research date:** November 29, 2026
- **Environment:** GitHub Codespaces

I investigated the official Codex MCP configuration documentation and compared it with the course's `app/mcp_servers.json`.

#### 3.1 Configuration comparison

| Aspect | Course MCP client | Codex CLI |
|---|---|---|
| Configuration format | JSON | TOML |
| Configuration location | `app/mcp_servers.json` | `~/.codex/config.toml` or trusted project configuration |
| Server declaration | `mcpServers` | `mcp_servers` |
| Local process | `command` and `args` | `command` and `args` |
| Remote server | `url` | `url` |
| Configuration scope | Application configuration | User or trusted project |
| Registration method | Edit JSON | `codex mcp add` or edit TOML |
| Tool management | Agent-side MCP toolsets | Codex MCP configuration and tool controls |

The key difference is configuration and management, rather than the MCP tools themselves. Both clients support launching local MCP servers through stdio.

Codex also documents options for environment variables, tool restrictions, approval policies, and timeouts. These options were researched but were not all experimentally tested.

#### 3.2 Actual Codex setup

I installed Codex CLI inside the Codespace and authenticated it using ChatGPT.

I registered the existing course server using:

```bash
codex mcp add aie2026-glossary -- \
  uv --directory /workspaces/lecture-ai-engineering-2026-en \
  run python -m app.mcp_server
```

The command registered an enabled stdio MCP server. Codex reported the connection as successful and discovered three tools:

- `search_glossary`
- `get_lecture_summary`
- `make_quiz`

No modifications to the MCP server implementation were required for Codex.

#### 3.3 Interoperability experiment — Valid request

Using Codex CLI in read-only mode, I requested the Lecture 02 summary directly through the connected MCP server.

Observed call:

```text
aie2026-glossary.get_lecture_summary
{"lecture": 2}
```

**Result:** Succeeded (`isError: false`).

The server returned "Lecture 02 — Fine-Tuning and LoRA", including topics such as pretraining, SFT, PEFT, LoRA, QLoRA, quantization, validation, and overfitting.

This reproduced the successful tool behavior previously observed through the course's Pydantic AI client.

#### 3.4 Interoperability experiment — Invalid request

I then instructed Codex to call `make_quiz` with `lecture=99`.

Observed call:

```text
aie2026-glossary.make_quiz
{"lecture": 99}
```

**Result:** Normal corrective result (`isError: false`).

The server returned:

> Cannot create a quiz for Lecture 99: this lecture has no available glossary entries. Choose an available lecture number: 01, 02, 03, 04, 06.

Codex received the message and correctly reported that the invalid argument had been handled without a tool execution error.

This matched the behavior observed through Pydantic AI.

#### 3.5 Discussion and limitations

These experiments demonstrate that the same MCP server could be discovered and used by two different clients, with consistent behavior for the tested valid and invalid requests.

The observed interoperability did not require adapting the underlying Python tool functions or MCP server code.

However, the experiment does not establish universal compatibility across MCP clients, transports, authentication methods, or tool types. It was limited to one local stdio server and two functional scenarios.

The two clients also use different models, instructions, and execution environments. Therefore, their response quality, latency, and token consumption should not be compared directly as if the model conditions were controlled.

The additional Codex experiment extends the official Advanced assignment from documentation research to a practical compatibility check while preserving the original assignment's focus on configuration differences.

### 4. Overall Conclusions

The Lecture 06 work demonstrated how MCP separates tool implementations from their clients. Basic showed dynamic server-side tool publication; Implementation showed how a corrective result reaches the model; and Advanced demonstrated practical use of the same server from Pydantic AI and Codex CLI.

The most important lesson was that interoperability should be verified through actual tool calls, not inferred solely from configuration compatibility or successful server registration.

The observations also reinforced the importance of reviewing externally supplied tool descriptions, validating arguments, and distinguishing normal tool results from execution errors.

### 5. References

Official documentation consulted November 29, 2026:

- OpenAI. *Codex — Model Context Protocol*. https://developers.openai.com/codex/mcp
- OpenAI. *Codex — Configuration basics*. https://developers.openai.com/codex/config-basic
- OpenAI. *Codex — Configuration reference*. https://developers.openai.com/codex/config-reference
- Model Context Protocol. *Official documentation*. https://modelcontextprotocol.io/