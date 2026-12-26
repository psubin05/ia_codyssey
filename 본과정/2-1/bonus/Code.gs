/** Bonus 4: Send one generation request from Google Apps Script.
 * Set GEMINI_API_KEY in Project Settings > Script properties before running.
 * The key is never printed to the execution log.
 */
function runSoritaraGeminiRequest() {
  const key = PropertiesService.getScriptProperties().getProperty('GEMINI_API_KEY');
  if (!key) {
    console.log('KEY_MISSING: Set GEMINI_API_KEY in Script properties.');
    return;
  }

  const model = 'gemini-3.5-flash-lite';
  const endpoint = 'https://generativelanguage.googleapis.com/v1beta/models/' +
    model + ':generateContent';
  const prompt = '여행지 추천 서비스 "소리따라"의 짧은 광고 마무리 문구를 한국어로 하나 제안해 줘. 15자 이내로 써 줘.';
  const body = {contents: [{role: 'user', parts: [{text: prompt}]}]};
  const response = UrlFetchApp.fetch(endpoint, {
    method: 'post',
    contentType: 'application/json',
    headers: {'x-goog-api-key': key},
    payload: JSON.stringify(body),
    muteHttpExceptions: true,
  });

  const status = response.getResponseCode();
  const raw = response.getContentText();
  let result = raw.slice(0, 1200);
  try {
    const parsed = JSON.parse(raw);
    result = status >= 200 && status < 300
      ? (parsed.candidates || []).flatMap(c => (c.content?.parts || [])
          .map(p => p.text || '')).join(' ').slice(0, 500)
      : JSON.stringify(parsed.error || parsed).slice(0, 1200);
  } catch (err) {
    // Keep the truncated raw response above for non-JSON errors.
  }
  console.log(JSON.stringify({status: status, model: model, prompt: prompt, result: result}));
}
