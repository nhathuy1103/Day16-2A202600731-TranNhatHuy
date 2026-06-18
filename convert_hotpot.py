from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import typer

app = typer.Typer(add_completion=False)


def convert_context(raw_context: list[Any]) -> list[dict[str, str]]:
    chunks: list[dict[str, str]] = []
    for item in raw_context:
        if not isinstance(item, list) or len(item) != 2:
            continue
        title, sentences = item
        if isinstance(sentences, list):
            text = " ".join(str(sentence).strip() for sentence in sentences)
        else:
            text = str(sentences)
        chunks.append({"title": str(title), "text": text.strip()})
    return chunks


def convert_item(item: dict[str, Any], index: int) -> dict[str, Any]:
    return {
        "qid": str(item.get("_id") or f"hotpot_{index:05d}"),
        "difficulty": item.get("level", "medium"),
        "question": item["question"],
        "gold_answer": item["answer"],
        "context": convert_context(item.get("context", [])),
    }


@app.command()
def main(
    input_path: str = "data/hotpot_dev_distractor_v1.json",
    output_path: str = "data/hotpot_dev_converted_100.json",
    limit: int = 100,
) -> None:
    raw = json.loads(Path(input_path).read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise typer.BadParameter("Input HotpotQA file must contain a JSON list.")

    selected = raw[:limit] if limit > 0 else raw
    converted = [convert_item(item, index) for index, item in enumerate(selected, start=1)]

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(converted, ensure_ascii=False, indent=2), encoding="utf-8")
    typer.echo(f"Converted {len(converted)} examples -> {out}")


if __name__ == "__main__":
    app()
