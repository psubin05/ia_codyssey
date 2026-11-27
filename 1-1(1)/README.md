# AI Agent에게 업무 맡기기: 회의 결정 사항 추출

이 폴더의 과업은 **회의록에서 확정된 결정 사항만 뽑아 담당자와 기한을 함께 정리하기**입니다. 가상의 회의록만 사용합니다.

## 파일

- `docs/system-design.md`: 과업, 페르소나, 프롬프트 v1/v2, 복사용 입력 템플릿, Few-shot, 검증 계획
- `docs/model-comparison.md`: 동일 조건 3개 모델 비교 기록지
- `docs/run-log.md`: 10턴 이상 원문 대화와 작업 기록을 붙일 자리
- `docs/unresolved.md`: 해결하지 못한 과업과 시도 기록
- `docs/test-data.md`: 모든 모델에 동일하게 넣을 가상 회의록과 정답 기준
- `docs/models/`: 모델별 `zero-shot.md`와 `few-shot.md` 실행 기록

## 현재 상태

- Gemini, Claude Sonnet 5.5, GPT-6 SOL의 Zero-shot/Few-shot 결과를 모델별 폴더에 정리했다. GPT-6 SOL은 이미 기준표를 본 현재 대화에서 생성한 응답이므로 참고값으로 표시했다.
- Gemini의 10턴 이상 대화, 중간 조건 변경, 같은 회의록 재입력, 환각 검증 판정을 기록했다.
- 실제 질문으로 답할 수 없었던 두 과업을 `unresolved.md`에 기록했다.
- Gemini와 Claude의 정확한 실행 시각은 제공되지 않아 날짜까지만 기입했다. 결과를 임의로 채우지 않았다.
- 제출 시 이 폴더가 포함된 GitHub 저장소 URL을 사용한다.

공개 저장소에는 계정 정보, API 키, 실제 사내 회의록을 넣지 않는다.
