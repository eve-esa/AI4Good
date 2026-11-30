"""Notebook view of a ReAct trace.

Same cards as the phi-innovation tour
(https://github.com/eve-esa/phinnovation, Agentic_EVE.ipynb)
and the hackathon loader ``agentic_eo.trace``.

JSON is a tree of ``details`` elements. Each key is a summary you can click.
Values are coloured spans in a div, not inside ``pre``, so a notebook HTML
sanitizer does not flatten the colour or the disclosure.
"""

from __future__ import annotations

import ast as _ast
import html
import json
from typing import Any

_STEP_STYLES = {
    "agent": {
        "bg": "#f5f3ff",
        "rail": "#7c3aed",
        "pill_bg": "#ede9fe",
        "pill_fg": "#5b21b6",
        "title": "Agent step",
        "sub": "Plans the next action or writes the final reply.",
        "gantt": "#7c3aed",
    },
    "tools": {
        "bg": "#ecfeff",
        "rail": "#0891b2",
        "pill_bg": "#cffafe",
        "pill_fg": "#155e75",
        "title": "Tool execution",
        "sub": "Runs one tool and returns its payload.",
        "gantt": "#0891b2",
    },
}
_DEFAULT_STYLE = {
    "bg": "#f8fafc",
    "rail": "#64748b",
    "pill_bg": "#f1f5f9",
    "pill_fg": "#475569",
    "title": "Step",
    "sub": "",
    "gantt": "#94a3b8",
}

_BOX = (
    "margin:0;padding:0.45rem 0.65rem;background:#ffffff;color:#1e293b;"
    "border:1px solid #e2e8f0;border-radius:0 6px 6px 0;font-size:0.75rem;"
    "line-height:1.45;font-family:ui-monospace,SFMono-Regular,Consolas,monospace;"
    "color-scheme:light"
)
_DETAILS = "background:#ffffff;color:#1e293b;color-scheme:light"
_LBL = (
    "font-size:0.65rem;text-transform:uppercase;letter-spacing:0.07em;color:#64748b;"
    "display:block;margin:0.55rem 0 0.2rem"
)
_CODE = (
    "background:#f1f5f9;padding:1px 5px;border-radius:4px;font-size:0.78rem;color:#1e293b;"
    "font-family:ui-monospace,SFMono-Regular,Consolas,monospace"
)
_KEY = "color:#6d28d9;font-weight:600;cursor:pointer"
_STR = "color:#15803d"
_NUM = "color:#c2410c"
_KW = "color:#0e7490;font-weight:600"


def _as_payload(result: Any) -> dict:
    if isinstance(result, dict):
        return result
    return {
        "query": getattr(result, "query", ""),
        "answer": getattr(result, "answer", str(result)),
        "trace": list(getattr(result, "trace", []) or []),
        "metadata": getattr(result, "metadata", None) or {},
    }


def _escape(value: Any) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=True)


def _step_kind(step: dict) -> str:
    """Cards are agent or tools. The API names the model node ``model``."""
    node = (step.get("node") or "").lower()
    if node in {"agent", "model"} or node.endswith(".agent") or node.endswith(".model"):
        return "agent"
    if node == "tools" or node.endswith(".tools"):
        return "tools"
    if step.get("tool_calls"):
        return "agent"
    if (step.get("role") or "").lower() == "tool":
        return "tools"
    return node or "step"


def _loads_once(text: str) -> Any:
    """Parse one JSON document or Python literal. ``None`` when ``text`` is neither."""
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = stripped.split("\n", 1)[-1]
        if stripped.endswith("```"):
            stripped = stripped[: stripped.rfind("```")]
        stripped = stripped.strip()
    for loader in (json.loads, _ast.literal_eval):
        try:
            return loader(stripped)
        except Exception:
            continue
    return None


def _json_spans(text: str) -> list[tuple[int, int, Any]]:
    """JSON values embedded in ``text``. The surrounding characters stay with the caller."""
    spans: list[tuple[int, int, Any]] = []
    index = 0
    length = len(text)
    while index < length:
        if text[index] not in "{[":
            index += 1
            continue
        try:
            value, end = json.JSONDecoder().raw_decode(text, index)
        except Exception:
            index += 1
            continue
        if end <= index:
            index += 1
            continue
        spans.append((index, end, value))
        index = end
    return spans


