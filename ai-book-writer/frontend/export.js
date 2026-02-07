function downloadFile({ filename, content, mime }) {
  const blob = new Blob([content], { type: mime });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
}

export function exportTxt({ title, chapters }) {
  const content = chapters
    .map((chapter) => `# ${chapter.title}\n\n${chapter.content}`)
    .join("\n\n");
  downloadFile({
    filename: `${title || "book"}.txt`,
    content,
    mime: "text/plain",
  });
}

export function exportDocx({ title, chapters }) {
  const paragraphs = chapters
    .map((chapter) =>
      `<w:p><w:r><w:t>${escapeXml(chapter.title)}</w:t></w:r></w:p>` +
      `<w:p><w:r><w:t>${escapeXml(chapter.content)}</w:t></w:r></w:p>`
    )
    .join("");

  const doc = `<?xml version="1.0" encoding="UTF-8"?>
    <w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
      <w:body>
        <w:p><w:r><w:t>${escapeXml(title || "Untitled Book")}</w:t></w:r></w:p>
        ${paragraphs}
      </w:body>
    </w:document>`;

  downloadFile({
    filename: `${title || "book"}.docx`,
    content: doc,
    mime: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  });
}

function escapeXml(value = "") {
  return value
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/\"/g, "&quot;")
    .replace(/'/g, "&apos;");
}
