function parseCSV(text, delimiter = ',') {
  const lines = text.replace(/^\uFEFF/, '').trim().split(/\r?\n/);
  const headers = lines[0].split(delimiter).map((h) => h.trim());

  return lines.slice(1).map((line) => {
    const values = line.split(delimiter).map((v) => v.trim());
    return Object.fromEntries(headers.map((header, i) => [header, values[i] ?? '']));
  });
}

document.getElementById('csvInput').addEventListener('change', async (event) => {
  const file = event.target.files?.[0];
  if (!file) return;

  const text = await file.text();
  const delimiter = text.includes(';') ? ';' : ',';
  const rows = parseCSV(text, delimiter);

  console.log(rows); 
});