def _unwrap_json(value: Any, *, depth: int = 0) -> Any:
    """Decode JSON that a tool stored as a string, including a string inside a string."""
    if depth > 6:
        return value
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped or stripped[0] not in '{["\'':
            return value
        parsed = _loads_once(stripped)
        if parsed is None or parsed is value or parsed == stripped:
            return value
        return _unwrap_json(parsed, depth=depth + 1)
    if isinstance(value, dict):
        return {key: _unwrap_json(item, depth=depth + 1) for key, item in value.items()}
    if isinstance(value, list):
        return [_unwrap_json(item, depth=depth + 1) for item in value]
    return value


def _parse_json(raw: Any) -> tuple[Any, bool]:
    """Return ``(value, is_json)``. Strings that are JSON or a Python repr are parsed."""
    if raw is None:
        return None, False
    if isinstance(raw, str):
        if not raw.strip():
            return "", False
        parsed = _loads_once(raw)
        if parsed is None:
            return raw, False
        raw = _unwrap_json(parsed)
    if (
        isinstance(raw, list)
        and raw
        and all(isinstance(item, dict) and item.get("type") == "text" for item in raw)
    ):
        joined = "\n".join(item.get("text", "") if isinstance(item.get("text"), str) else json.dumps(item.get("text")) for item in raw)
        parsed, is_json = _parse_json(joined)
        return (parsed, is_json) if is_json else (joined, False)
    if isinstance(raw, (dict, list)):
        return _unwrap_json(raw), True
    if isinstance(raw, str):
        return raw, False
    return raw, False


def _leaf(value: Any) -> str:
    if isinstance(value, str):
        return f'<span style="{_STR}">{_escape(json.dumps(value, ensure_ascii=False))}</span>'
    if isinstance(value, bool):
        return f'<span style="{_KW}">{str(value).lower()}</span>'
    if value is None:
        return f'<span style="{_KW}">null</span>'
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return f'<span style="{_NUM}">{_escape(value)}</span>'
    return _escape(value)


def _size_hint(value: Any) -> str:
    if isinstance(value, dict):
        return f" · {len(value)} fields"
    if isinstance(value, list):
        return f" · {len(value)} items"
    if isinstance(value, str) and len(value) > 80:
        return f" · {len(value)} chars"
    return ""


def _json_tree(value: Any, *, depth: int) -> str:
    """One clickable key per object field or array item. Every node starts closed."""
    if isinstance(value, dict):
        if not value:
            return '<span style="color:#475569">{}</span>'
        rows = []
        for key, item in value.items():
            key_html = (
                f'<span style="{_KEY}">{_escape(json.dumps(key, ensure_ascii=False))}</span>'
            )
            nested = _as_json(item)
            hint = _escape(_size_hint(nested))
            if isinstance(nested, (dict, list)) or (isinstance(nested, str) and len(nested) > 180):
                rows.append(
                    f'<details style="margin:0.05rem 0;{_DETAILS}">'
                    f'<summary style="cursor:pointer;{_DETAILS}">{key_html}'
                    f'<span style="color:#94a3b8;font-weight:500">{hint}</span></summary>'
                    f'<div style="margin-left:1rem">{_json_tree(nested, depth=depth + 1)}</div>'
                    "</details>"
                )
            else:
                rows.append(f"<div>{key_html}: {_leaf(nested)}</div>")
        return "".join(rows)
    if isinstance(value, list):
        if not value:
            return '<span style="color:#475569">[]</span>'
        rows = []
        for index, item in enumerate(value):
            key_html = f'<span style="{_NUM};cursor:pointer">{index}</span>'
            nested = _as_json(item)
            hint = _escape(_size_hint(nested))
            if isinstance(nested, (dict, list)) or (isinstance(nested, str) and len(nested) > 180):
                rows.append(
                    f'<details style="margin:0.05rem 0;{_DETAILS}">'
                    f'<summary style="cursor:pointer;{_DETAILS}">{key_html}'
                    f'<span style="color:#94a3b8;font-weight:500">{hint}</span></summary>'
                    f'<div style="margin-left:1rem">{_json_tree(nested, depth=depth + 1)}</div>'
                    "</details>"
                )
            else:
                rows.append(f"<div>{key_html}: {_leaf(nested)}</div>")
        return "".join(rows)
    if isinstance(value, str) and len(value) > 180:
        return (
            f'<details style="margin:0.05rem 0;{_DETAILS}">'
            f'<summary style="cursor:pointer;{_DETAILS};color:#15803d">text · {len(value)} chars</summary>'
            f'<div style="white-space:pre-wrap;margin-left:1rem">{_escape(value)}</div>'
            "</details>"
        )
    return _leaf(value)


