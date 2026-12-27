// n8n Code 노드용 코드. 가상 메일 본문으로 n8n 실행에 성공했다.
// Mode: Run Once for All Items
return $input.all().map((item) => {
  const source = String(item.json.text ?? '');
  const lines = source.replace(/\r\n/g, '\n').split('\n');
  const stopAt = lines.findIndex((line) =>
    /^\s*(?:-----Original Message-----|On .+ wrote:|보낸 사람:|--\s*$)/i.test(line)
  );
  const cleanText = (stopAt < 0 ? lines : lines.slice(0, stopAt))
    .join('\n')
    .trim();
  return { ...item, json: { ...item.json, cleanText } };
});
