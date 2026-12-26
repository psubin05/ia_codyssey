# 소리따라 광고 보너스 과제

| 번호 | 현재 상태 | 결과 |
|---|---|---|
| 1. 인물 대사와 입모양 | 완료 | [인물 대사 광고](광고_소리따라_인물대사.mp4) |
| 2. 다른 이미지 생성 도구 비교 | 완료 | [Higgsfield 해변 이미지](scene03_beach_higgsfield.png)와 아래 비교 기록 |
| 3. 화면 비율 두 버전 | 완료 | [세로형 광고](광고_소리따라_세로형.mp4), [화면 비율 기록](보너스3_화면비율_기록.md) |
| 4. Apps Script API 요청 | 완료 | [Apps Script 코드](Code.gs), 아래 실행 기록 |

## 1. 말하는 인물 장면

- 기존 광고의 0–5초 흐름과 해변 장면 이미지 `../assets/scene03_beach_v2.png`, 생성 효과음을 그대로 사용했다.
- 요구사항 3의 OpenAI 이미지 생성 도구로 같은 그림체의 가상 인물을 만들었다: `speaker_illustration.png`.
- 대사: **“파도 소리 따라 떠나요.”** Windows 한국어 음성 합성으로 `speaker_line.wav`를 만들었다.
- 기존 Codex/Pillow 장면 생성 코드를 확장해 인물과 해변을 합성했다. 입모양 기능은 추가 도구 [Rhubarb Lip Sync](https://github.com/DanielSWolf/rhubarb-lip-sync)의 비영어 음성용 `phonetic` 인식으로 구현했다. 음성 분석 결과 `speaker_mouth_cues.json`의 A–F/X 입모양 시점을 각 영상 프레임에 적용했다.
- 결과는 **8.00초, 1280×720, 24fps** MP4이다. 5초 장면 시작 시 입을 다물고, 말하는 구간에는 입 모양이 바뀌며, 대사가 끝나면 다시 다문다. `render_speaker.py`로 재생성할 수 있다.
- 단순한 2D 입 모양이므로 실제 입술 움직임과 음소가 완벽하게 일치하는 수준은 아니다. 프레임 시점은 같은 음성 파일에서 추출한 큐와 맞췄다.

## 2. 같은 프롬프트, 다른 도구

비교 대상은 **씬 3 해변 배경**이다. 원래 결과는 아래 프롬프트로 OpenAI 이미지 생성에서 만든 **최초 이미지** `../assets/scene03_beach_v1.png`, 새 결과는 같은 프롬프트로 **Higgsfield의 Google Nano Banana 3**에서 만든 `scene03_beach_higgsfield.png`이다. 두 결과의 비율은 16:9이다. 최종 광고에 사용한 `../assets/scene03_beach_v2.png`는 별도의 스타일 수정 프롬프트로 만든 후속본이므로 같은 프롬프트 비교 대상에서 제외했다.

> Use case: ads-marketing. Asset type: scene 3 background for an 8-second Korean travel-service ad, 16:9 landscape. 잔잔한 해변 그림을 만들어 줘. 옅은 파란색과 크림색을 쓰고, 오후 햇빛이 바다에 비치게 해 줘. 오른쪽에는 글자를 넣을 여백을 남겨 줘. 그림 안에는 글자나 로고를 넣지 마.

| 비교 항목 | OpenAI 이미지 생성 | Higgsfield / Nano Banana 3 |
|---|---|---|
| 그림체 | 사진에 가까운 매끈한 질감 | 종이 질감과 붓 터치가 보이는 수채화 |
| 해변 구도 | 왼쪽 위에 나뭇가지와 해가 있고 바다·하늘이 오른쪽으로 넓게 펼쳐짐 | 왼쪽 해안선이 멀리 이어지고 햇빛 반사가 화면 중앙에 모임 |
| 문구 여백 | 오른쪽 하늘이 단순해 자막 배치가 쉬움 | 오른쪽 위는 비어 있지만 바다의 빛과 파도 표현이 더 복잡함 |
| 광고 적합성 | 앞의 카드 삽화와 질감이 달라 스타일 수정 후 v2를 최종본에 사용 | 분위기는 좋지만 앞 장면과 질감 차이가 있어 비교본으로 보존 |

두 결과 모두 그림 안에 글자나 로고가 없다. 원본은 1672×941, 비교본은 2720×1530이다. 새 결과는 원본을 편집한 것이 아니라 **같은 텍스트 프롬프트를 다른 도구에서 다시 생성한 것**이다.

## 3. 화면 비율

가로형 16:9와 세로형 9:16의 장면별 잘림 내용은 [별도 기록](보너스3_화면비율_기록.md)에 정리했다.

## 4. Google Apps Script와 API

- 선택 도구: **Gemini API**. 원래 사용한 이미지 생성 도구 대신 골랐다. Google Apps Script의 `UrlFetchApp`으로 한 번의 REST 요청을 만들고 응답 코드를 기록하기 쉽기 때문이다.
- 공식 문서에서 [Gemini의 `generateContent` REST API](https://aistudio.google.com/api-reference/generate-content), [Apps Script `UrlFetchApp.fetch`](https://developers.google.com/apps-script/reference/url-fetch/url-fetch-app), [Script Properties](https://developers.google.com/apps-script/guides/properties)를 확인했다. 따라서 **API가 있다**.
- `Code.gs`는 API 키를 코드에 적지 않고 `GEMINI_API_KEY` 스크립트 속성에서 읽는다. 실행 로그에는 HTTP 상태 코드와 생성 문구 또는 오류 메시지만 남긴다.
- **Apps Script 실행 기록:** 사용자가 `runSoritaraGeminiRequest`를 실행한 로그에서 오후 8:42:12에 요청이 시작되고, 정보 로그에 HTTP 상태 코드 `200`, 모델 `gemini-3.5-flash-lite`, 응답 `**소리의 길이 곧 여행이 됩니다.** (14자)`가 표시됐다. 오후 8:42:13에 실행이 완료됐다. 이 기록은 사용자가 제공한 Apps Script 실행 로그 화면을 확인해 옮긴 것이다.
- **API 키 값은 이 폴더나 제출물에 기록하지 않았다.**