def _as_json(value: Any) -> Any:
    """A string that holds JSON becomes that JSON. Anything else stays as it is."""
    if not isinstance(value, str):
        return value
    parsed, is_json = _parse_json(value)
    return parsed if is_json else value


def _json_block(raw: Any, border: str) -> str:
    value, is_json = _parse_json(raw)
    if not is_json:
        return f'<div style="{_BOX};border-left:3px solid {border};white-space:pre-wrap">{_escape(value)}</div>'
    return (
        f'<div style="{_BOX};border-left:3px solid {border}">'
        f"{_json_tree(value, depth=0)}</div>"
    )


def _json_tree_box(value: Any) -> str:
    return (
        f'<div style="{_BOX};border-left:3px solid #0891b2;margin-top:0.35rem">'
        f"{_json_tree(value, depth=0)}</div>"
    )


def _original_text(raw: Any) -> str | None:
    """The tool text as returned. ``None`` when the result is already a structure."""
    if isinstance(raw, str):
        return raw
    if (
        isinstance(raw, list)
        and raw
        and all(isinstance(item, dict) and item.get("type") == "text" for item in raw)
    ):
        return "\n".join(
            item.get("text", "") if isinstance(item.get("text"), str) else json.dumps(item.get("text"))
            for item in raw
        )
    return None


def _output_block(raw: Any) -> str:
    """Tool text stays whole. JSON inside that text is a second, clickable tree.

    A result that is only JSON stays a tree. A file read is not JSON, even when
    the file contains one JSON object, so the file text is shown in full.
    """
    original = _original_text(raw)
    if original is not None:
        parsed = _loads_once(original.strip()) if original.strip() else None
        if not isinstance(parsed, (dict, list)):
            trees = [_unwrap_json(value) for _start, _end, value in _json_spans(original)]
            summary = "Output · text and JSON" if trees else f"Output · {len(original)} chars"
            inner = (
                f'<div style="white-space:pre-wrap;margin-top:0.35rem">{_escape(original)}</div>'
                + "".join(_json_tree_box(tree) for tree in trees)
            )
            return (
                f'<details open style="margin-top:0.15rem;{_DETAILS}">'
                f'<summary style="cursor:pointer;font-size:0.78rem;color:#155e75;{_DETAILS}">{_escape(summary)}</summary>'
                f"{inner}</details>"
            )
        raw = parsed
    value, is_json = _parse_json(raw)
    if not is_json:
        text = "" if value is None else str(value)
        summary = f"Output · {len(text)} chars"
        inner = f'<div style="white-space:pre-wrap;margin-top:0.35rem">{_escape(text)}</div>'
    else:
        hint = _size_hint(value).lstrip(" ·") or "JSON"
        summary = f"Output · {hint}"
        inner = _json_tree_box(value)
    return (
        f'<details style="margin-top:0.15rem;{_DETAILS}">'
        f'<summary style="cursor:pointer;font-size:0.78rem;color:#155e75;{_DETAILS}">{_escape(summary)}</summary>'
        f"{inner}</details>"
    )


def _pair_tool_inputs(trace: list[dict[str, Any]]) -> dict[int, Any]:
    """Map each tools step to the args from the preceding agent tool_calls queue."""
    queue: list[tuple[Any, Any]] = []
    paired: dict[int, Any] = {}
    for index, step in enumerate(trace):
        kind = _step_kind(step)
        if kind == "agent":
            for call in step.get("tool_calls") or []:
                queue.append((call.get("name"), call.get("args")))
        elif kind == "tools":
            name = step.get("name")
            args = None
            for queued_at, (queued_name, queued_args) in enumerate(queue):
                if queued_name == name:
                    args = queued_args
                    queue.pop(queued_at)
                    break
            if args is None and queue:
                args = queue.pop(0)[1]
            paired[index] = args
    return paired


