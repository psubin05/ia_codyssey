"""Run the isolated n8n Code-node trial and save a token-free result."""

import json
import subprocess
from pathlib import Path


command = [
    "docker", "exec", "-e", "N8N_RUNNERS_BROKER_PORT=5681",
    "codissey-n8n", "n8n", "execute",
    "--id=codissey31-quote-strip-test", "--rawOutput",
]
completed = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
output = completed.stdout + completed.stderr
start = output.find('{\n  "data":')
if completed.returncode or start < 0:
    raise SystemExit(f"n8n execution failed (exit {completed.returncode}): {output[:800]}")

execution = json.loads(output[start:])
runs = execution["data"]["resultData"]["runData"]
result_item = runs["인용문 제거 코드"][0]["data"]["main"][0][0]["json"]
summary = {
    "workflow": "3-1 한계 기록 - 인용문 제거 코드 시도",
    "startedAt": execution["startedAt"],
    "status": execution["status"],
    "nodeStatus": {name: entries[0]["executionStatus"] for name, entries in runs.items()},
    "inputText": result_item["text"],
    "cleanText": result_item["cleanText"],
    "originalTextPreserved": "text" in result_item,
}
target = Path(__file__).parent / "코드시도_실행요약.json"
target.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"{summary['status']}: {summary['cleanText']}")
