"use strict";

function markdownInline(element, source) {
  for (const token of source.split(/(`[^`]+`|\*\*[^*]+\*\*|\[[^\]]+\]\(https?:\/\/[^\s)]+\))/i)) {
    const link = token.match(/^\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)$/i);
    if (link) {
      const anchor = node("a", link[1]);
      anchor.href = link[2];
      anchor.target = "_blank";
      anchor.rel = "noopener noreferrer";
      element.append(anchor);
    } else if (token.startsWith("`") && token.endsWith("`") && token.length > 1) {
      element.append(node("code", token.slice(1, -1)));
    } else if (token.startsWith("**") && token.endsWith("**") && token.length > 4) {
      element.append(node("strong", token.slice(2, -2)));
    } else {
      element.append(document.createTextNode(token));
    }
  }
  return element;
}

function renderMarkdown(container, text) {
  const lines = text.replace(/\r\n/g, "\n").split("\n");
  const cells = line => line.trim().replace(/^\||\|$/g, "").split("|").map(value => value.trim());
  const row = line => /^\s*\|.*\|\s*$/.test(line || "");
  const table = index => row(lines[index]) && row(lines[index + 1]) &&
    cells(lines[index + 1]).every(cell => /^:?-{3,}:?$/.test(cell));
  const list = line => line?.match(/^\s*([-*+]\s+|\d+\.\s+)(.+)$/);
  const rule = line => /^\s*---+\s*$/.test(line || "");
  const block = index => !lines[index]?.trim() || /^(```|#{1,6}\s|>)/.test(lines[index]) ||
    table(index) || list(lines[index]) || rule(lines[index]);

  container.replaceChildren();
  let index = 0;
  while (index < lines.length) {
    const line = lines[index++];
    if (!line.trim()) continue;
    if (line.startsWith("```")) {
      const code = [];
      while (index < lines.length && !lines[index].startsWith("```")) code.push(lines[index++]);
      if (index < lines.length) index++;
      const pre = node("pre");
      pre.append(node("code", code.join("\n")));
      container.append(pre);
      continue;
    }
    const heading = line.match(/^(#{1,6})\s+(.+)$/);
    if (heading) {
      container.append(markdownInline(node(`h${Math.min(heading[1].length + 2, 6)}`), heading[2]));
      continue;
    }
    if (table(index - 1)) {
      const wrapper = node("div", undefined, "table-wrap");
      const grid = node("table");
      const head = grid.createTHead().insertRow();
      for (const cell of cells(line)) head.append(markdownInline(node("th"), cell));
      const body = grid.createTBody();
      index++;
      while (row(lines[index])) {
        const tr = body.insertRow();
        for (const cell of cells(lines[index++])) tr.append(markdownInline(node("td"), cell));
      }
      wrapper.append(grid);
      container.append(wrapper);
      continue;
    }
    if (rule(line)) {
      container.append(node("hr"));
      continue;
    }
    if (line.startsWith(">")) {
      const quote = node("blockquote");
      quote.append(markdownInline(node("p"), line.replace(/^> ?/, "")));
      while (lines[index]?.startsWith(">")) {
        quote.append(markdownInline(node("p"), lines[index++].replace(/^> ?/, "")));
      }
      container.append(quote);
      continue;
    }
    const item = list(line);
    if (item) {
      const ordered = /^\d/.test(item[1]);
      const items = node(ordered ? "ol" : "ul");
      items.append(markdownInline(node("li"), item[2]));
      for (let next = list(lines[index]); next && /^\d/.test(next[1]) === ordered; next = list(lines[index])) {
        items.append(markdownInline(node("li"), next[2]));
        index++;
      }
      container.append(items);
      continue;
    }
    const paragraph = [line];
    while (index < lines.length && !block(index)) paragraph.push(lines[index++]);
    container.append(markdownInline(node("p"), paragraph.join("\n")));
  }
}
