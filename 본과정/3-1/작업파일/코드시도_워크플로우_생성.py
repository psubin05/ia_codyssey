"""Create an isolated n8n workflow to test the AI-written quote stripper."""

import json
from pathlib import Path


here = Path(__file__).parent
code = (here / "인용문제거_시도.js").read_text(encoding="utf-8")
workflow = {
    "id": "codissey31-quote-strip-test",
    "name": "3-1 한계 기록 - 인용문 제거 코드 시도",
    "active": False,
    "nodes": [
        {
            "id": "d1000000-0000-4000-8000-000000000001",
            "name": "수동 시작",
            "type": "n8n-nodes-base.manualTrigger",
            "typeVersion": 1,
            "position": [0, 0],
            "parameters": {},
        },
        {
            "id": "d1000000-0000-4000-8000-000000000002",
            "name": "가상 메일 본문",
            "type": "n8n-nodes-base.set",
            "typeVersion": 3.4,
            "position": [240, 0],
            "parameters": {
                "assignments": {
                    "assignments": [
                        {
                            "id": "e1000000-0000-4000-8000-000000000001",
                            "name": "text",
                            "value": "안녕하세요. 책상 50개 단가와 납기를 알려주세요.\n\n-----Original Message-----\n작년에 보낸 이전 문의입니다.\n",
                            "type": "string",
                        }
                    ]
                },
                "options": {},
            },
        },
        {
            "id": "d1000000-0000-4000-8000-000000000003",
            "name": "인용문 제거 코드",
            "type": "n8n-nodes-base.code",
            "typeVersion": 2,
            "position": [480, 0],
            "parameters": {"mode": "runOnceForAllItems", "jsCode": code},
        },
    ],
    "connections": {
        "수동 시작": {"main": [[{"node": "가상 메일 본문", "type": "main", "index": 0}]]},
        "가상 메일 본문": {"main": [[{"node": "인용문 제거 코드", "type": "main", "index": 0}]]},
    },
    "settings": {"executionOrder": "v1"},
}
(here / "코드시도_워크플로우.json").write_text(
    json.dumps(workflow, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
