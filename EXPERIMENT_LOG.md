# Experiment Log

File này dùng để ghi lại quá trình chạy thử, chỉnh sửa agent, đổi dataset và theo dõi điểm sau mỗi lần benchmark/autograde.

## Cách ghi log

Sau mỗi lần chạy, copy một block mẫu bên dưới, điền thông tin, rồi lưu lại. Nên ghi ngay sau khi chạy để không quên cấu hình.

### Lệnh chạy chuẩn

```powershell
python run_benchmark.py --dataset data\hotpot_dev_converted_100.json --out-dir outputs\hotpot_dev_100
python autograde.py --report-path outputs\hotpot_dev_100\report.json
```

## Run Template

### Run YYYY-MM-DD HH:MM

- Dataset:
- Dataset size:
- Output dir:
- Agent config:
  - ReAct max attempts:
  - Reflexion max attempts:
  - Runtime mode: mock / LLM
  - Model:
- Code changes before this run:
- Prompt changes:
- Result:
  - ReAct EM:
  - Reflexion EM:
  - Delta EM:
  - Avg attempts ReAct:
  - Avg attempts Reflexion:
  - Avg token estimate ReAct:
  - Avg token estimate Reflexion:
  - Avg latency ReAct:
  - Avg latency Reflexion:
  - Autograde total:
  - Flow score:
  - Bonus score:
- Failure modes observed:
- What improved:
- What got worse:
- Next action:

---

## Runs

### Run 2026-06-18 10:00

- Dataset: `data\hotpot_mini.json`
- Dataset size: 8 examples, 16 records after running both agents
- Output dir: `outputs\sample_run`
- Agent config:
  - ReAct max attempts: 1
  - Reflexion max attempts: 3
  - Runtime mode: mock
  - Model: none
- Code changes before this run:
  - Added `JudgeResult` fields in `schemas.py`.
  - Added `ReflectionEntry` fields in `schemas.py`.
  - Added Vietnamese system prompts in `prompts.py`.
  - Added `pytest` to `requirements.txt`.
- Prompt changes:
  - Actor: Vietnamese instruction for multi-hop QA using only context.
  - Evaluator: Vietnamese instruction requiring JSON output.
  - Reflector: Vietnamese instruction requiring JSON reflection output.
- Result:
  - ReAct EM: 0.5
  - Reflexion EM: 1.0
  - Delta EM: 0.5
  - Avg attempts ReAct: 1
  - Avg attempts Reflexion: 1.5
  - Avg token estimate ReAct: 385
  - Avg token estimate Reflexion: 790
  - Avg latency ReAct: 200 ms
  - Avg latency Reflexion: 455 ms
  - Autograde total: 72/100
  - Flow score: 52/80
  - Bonus score: 20/20
- Failure modes observed:
  - Dataset too small for full experiment score.
  - `agents.py` still has an unfinished Reflexion loop placeholder.
  - Token and latency are still estimated values, not real LLM usage.
- What improved:
  - Benchmark can run successfully in mock mode.
  - Reflexion improves over ReAct on the mini mock dataset.
- What got worse:
  - Reflexion has higher token and latency estimates.
- Next action:
  - Convert larger HotpotQA dataset.
  - Fix Reflexion memory update logic in `agents.py`.

---

### Run 2026-06-18 10:15

- Dataset: `data\hotpot_dev_converted_100.json`
- Dataset size: 100 examples, 200 records after running both agents
- Output dir: `outputs\hotpot_dev_100`
- Agent config:
  - ReAct max attempts: 1
  - Reflexion max attempts: 3
  - Runtime mode: mock
  - Model: none
- Code changes before this run:
  - Added `convert_hotpot.py`.
  - Converted `data\hotpot_dev_distractor_v1.json` into lab-compatible format.
- Prompt changes:
  - No prompt changes.
- Result:
  - ReAct EM: 1.0
  - Reflexion EM: 1.0
  - Delta EM: 0.0
  - Avg attempts ReAct: 1
  - Avg attempts Reflexion: 1
  - Avg token estimate ReAct: 385
  - Avg token estimate Reflexion: 505
  - Avg latency ReAct: 200 ms
  - Avg latency Reflexion: 290 ms
  - Autograde total: 92/100
  - Flow score: 72/80
  - Bonus score: 20/20
- Failure modes observed:
  - Mock runtime returns gold answers for unknown qids, so this run is useful for autograde format but not for realistic quality evaluation.
  - Analysis score is still 12/20.
  - `agents.py` still needs real reflection memory logic.
- What improved:
  - Experiment completeness reached full score because record count is over 100.
  - Converted dataset validates against project schema.
- What got worse:
  - ReAct and Reflexion tie at 100%, so the report does not demonstrate a meaningful Reflexion advantage.
- Next action:
  - Fix Reflexion loop.
  - Improve `failure_modes` reporting.
  - Add realistic LLM runtime or adjust mock runtime to simulate failures on the converted dataset.