def _print_trace(payload: dict) -> None:
    trace = payload.get("trace") or []
    print(f"Query: {payload.get('query', '')}")
    if not trace:
        print("(no trace)")
        return
    inputs = _pair_tool_inputs(trace)
    for index, step in enumerate(trace):
        kind = _step_kind(step)
        latency = float(step.get("latency_s") or 0)
        if kind == "tools":
            print(f"\n[{index + 1}] tool {step.get('name')} ({latency:.2f}s)")
            if inputs.get(index) is not None:
                print("  in:", json.dumps(inputs[index], default=str)[:500])
            print("  out:", str(step.get("content") or "")[:500])
        else:
            calls = step.get("tool_calls") or []
            names = ", ".join(call.get("name", "?") for call in calls) or "final answer"
            print(f"\n[{index + 1}] agent ({latency:.2f}s) → {names}")
            content = (step.get("content") or "").strip()
            if content and not calls:
                print(content[:800])


def _render_html(payload: dict) -> tuple[str, list[tuple[str, str]]]:
    trace = payload.get("trace") or []
    query = payload.get("query", "")
    meta = payload.get("metadata") or {}
    latencies = meta.get("latencies") or {}
    total = float(latencies.get("total_latency") or 0) or sum(
        float(step.get("latency_s") or 0) for step in trace
    )

    tool_inputs = _pair_tool_inputs(trace)
    gantt_html = ""
    if total > 0:
        gantt_segs, cursor = [], 0.0
        for step in trace:
            latency = float(step.get("latency_s") or 0)
            left = 100 * cursor / total
            width = max(0.6, 100 * latency / total)
            style = _STEP_STYLES.get(_step_kind(step), _DEFAULT_STYLE)
            name = step.get("name") or ((step.get("tool_calls") or [{}])[0].get("name")) or _step_kind(step)
            tip = _escape(f"{name} · {latency:.1f}s")
            gantt_segs.append(
                f'<div title="{tip}" style="position:absolute;top:4px;bottom:4px;'
                f'left:{left:.2f}%;width:{width:.2f}%;background:{style["gantt"]};'
                f'border-radius:5px;opacity:0.8"></div>'
            )
            cursor += latency
        gantt_html = (
            '<div style="display:flex;justify-content:space-between;font-size:0.7rem;color:#94a3b8;margin-bottom:0.2rem">'
            f"<span>Timeline (by step latency)</span><span>{total:.1f}s total</span></div>"
            '<div style="position:relative;height:26px;background:#f1f5f9;border-radius:7px;'
            'border:1px solid #e2e8f0;overflow:hidden;margin-bottom:1rem">'
            + "".join(gantt_segs)
            + "</div>"
        )

    cards: list[str] = []
    cumulative = 0.0
    for index, step in enumerate(trace):
        kind = _step_kind(step)
        style = _STEP_STYLES.get(kind, _DEFAULT_STYLE)
        latency = float(step.get("latency_s") or 0)
        cumulative += latency
        role = _escape(step.get("role", ""))
        body: list[str] = []

        if kind == "agent":
            calls = step.get("tool_calls") or []
            if calls:
                names = ", ".join(
                    f'<code style="{_CODE}">{_escape(call.get("name", "?"))}</code>' for call in calls
                )
                body.append(
                    f'<p style="margin:0.25rem 0;font-size:0.81rem;color:#475569">Requesting tool(s): {names}</p>'
                )
                for call in calls:
                    args = call.get("args")
                    if args:
                        body.append(f'<span style="{_LBL}">Arguments</span>')
                        body.append(_json_block(args, "#7c3aed"))
            content = (step.get("content") or "").strip()
            if isinstance(content, str) is False:
                content = str(content)
            if content:
                body.append(
                    f'<details style="margin-top:0.4rem;{_DETAILS}"><summary style="cursor:pointer;'
                    f'font-size:0.78rem;color:#6d28d9;{_DETAILS}">Assistant message ({len(content)} chars)</summary>'
                    f'<div style="{_BOX};margin-top:0.3rem;border-left:3px solid #a78bfa;white-space:pre-wrap">'
                    f"{_escape(content)}</div></details>"
                )
            if not body:
                body.append('<p style="margin:0.2rem 0;font-size:0.81rem;color:#94a3b8">Deciding next action…</p>')
        elif kind == "tools":
            tool_name = _escape(step.get("name", "tool"))
            body.append(
                f'<p style="margin:0 0 0.3rem;font-size:0.84rem;color:#1e293b">Tool: '
                f'<code style="background:#cffafe;color:#155e75;padding:2px 8px;border-radius:5px;'
                f'font-size:0.8rem;font-family:ui-monospace,monospace">{tool_name}</code></p>'
            )
            incoming = tool_inputs.get(index)
            if incoming is not None:
                body.append(f'<span style="{_LBL}">Input — arguments passed to the tool</span>')
                body.append(_json_block(incoming, "#7c3aed"))
            body.append(f'<span style="{_LBL}">Output — value returned to the model</span>')
            body.append(_output_block(step.get("content")))
        else:
            body.append(_json_block(step, "#64748b"))

        took = f"{latency:.2f}s" if step.get("latency_s") else ""
        footer = ""
        if total > 0:
            footer = (
                f'<div style="margin-top:0.4rem;font-size:0.67rem;color:#94a3b8;'
                f'border-top:1px dashed #e2e8f0;padding-top:0.3rem">≈ {cumulative:.2f}s elapsed in trace</div>'
            )
        role_html = f'<span style="font-size:0.74rem;color:#64748b">{role}</span>' if role else ""
        cards.append(
            f'<div style="display:flex;background:{style["bg"]};border-radius:10px;overflow:hidden;'
            f'border:1px solid #e2e8f0;margin-bottom:0.6rem">'
            f'<div style="width:5px;background:{style["rail"]};flex-shrink:0"></div>'
            f'<div style="flex:1;padding:0.65rem 0.9rem 0.75rem;min-width:0">'
            f'<div style="display:flex;flex-wrap:wrap;align-items:center;gap:0.4rem;margin-bottom:0.15rem">'
            f'<span style="font-size:0.63rem;text-transform:uppercase;letter-spacing:0.08em;color:#94a3b8;font-weight:600">Step {index + 1}</span>'
            f'<span style="font-size:0.66rem;font-weight:600;padding:0.1rem 0.45rem;border-radius:999px;'
            f'border:1px solid {style["rail"]};background:{style["pill_bg"]};color:{style["pill_fg"]};'
            f'text-transform:uppercase;letter-spacing:0.04em">{_escape(kind)}</span>'
            f"{role_html}"
            f'<span style="margin-left:auto;font-weight:700;color:#b45309;font-size:0.8rem">{took}</span>'
            f"</div>"
            f'<div style="font-size:0.93rem;font-weight:600;color:#1e293b;margin:0 0 0.1rem">{style["title"]}</div>'
            f'<div style="font-size:0.77rem;color:#64748b;margin-bottom:0.4rem">{style["sub"]}</div>'
            + "".join(body)
            + footer
            + "</div></div>"
        )

    present = {_step_kind(step) for step in trace}
    legend = '<div style="display:flex;gap:1rem;flex-wrap:wrap;margin-bottom:0.75rem">'
    for label, style in _STEP_STYLES.items():
        if label not in present:
            continue
        legend += (
            f'<span style="display:inline-flex;align-items:center;gap:0.3rem;font-size:0.72rem;color:#475569">'
            f'<span style="display:inline-block;width:10px;height:10px;border-radius:3px;background:{style["rail"]}"></span>'
            f"{label}</span>"
        )
    legend += "</div>"

    for doc_index, doc in enumerate(payload.get("documents") or []):
        if not isinstance(doc, dict):
            doc = {"text": str(doc)}
        score = doc.get("score")
        doc_title = f"Document {doc_index + 1}"
        if score is not None:
            doc_title += f" · score {score}"
        cards.append(
            f'<div style="display:flex;background:#f8fafc;border-radius:10px;overflow:hidden;'
            f'border:1px solid #e2e8f0;margin-bottom:0.6rem">'
            f'<div style="width:5px;background:#64748b;flex-shrink:0"></div>'
            f'<div style="flex:1;padding:0.65rem 0.9rem 0.75rem;min-width:0">'
            f'<div style="font-size:0.93rem;font-weight:600;color:#1e293b;margin:0 0 0.35rem">{_escape(doc_title)}</div>'
            + _json_block({"metadata": doc.get("metadata") or {}, "text": doc.get("text") or ""}, "#64748b")
            + "</div></div>"
        )

    return (
        '<div class="eve-trace" style="font-family:ui-sans-serif,system-ui,-apple-system,Segoe UI,Roboto,Helvetica,Arial;'
        "background:#ffffff;color:#1e293b;color-scheme:light;border-radius:12px;padding:1.1rem 1.4rem 1.3rem;"
        'margin:0.5rem 0 1rem;border:1px solid #e2e8f0;box-shadow:0 1px 6px rgba(0,0,0,0.06)">'
        '<div style="font-size:1.05rem;font-weight:700;color:#1e293b;margin-bottom:0.2rem">Agent execution trace</div>'
        f'<p style="margin:0 0 0.85rem;font-size:0.84rem;color:#64748b">'
        f'<strong style="color:#1e293b">Query</strong> — {_escape(query)}</p>'
        + legend
        + gantt_html
        + "".join(cards)
        + "</div>"
    )


