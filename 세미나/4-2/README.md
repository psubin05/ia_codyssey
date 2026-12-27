# AI 뉴스 요약 자동화 워크플로우

## 프로젝트 소개
매일 오전 9시(Asia/Seoul)에 TechCrunch AI RSS에서 기사 1건을 수집하고, 주제 필터와 중복 검사를 통과한 기사만 Gemini로 한국어 요약 및 감성 분석하여 Notion에 저장한다. 코드를 작성하지 않고 Make 시나리오를 구성했다.

- 사용 도구: Make, TechCrunch RSS, Google Gemini AI (Gemini 2.5 Flash, Simple text prompt), Notion, Make Data Store
- 저장 결과: [Notion 뉴스목록](https://app.notion.com/p/AI-443bbf86fac180f0826bed01ae3b09e4?source=copy_link)
- 활동자: 박수빈

## 워크플로우 구조

![워크플로우 구조](워크플로우구조.png)

```mermaid
flowchart LR
    A["매일 09:00 (KST)<br/>RSS 기사 1건"] --> B{"AI 키워드 포함?"}
    B -->|Yes| C{"GUID 저장 여부"}
    B -->|No| Z[종료]
    C -->|미저장| D[Gemini 요약·감성]
    C -->|저장됨| Z
    D --> E[Parse JSON]
    E --> F[Notion 저장]
    F --> G[GUID 기록]
    D -. 실패 .-> S[Skip]
    E -. 실패 .-> S
    F -. 실패 .-> S
```

## 작업 과정

1. Notion에 뉴스목록 데이터베이스를 생성하고 제목, 요약문, 원문링크, 발행일시, 감성 속성을 설정했다.
2. Make의 RSS 모듈에 TechCrunch AI 카테고리 피드를 연결하고 반환 건수를 1로 제한했다.
3. Gemini 프롬프트에 기사 제목과 RSS Description을 매핑해 한국어 요약과 감성을 JSON으로 생성했다.
4. Parse JSON 모듈로 summary와 sentiment를 분리했다.
5. Notion의 Create a Data Source Item 모듈을 연결하고 각 속성에 변수를 매핑했다.
6. 요약 이전에 AI 키워드 필터와 GUID 기반 중복 검사를 추가하고, Notion 저장 이후 GUID를 기록하도록 구성했다.
7. Gemini, JSON, Notion에 Skip 오류 처리 경로를 추가했다.
8. 매일 오전 9시에 실행하도록 설정하고 시나리오를 활성화했다.

## 주제 필터링 기준

- RSS: https://techcrunch.com/category/artificial-intelligence/feed/
- 키워드: AI, artificial intelligence, LLM, machine learning, ChatGPT, Gemini
- 기준: 제목과 Description을 결합한 문자열에서 대소문자 구분 없이 아래 정규표현식과 일치하면 통과한다.

```regex
\b(AI|artificial intelligence|LLM|machine learning|ChatGPT|Gemini)\b
```

AI 전용 RSS로 범위를 좁히고 키워드 필터를 요약 전에 배치하여 관련성이 낮은 뉴스에 대한 불필요한 AI 호출을 줄인다. 한 번에 최신 후보 1건만 요청하므로 후보가 중복되거나 키워드와 맞지 않으면 해당 실행은 저장 없이 종료된다.

## 중복 방지 및 오류 처리 정책

| 상황 | 처리 | 선택 이유 |
|---|---|---|
| 동일 GUID | Saved_News에 등록된 GUID면 Gemini 이전에 차단 | 중복 저장 및 요약 호출 방지 |
| 수집 0건 또는 필터 불통과 | 후속 처리 없이 종료 | 불필요한 AI 호출 방지 |
| Gemini 실패 | Skip | 실패한 데이터를 저장하지 않음 |
| JSON 파싱 실패 | Skip | 잘못된 구조의 데이터를 저장하지 않음 |
| Notion 저장 실패 | Skip | 저장하지 못한 기사의 GUID를 성공으로 기록하지 않음 |
| RSS 또는 Data Store 모듈 실패 | 별도 Skip 없이 Make의 기본 에러 처리 및 실행 이력 확인 | 수집·중복 검사 자체가 실패한 경우 후속 처리를 중단 |
| 자동 재시도 | 별도 Retry 모듈 미설정(0회 정책) | 호출 비용과 무한 재시도 방지 |

GUID 기록은 Notion 저장 성공 후 수행한다. 단, Notion 저장 이후 GUID 기록 자체가 실패하면 다음 실행에서 중복 저장될 가능성이 있어 향후 개선이 필요하다.

## 저장 속성

| Notion 속성 | 데이터 |
|---|---|
| 제목 | RSS Title |
| 요약문 | JSON summary |
| 원문링크 | RSS URL |
| 발행일시 | RSS Date created (현재 날짜 표시) |
| 감성 | JSON sentiment (긍정·중립·부정) |

![Notion 저장 결과](노션DB저장결과.png)

## 검증 결과 (2026-12-27)

- RSS 기사 1건 수집: 성공
- Gemini 한국어 요약 및 감성 분석: 성공
- JSON 필드 분리: 성공
- Notion 5개 속성 저장: 성공 (감성 '부정' 확인)
- 동일 기사 재실행: AI 뉴스 필터 1건 통과, 중복 기사 제외 필터 0건 통과, Gemini와 이후 모듈 미실행
- 매일 오전 9시 예약 설정 및 Active 상태: 확인. 실제 예약 시각 자동 실행은 아직 미검증
- 오류 처리 경로 연결: 확인. 의도적인 장애 주입 테스트는 아직 미실시

## 보안 및 한계

Gemini는 Make의 Simple text prompt를 사용하므로 별도 API 키를 직접 입력하지 않았다. Notion은 OAuth 연결을 사용한다. 내보내기 파일에는 실제 비밀번호나 API 키를 넣지 않았으며, 제출 전 연결 정보 및 화면에 계정 이메일이 노출되지 않는지 확인한다. 다른 계정에서 가져올 경우 Notion 연결, 데이터 소스 및 Data Store를 다시 지정해야 한다.

RSS Description을 요약 입력으로 사용했기 때문에 기사 전문이 제공되지 않는 경우 전체 본문을 요약하지 못한다. 프롬프트에 최대 3줄을 요청했지만 화면 폭에 따라 문장이 여러 줄로 표시될 수 있고 줄 수를 별도 검증하지 않는다. 현재 Notion에는 날짜를 저장하지만 시각 표시를 확인하지 못했다.

## 제출 파일

- [워크플로우설명.md](워크플로우설명.md)
- 워크플로우구조.png
- 노션DB저장결과.png
- 워크플로우내보내기.json (Make Blueprint)
- 코랩세션리포트.md (2장·3-1 사전 작성, 나머지는 세션 이후 작성)

