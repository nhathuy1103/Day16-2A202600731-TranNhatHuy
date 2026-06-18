# from __future__ import annotations
# from .schemas import QAExample, JudgeResult, ReflectionEntry
# from .utils import normalize_answer

# FIRST_ATTEMPT_WRONG = {"hp2": "London", "hp4": "Atlantic Ocean", "hp6": "Red Sea", "hp8": "Andes"}
# FAILURE_MODE_BY_QID = {"hp2": "incomplete_multi_hop", "hp4": "wrong_final_answer", "hp6": "entity_drift", "hp8": "entity_drift"}

# def actor_answer(example: QAExample, attempt_id: int, agent_type: str, reflection_memory: list[str]) -> str:
#     if example.qid not in FIRST_ATTEMPT_WRONG:
#         return example.gold_answer
#     if agent_type == "react":
#         return FIRST_ATTEMPT_WRONG[example.qid]
#     if attempt_id == 1 and not reflection_memory:
#         return FIRST_ATTEMPT_WRONG[example.qid]
#     return example.gold_answer

# def evaluator(example: QAExample, answer: str) -> JudgeResult:
#     if normalize_answer(example.gold_answer) == normalize_answer(answer):
#         return JudgeResult(score=1, reason="Final answer matches the gold answer after normalization.")
#     if normalize_answer(answer) == "london":
#         return JudgeResult(score=0, reason="The answer stopped at the birthplace city and never completed the second hop to the river.", missing_evidence=["Need to identify the river that flows through London."], spurious_claims=[])
#     return JudgeResult(score=0, reason="The final answer selected the wrong second-hop entity.", missing_evidence=["Need to ground the answer in the second paragraph."], spurious_claims=[answer])

# def reflector(example: QAExample, attempt_id: int, judge: JudgeResult) -> ReflectionEntry:
#     strategy = "Do the second hop explicitly: birthplace city -> river through that city." if example.qid == "hp2" else "Verify the final entity against the second paragraph before answering."
#     return ReflectionEntry(attempt_id=attempt_id, failure_reason=judge.reason, lesson="A partial first-hop answer is not enough; the final answer must complete all hops.", next_strategy=strategy)


from __future__ import annotations

import json
import os
from time import perf_counter

from dotenv import load_dotenv
from openai import OpenAI

from .prompts import ACTOR_SYSTEM, EVALUATOR_SYSTEM, REFLECTOR_SYSTEM
from .schemas import QAExample, JudgeResult, ReflectionEntry

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

FAILURE_MODE_BY_QID: dict[str, str] = {}

LAST_CALL_STATS = {
    "tokens": 0,
    "latency_ms": 0,
}

def format_context(example: QAExample) -> str:
    return "\n\n".join(
        f"[{chunk.title}]\n{chunk.text}"
        for chunk in example.context
    )


def call_llm(system_prompt: str, user_prompt: str) -> str:
    start = perf_counter()
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0,
    )
    latency_ms = int((perf_counter() - start) * 1000)

    usage = response.usage
    tokens = usage.total_tokens if usage else 0

    LAST_CALL_STATS["tokens"] += tokens
    LAST_CALL_STATS["latency_ms"] += latency_ms

    return response.choices[0].message.content or ""


def parse_json(text: str) -> dict:
    text = text.strip()

    if text.startswith("```"):
        text = text.replace("```json", "").replace("```", "").strip()

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1:
        raise ValueError(f"LLM did not return valid JSON: {text}")

    return json.loads(text[start:end + 1])


def actor_answer(
    example: QAExample,
    attempt_id: int,
    agent_type: str,
    reflection_memory: list[str],
) -> str:
    user_prompt = f"""
Question:
{example.question}

Context:
{format_context(example)}

Reflection memory:
{chr(10).join(reflection_memory) if reflection_memory else "None"}

Attempt id:
{attempt_id}

Agent type:
{agent_type}

Return only the final answer. Do not explain.
"""
    return call_llm(ACTOR_SYSTEM, user_prompt).strip()


def evaluator(example: QAExample, answer: str) -> JudgeResult:
    user_prompt = f"""
Question:
{example.question}

Gold answer:
{example.gold_answer}

Predicted answer:
{answer}

Context:
{format_context(example)}

Return JSON only.
"""
    raw = call_llm(EVALUATOR_SYSTEM, user_prompt)
    return JudgeResult.model_validate(parse_json(raw))


def reflector(
    example: QAExample,
    attempt_id: int,
    judge: JudgeResult,
) -> ReflectionEntry:
    user_prompt = f"""
Question:
{example.question}

Gold answer:
{example.gold_answer}

Failure reason:
{judge.reason}

Missing evidence:
{judge.missing_evidence}

Spurious claims:
{judge.spurious_claims}

Attempt id:
{attempt_id}

Context:
{format_context(example)}

Return JSON only.
"""
    raw = call_llm(REFLECTOR_SYSTEM, user_prompt)
    data = parse_json(raw)
    data["attempt_id"] = attempt_id
    return ReflectionEntry.model_validate(data)

def reset_call_stats() -> None:
    LAST_CALL_STATS["tokens"] = 0
    LAST_CALL_STATS["latency_ms"] = 0


def get_call_stats() -> dict[str, int]:
    return dict(LAST_CALL_STATS)