def show_trace(result: Any) -> None:
    """Render ``result``. A dict with a ``trace`` list, or a LangGraph result with ``messages``."""
    if isinstance(result, dict) and result.get("messages") and not result.get("trace"):
        result = trace_from_messages(result["messages"], query=result.get("query") or "")
    payload = _as_payload(result)
    trace = payload.get("trace") or []
    try:
        from IPython.display import HTML, display
    except ImportError:
        _print_trace(payload)
        return
    if not trace and payload.get("answer"):
        trace = [{
            "node": "agent",
            "role": "assistant",
            "content": payload.get("answer") or "",
            "tool_calls": [],
        }]
        payload = {**payload, "trace": trace}
    if not trace and not (payload.get("documents") or []):
        display(HTML("<p><em>No trace in this result.</em></p>"))
        return
    display(HTML(_render_html(payload)))


def trace_from_messages(messages: Any, query: str = "") -> dict:
    """LangGraph ``messages`` into the trace shape ``show_trace`` draws."""
    trace: list[dict] = []
    answer = ""
    for msg in messages:
        if isinstance(msg, dict):
            role = msg.get("type") or msg.get("role") or ""
            content = msg.get("content")
            calls = msg.get("tool_calls") or []
            name = msg.get("name")
        else:
            role = getattr(msg, "type", "") or ""
            content = getattr(msg, "content", "")
            calls = list(getattr(msg, "tool_calls", None) or [])
            name = getattr(msg, "name", None)
        if role in {"human", "user"}:
            if not query and isinstance(content, str):
                query = content
            continue
        if role in {"ai", "assistant"}:
            text = content if isinstance(content, str) else ""
            trace.append({
                "node": "agent",
                "role": "assistant",
                "content": text,
                "tool_calls": calls,
            })
            if text and not calls:
                answer = text
            continue
        if role == "tool":
            trace.append({
                "node": "tools",
                "role": "tool",
                "name": name,
                "content": content,
            })
    return {"query": query, "answer": answer, "trace": trace, "metadata": {}}


