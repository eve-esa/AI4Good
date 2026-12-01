# Hands-on with EVE

Two notebooks for a 40-minute hands-on on [EVE, the Earth Virtual Expert](https://eve.philab.esa.int/). The first calls the EVE API. The second builds an agent on the EVE model and shows how a tool joins the community registry.

[Notebooks](#notebooks) · [Quick start](#quick-start) · [A server for the registry](#a-server-for-the-registry) · [EVE](#earth-virtual-expert-eve)

## Notebooks

| Notebook | What it does |
|---|---|
| [`notebooks/01_disaster_response.ipynb`](notebooks/01_disaster_response.ipynb) | The EVE HTTP API. A public API key, `gdacs` and `effis`, a streamed answer, and a trace of each tool call. |
| [`notebooks/02_eve_for_developers.ipynb`](notebooks/02_eve_for_developers.ipynb) | A Deep Agents harness on the EVE model. The hosted `geocode` server, the `other-side` skill, and the files a registry pull request needs. |

The API base is `https://staging.eve-chat.chat/api`. Interactive docs: [https://staging.eve-chat.chat/api/docs](https://staging.eve-chat.chat/api/docs).

## Quick start

Python 3.11 or newer. The second notebook pins its own packages in the first code cell.

```bash
git clone https://github.com/eve-esa/AI4Good.git
cd AI4Good
python3 -m venv .venv && source .venv/bin/activate
pip install python-dotenv requests
```

Create a key in the staging app: [https://staging.eve-chat.chat](https://staging.eve-chat.chat), profile menu, Settings, then **API keys**. Put it in `.env` at the repository root. The notebooks read that file. Do not commit it.

```text
EVE_API_KEY=eve_...
```

Open the notebooks from this folder so `trace_view.py` and `skills/` resolve.

```bash
jupyter lab
```

`compute_metrics` on the `effis` server needs a Copernicus Data Space client saved on the same account, under Settings, then Toolkits. The notebook walks through that. The client id and secret stay on the account. They are not in this repository.

## A server for the registry

`servers/my-server/` is the FastMCP skeleton from the [contributing guide](https://github.com/eve-esa/mcp-tool-registry/blob/main/CONTRIBUTING.md). One folder, one pull request, against [eve-esa/mcp-tool-registry](https://github.com/eve-esa/mcp-tool-registry).

- The [MCP handbook](https://github.com/eve-esa/mcp-tool-registry/blob/main/docs/mcp-handbook.ipynb) is what a server is.
- Servers already in the registry include [`geocode`](https://github.com/eve-esa/mcp-tool-registry/tree/main/servers/geocode), [`gdacs`](https://github.com/eve-esa/mcp-tool-registry/tree/main/servers/gdacs), and [`effis`](https://github.com/eve-esa/mcp-tool-registry/tree/main/servers/effis).

`skills/other-side/` is the skill the second notebook runs. It is not published by the registry. The registry publishes the server.

## Earth Virtual Expert (EVE)

**Earth Virtual Expert (EVE)** aims to advance the use of Large Language Models within the Earth Observation and Earth Science community.

- Website: https://eve.philab.esa.int/
- Hugging Face: https://huggingface.co/eve-esa
- Other repositories: https://github.com/eve-esa

## Funding

This project is supported by the European Space Agency (ESA) Φ-lab through the Large Language Model for Earth Observation and Earth Science project, as part of the Foresight Element within FutureEO Block 4 programme.

## Citation

If you use EVE in academic or research settings, please cite:

```bibtex
@misc{atrio2026evedomainspecificllmframework,
      title={{EVE}: A Domain-Specific {LLM} Framework for Earth Intelligence},
      author={Àlex R. Atrio and Antonio Lopez and Jino Rohit and Yassine El Ouahidi and Marcello Politi and Vijayasri Iyer and Umar Jamil and Sébastien Bratières and Nicolas Longépé},
      year={2026},
      eprint={2604.13071},
      archivePrefix={arXiv},
      primaryClass={cs.CL},
      url={https://arxiv.org/abs/2604.13071},
}
```
