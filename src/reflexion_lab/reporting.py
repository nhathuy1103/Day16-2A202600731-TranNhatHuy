from __future__ import annotations

import json
import os
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from .schemas import ReportPayload, RunRecord


def summarize(records: list[RunRecord]) -> dict:
    grouped: dict[str, list[RunRecord]] = defaultdict(list)
    for record in records:
        grouped[record.agent_type].append(record)

    summary: dict[str, dict] = {}
    for agent_type, rows in grouped.items():
        total_tokens = sum(r.token_estimate for r in rows)
        total_latency = sum(r.latency_ms for r in rows)
        summary[agent_type] = {
            "count": len(rows),
            "em": round(mean(1.0 if r.is_correct else 0.0 for r in rows), 4),
            "avg_attempts": round(mean(r.attempts for r in rows), 4),
            "total_tokens": total_tokens,
            "avg_token_estimate": round(mean(r.token_estimate for r in rows), 2),
            "total_latency_ms": total_latency,
            "avg_latency_ms": round(mean(r.latency_ms for r in rows), 2),
        }

    if "react" in summary and "reflexion" in summary:
        summary["delta_reflexion_minus_react"] = {
            "em_abs": round(summary["reflexion"]["em"] - summary["react"]["em"], 4),
            "attempts_abs": round(summary["reflexion"]["avg_attempts"] - summary["react"]["avg_attempts"], 4),
            "tokens_abs": round(summary["reflexion"]["avg_token_estimate"] - summary["react"]["avg_token_estimate"], 2),
            "latency_abs": round(summary["reflexion"]["avg_latency_ms"] - summary["react"]["avg_latency_ms"], 2),
        }
    return summary


def failure_breakdown(records: list[RunRecord]) -> dict:
    grouped: dict[str, Counter] = defaultdict(Counter)
    overall: Counter = Counter()

    for record in records:
        grouped[record.agent_type][record.failure_mode] += 1
        overall[record.failure_mode] += 1

    result = {agent: dict(counter) for agent, counter in grouped.items()}
    result["overall"] = dict(overall)
    return result


def cost_estimate(summary: dict) -> dict:
    cost_per_1k = float(os.getenv("MODEL_COST_PER_1K_TOKENS", "0"))
    rows: dict[str, dict] = {}
    for agent_type in ("react", "reflexion"):
        item = summary.get(agent_type)
        if not item:
            continue
        total_tokens = item.get("total_tokens", 0)
        rows[agent_type] = {
            "total_tokens": total_tokens,
            "avg_tokens": item.get("avg_token_estimate", 0),
            "total_latency_ms": item.get("total_latency_ms", 0),
            "avg_latency_ms": item.get("avg_latency_ms", 0),
            "estimated_cost_usd": round((total_tokens / 1000) * cost_per_1k, 6),
        }
    return rows


def build_report(records: list[RunRecord], dataset_name: str, mode: str = "llm") -> ReportPayload:
    summary = summarize(records)
    summary["cost_estimate"] = cost_estimate(summary)
    examples = [
        {
            "qid": r.qid,
            "agent_type": r.agent_type,
            "gold_answer": r.gold_answer,
            "predicted_answer": r.predicted_answer,
            "is_correct": r.is_correct,
            "attempts": r.attempts,
            "failure_mode": r.failure_mode,
            "reflection_count": len(r.reflections),
        }
        for r in records
    ]
    return ReportPayload(
        meta={
            "dataset": dataset_name,
            "mode": mode,
            "num_records": len(records),
            "agents": sorted({r.agent_type for r in records}),
            "cost_per_1k_tokens_usd": float(os.getenv("MODEL_COST_PER_1K_TOKENS", "0")),
        },
        summary=summary,
        failure_modes=failure_breakdown(records),
        examples=examples,
        extensions=[
            "structured_evaluator",
            "reflection_memory",
            "benchmark_report_json",
            "mock_mode_for_autograding",
        ],
        discussion=(
            "Reflexion helps when the first attempt stops after the first hop or drifts to a wrong "
            "second-hop entity. The tradeoff is higher attempts, token cost, and latency. The report "
            "tracks answer quality, running time, token usage, failure modes, and cost estimates so "
            "that ReAct and Reflexion can be compared on both quality and efficiency."
        ),
    )


def _cost_row(cost: dict, agent_type: str) -> str:
    item = cost.get(agent_type, {})
    return (
        f"| {agent_type} | {item.get('total_tokens', 0)} | {item.get('avg_tokens', 0)} | "
        f"{item.get('total_latency_ms', 0)} | {item.get('avg_latency_ms', 0)} | "
        f"${item.get('estimated_cost_usd', 0)} |"
    )


def save_report(report: ReportPayload, out_dir: str | Path) -> tuple[Path, Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "report.json"
    md_path = out_dir / "report.md"
    json_path.write_text(json.dumps(report.model_dump(), indent=2), encoding="utf-8")

    s = report.summary
    react = s.get("react", {})
    reflexion = s.get("reflexion", {})
    delta = s.get("delta_reflexion_minus_react", {})
    cost = s.get("cost_estimate", {})
    ext_lines = "\n".join(f"- {item}" for item in report.extensions)

    md = f"""# Lab 16 Benchmark Report

## Metadata
- Dataset: {report.meta['dataset']}
- Mode: {report.meta['mode']}
- Records: {report.meta['num_records']}
- Agents: {', '.join(report.meta['agents'])}
- Cost per 1K tokens: ${report.meta.get('cost_per_1k_tokens_usd', 0)}

## ReAct vs Reflexion
| Metric | ReAct | Reflexion | Delta |
|---|---:|---:|---:|
| EM | {react.get('em', 0)} | {reflexion.get('em', 0)} | {delta.get('em_abs', 0)} |
| Avg attempts | {react.get('avg_attempts', 0)} | {reflexion.get('avg_attempts', 0)} | {delta.get('attempts_abs', 0)} |
| Avg tokens | {react.get('avg_token_estimate', 0)} | {reflexion.get('avg_token_estimate', 0)} | {delta.get('tokens_abs', 0)} |
| Avg latency (ms) | {react.get('avg_latency_ms', 0)} | {reflexion.get('avg_latency_ms', 0)} | {delta.get('latency_abs', 0)} |

## Cost And Running Time
| Agent | Total tokens | Avg tokens | Total latency (ms) | Avg latency (ms) | Estimated cost |
|---|---:|---:|---:|---:|---:|
{_cost_row(cost, 'react')}
{_cost_row(cost, 'reflexion')}

Cost is computed from `MODEL_COST_PER_1K_TOKENS`. Set that environment variable to match your selected model pricing.

## Failure modes
```json
{json.dumps(report.failure_modes, indent=2)}
```

## Extensions implemented
{ext_lines}

## Discussion
{report.discussion}
"""
    md_path.write_text(md, encoding="utf-8")
    return json_path, md_path