def show(response: str) -> None:
    """Render the final answer as Markdown. Same display as the API notebook."""
    import base64
    import re
    from pathlib import Path

    from IPython.display import Markdown, display

    md_img = re.compile(r"!\[([^\]]*)\]\(([^)]+\.(?:png|jpg|jpeg|gif|svg))\)")
    html_img = re.compile(r'(<img\s[^>]*\bsrc=")([^"]+\.(?:png|jpg|jpeg|gif))("[^>]*>)')

    def _to_data_uri(path_str: str) -> str:
        path = Path(path_str)
        data = path.read_bytes()
        encoded = base64.b64encode(data).decode()
        ext = path.suffix.lstrip(".")
        mime = {"jpg": "jpeg", "jpeg": "jpeg"}.get(ext, ext)
        return f"data:image/{mime};base64,{encoded}"

    def _embed_md(match: re.Match) -> str:
        alt, path = match.group(1), match.group(2)
        if path.startswith(("http://", "https://", "data:")):
            return match.group(0)
        try:
            return f'<img src="{_to_data_uri(path)}" alt="{alt}" style="max-width:960px;" />'
        except FileNotFoundError:
            return f"*[Image not found: {path}]*"

    def _embed_html(match: re.Match) -> str:
        prefix, path, suffix = match.group(1), match.group(2), match.group(3)
        if path.startswith(("http://", "https://", "data:")):
            return match.group(0)
        try:
            return f"{prefix}{_to_data_uri(path)}{suffix}"
        except FileNotFoundError:
            return f"<!-- Image not found: {path} -->"

    display(Markdown(html_img.sub(_embed_html, md_img.sub(_embed_md, response or ""))))
