# AGENTS.md

Hands-on materials for Antonio's slot in this talk. Copy from the two notebooks below. Do not invent APIs, datasets, demos, or a publish flow.

Nicolas and Àlex own the first two slots. This repo is only Antonio's 40 minutes.

## Talk

| Speaker | Slot | Time |
| --- | --- | --- |
| Nicolas | Introduction to EVE, agentic AI in EO, and ESA philab | 15 min |
| Àlex | EVE platform overview and live demo of the web app | 25 min |
| Antonio | Hands-on, two parts | 40 min |
| All | Q&A | 10 min |

Antonio, part 1 (20 min). Using EVE via API: a disaster-response notebook that uses GDACS and EFFIS data with a public API key, and shows how EVE gives traceable answers with citations.

Antonio, part 2 (20 min). EVE for developers: a mini LangGraph tutorial that plugs EVE's MCP server into an agent, and shows how to contribute a tool to the community registry.

The notebooks for those two slots are in this repo:

- `notebooks/01_disaster_response.ipynb`
- `notebooks/02_eve_for_developers.ipynb`

The local tool the second notebook runs is `servers/my-server/` (the registry skeleton). Do not add a skill section.

## Sources

Copy from these. Do not rewrite them from memory. The two notebooks above are the talk artifacts. The paths below are where they were copied from.

1. `/Users/antoniolopez/Desktop/Nasa book/earthrise-eo-agents/LLM_Agents_for_EO_Notebook.ipynb`
   Wildfire notebook: EFFIS, Nominatim, CDSE Sentinel-2, SerpAPI, FastMCP, a LangGraph ReAct agent, then a multi-agent graph. Local tools, not the EVE HTTP API. Sibling server: `effis/server.py` and `effis/README.md` in that repo.
2. `/Users/antoniolopez/pischool/chat-system-debug/eve_agentic_onboard.ipynb`
   EVE agentic API walkthrough. This talk uses sections 0–4 only.
3. `/Users/antoniolopez/Desktop/pischool/mcp-tool-registry/CONTRIBUTING.md`
   How a tool joins the registry. The ten steps and the FastMCP skeleton. Do not invent a publish API.

When the two notebooks disagree, the EVE notebook wins for anything that calls EVE. The Earthrise notebook wins for how a local EFFIS tool and a teaching ReAct loop are written.

## Part 1 — EVE via API

Build this from `eve_agentic_onboard.ipynb` sections 0–2. Attach the hosted servers named `gdacs` and `effis`. A captured `GET /mcp-servers` listing in that notebook already includes both:

- `gdacs` — GDACS, UN and European Commission disaster information.
- `effis` — European Forest Fire Information System: burnt-area records for a location or time window.

Do not write a new GDACS or EFFIS client. Part 1 calls EVE. The Earthrise notebook is the explanation of what EFFIS returns, not the client for this part.

API facts from that notebook, keep them:

- Base: `https://staging.eve-chat.chat/api`. `POST /login` is gone.
- Key: `EVE_API_KEY`, an opaque `eve_…` token. Send `Authorization: Bearer …`. Same value is the OpenAI `api_key` for `/v1`. Create it in the staging web app: [https://staging.eve-chat.chat](https://staging.eve-chat.chat), profile menu, Settings, then **API keys** at `/settings/api-keys`. The raw token is shown once. Do not commit a key. The talk's "public API key" is this token, supplied at runtime. Screenshots for that walkthrough are `diagrams/api_key_1.png`, `diagrams/api_keys_2.png`, `diagrams/api_key_3.png`, and `diagrams/api_key_4.png`. Mask the token in the reveal shot.
- Sanity check: `GET /users/me`.
- Server names: `GET /mcp-servers`. Body is `{"data": [...], "meta": {...}}`. Pass `name` values in `public_mcp_servers`. A name that is not enabled is silently dropped.
- Flow: `POST /conversations` with `{"name": ...}`, then `POST /conversations/{id}/generate-agentic`.
- `GenerationRequest` fields used in the notebook: `query`, `temperature` (default in the helper `0.1`; OpenAPI default noted as `0.0`), `max_new_tokens` (helper `8192`; OpenAPI default noted as `100000`), `public_mcp_servers`, optional `agent` (`react` or `simple`), optional `llm_type`, optional `custom_model_id` (overrides `llm_type`).
- Response the notebook prints: `answer`, then each `trace` step (`role`, `latency_s`, `tool_calls` with `name` and `args`, or the tool `name` and a short `content`). One call, with `public_mcp_servers` `gdacs` and `effis`. Do not also add the streaming route.
- Models: `GET /models`. Platform rows in a captured output: EVE-Instruct `llm_type=eve_jsc`, Mistral Small `fallback`, Mistral Large 4 `jsc_large`. Omit `llm_type` to keep EVE-Instruct. The notebook prints this list as a preview.
- Swagger: `https://staging.eve-chat.chat/api/docs`. `/v1` routes are middleware and are not listed there.
- Pass only the MCP servers the question needs.

`notebooks/01_disaster_response.ipynb` starts with Setup (the key screenshots, the Copernicus client saved under Settings → Toolkits for `effis`, install, config). `compute_metrics` is the EFFIS tool that needs that client. `get_effis_burnt_areas` does not. Do not put `CDSE_CLIENT_ID` or `CDSE_CLIENT_SECRET` in the notebook or in `.env`. The platform stores them on the account that owns the API key. The Copernicus signup shots are `diagrams/cdse_home.png`, `diagrams/cdse_first_step.png`, `diagrams/cdse_register.png`, `diagrams/cdse_dashboard.png`, `diagrams/cdse_create_auth.png`, `diagrams/cdse_auth_name.png`, and `diagrams/cdse_credentials_created.png`, copied from the Earthrise notebook. The client id and secret in the last shot stay masked. The saved Toolkits page is `diagrams/add_credentials.png`. The opening is the EVE project, the team, and the partners, with no timeline. Part I, "Generation", is the chat diagram (`diagrams/eve_chat.png`), `GET /models`, `GET /v1/models`, and one `POST /v1/chat/completions` call. The generation table lists `generate-agentic`, `stream-generate-agentic`, and `POST /v1/chat/completions`. Do not run the streaming route in this notebook. Part II, "MCP tools", is `GET /mcp-servers`. "Asking about a wildfire" is one blocking `generate-agentic` call and the trace. A `tools` array on `/v1/chat/completions` is rejected. Do not send one. `notebooks/02_eve_for_developers.ipynb` runs Setup, then Part I "From LLMs to Agents", Part II "Connecting a Hosted MCP Server", Part III "Contributing to the Tool Registry", and a Summary. The blocking response has no `citations` field. Do not add one. `documents` on that response are the passages, when the agent retrieved any.

Part 1 install line from the EVE notebook, for the API half: `python-dotenv` and `requests`. Do not pull the Earthrise Colab stack into this part.

## Part 2 — EVE for developers

The talk notebook is `notebooks/02_eve_for_developers.ipynb`. It follows `eve_agentic_onboard.ipynb` sections 3–4. It does not include section 5, `deepagents`, or a skill. Use Earthrise sections II and III only when the teaching needs the local-tool story (wrap a Python function, FastMCP, ReAct). Do not merge the two into one stack.

EVE model call (section 3):

- `EVE_OPENAI_BASE_URL` is `{BASE_URL}/v1`.
- Model id from `GET /v1/models`. Captured ids: `eve/eve-esa/EVE-Instruct`, and a second JSC id for EVE-Instruct. Notebook default: `eve/eve-esa/EVE-Instruct`.
- `ChatOpenAI(base_url=..., api_key=EVE_API_KEY, model=EVE_MODEL)`. This path is one stateless call. No conversation, no MCP.
- CloudFront answers `/v1/chat/completions` with brotli and omits `Content-Encoding`. The notebook forces `Accept-Encoding: identity` on both the sync and async httpx clients. Keep that.

LangGraph plus remote MCP (section 4). Constraints the notebook states, keep them:

- Hosted server in the example is `geocode`. Its `GET /mcp-servers` row has a `streamable_http` URL. `MultiServerMCPClient` loads the tools. Direct call in the notebook: `geocode_place` with `{"place_name": "Huntsville, Alabama"}`.
- EVE does not speak the OpenAI tool protocol on `/v1/chat/completions`.
- A `tools` array on that route returns HTTP 500. The agent lists tools in the system prompt. `EveChatOpenAI.bind_tools` is a no-op.
- Tool calls arrive as text: `[TOOL_CALLS]tool_name{json}`. Mistral Large writes `[TOOL_CALLS]name[ARGS]{json}`. LangGraph runs a tool only when `AIMessage.tool_calls` is set, so the middleware parses that text.
- A follow-up turn must not send OpenAI `role=tool` messages. Those return HTTP 500. The middleware rewrites tool results as a user message.
- Agent entry point in this notebook: `langchain.agents.create_agent`, not a hand-built `StateGraph`. Earthrise section III is the hand-built ReAct graph. Do not replace one with the other.

Pins from the EVE notebook for sections 3–4:

```text
python-dotenv requests httpx langchain-openai
"langchain>=1.4.7,<2" "langgraph>=1.2.12,<1.3" "langgraph-prebuilt>=1.0.8"
langchain-mcp-adapters
```

Do not add `deepagents`. Earthrise pins are different (`mcp[cli]>=1.24.0,<2`, `fastmcp>=3.4,<4`, `langchain-classic`). The local server's `requirements.txt` copies the registry skeleton (`mcp[cli]>=1.2.0`). The notebook install caps `mcp` below 2, because MCP 2.0 dropped `mcp.shared.context.RequestContext` and `langchain-mcp-adapters` still imports it.

Community registry. Follow `CONTRIBUTING.md` in `eve-esa/mcp-tool-registry`. The notebook copies those ten steps and the FastMCP skeleton into `servers/my-server/`. The last cells attach that local stdio server and the hosted `geocode` server to one `MultiServerMCPClient`. The question must call `my_tool` and `geocode_place`. Do not invent a second publish API.

## Do not

- Invent a GDACS client, a citation JSON shape, a skill, or a registry publish API.
- Commit `EVE_API_KEY`, CDSE client id or secret, or a SerpAPI key. Earthrise reads `CDSE_CLIENT_ID` and `CDSE_CLIENT_SECRET` from the environment.
- Change `BASE_URL` off `https://staging.eve-chat.chat/api` unless Antonio says so.
- Build slides or a demo for Nicolas or Àlex.
- Treat the Earthrise local shapefile server as the EFFIS path for part 1. Part 1 uses the hosted name `effis`.
