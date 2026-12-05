<script setup lang="ts">
import { computed } from "vue";
import hljs from "highlight.js/lib/core";
import cLanguage from "highlight.js/lib/languages/c";
import cppLanguage from "highlight.js/lib/languages/cpp";
import javaLanguage from "highlight.js/lib/languages/java";
import pythonLanguage from "highlight.js/lib/languages/python";

const props = defineProps<{ content: string }>();

hljs.registerLanguage("c", cLanguage);
hljs.registerLanguage("cpp", cppLanguage);
hljs.registerLanguage("java", javaLanguage);
hljs.registerLanguage("python", pythonLanguage);

const CODE_LANGS = new Set(["c", "cpp", "java", "python"]);

function escapeHtml(source: string): string {
  return source
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function renderCode(code: string, lang: string): string {
  const safeLang = CODE_LANGS.has(lang) ? lang : "";
  let body: string;
  try {
    body = safeLang
      ? hljs.highlight(code, { language: safeLang, ignoreIllegals: true }).value
      : escapeHtml(code);
  } catch {
    body = escapeHtml(code);
  }
  const label = safeLang ? `<span class="md-code-lang">${safeLang}</span>` : "";
  return `<pre class="md-code">${label}<code class="hljs">${body}</code></pre>`;
}

function inline(text: string): string {
  const codes: string[] = [];
  let out = escapeHtml(text).replace(/`([^`\n]+)`/g, (_match, code: string) => {
    codes.push(code);
    return `\u0000${codes.length - 1}\u0000`;
  });
  out = out.replace(/\*\*([^*\n]+)\*\*/g, "<strong>$1</strong>");
  out = out.replace(/(^|[^*])\*([^*\n]+)\*/g, "$1<em>$2</em>");
  out = out.replace(/~~([^~\n]+)~~/g, "<del>$1</del>");
  out = out.replace(/\[([^\]]+)]\(([^)\s]+)\)/g, (_match, label: string, href: string) => {
    if (!/^(https?:\/\/|\/)/i.test(href)) {
      return label;
    }
    return `<a href="${href}" target="_blank" rel="noopener noreferrer">${label}</a>`;
  });
  out = out.replace(/\u0000(\d+)\u0000/g, (_match, index: string) => `<code>${codes[Number(index)]}</code>`);
  return out;
}

function renderMarkdown(source: string): string {
  const lines = (source || "").replace(/\r\n?/g, "\n").split("\n");
  const out: string[] = [];
  let listType: "ul" | "ol" | null = null;
  const closeList = () => {
    if (listType) {
      out.push(`</${listType}>`);
      listType = null;
    }
  };
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    const fence = line.match(/^```(\w*)\s*$/);
    if (fence) {
      closeList();
      const lang = (fence[1] || "").toLowerCase();
      const buffer: string[] = [];
      i++;
      while (i < lines.length && !/^\s*```\s*$/.test(lines[i])) {
        buffer.push(lines[i]);
        i++;
      }
      i++;
      out.push(renderCode(buffer.join("\n"), lang));
      continue;
    }
    if (!line.trim()) {
      closeList();
      i++;
      continue;
    }
    const heading = line.match(/^(#{1,4})\s+(.*)$/);
    if (heading) {
      closeList();
      const level = heading[1].length + 1;
      out.push(`<h${level}>${inline(heading[2])}</h${level}>`);
      i++;
      continue;
    }
    if (/^\s*(-{3,}|\*{3,})\s*$/.test(line)) {
      closeList();
      out.push("<hr />");
      i++;
      continue;
    }
    if (/^\s*>\s?/.test(line)) {
      closeList();
      const buffer: string[] = [];
      while (i < lines.length && /^\s*>\s?/.test(lines[i])) {
        buffer.push(lines[i].replace(/^\s*>\s?/, ""));
        i++;
      }
      out.push(`<blockquote>${inline(buffer.join(" "))}</blockquote>`);
      continue;
    }
    const unordered = line.match(/^\s*[-*+]\s+(.*)$/);
    const ordered = line.match(/^\s*\d+\.\s+(.*)$/);
    if (unordered || ordered) {
      const type = unordered ? "ul" : "ol";
      if (listType !== type) {
        closeList();
        out.push(`<${type}>`);
        listType = type;
      }
      out.push(`<li>${inline((unordered ?? ordered)![1])}</li>`);
      i++;
      continue;
    }
    closeList();
    const paragraph: string[] = [line];
    i++;
    while (
      i < lines.length
      && lines[i].trim()
      && !/^```/.test(lines[i])
      && !/^#{1,4}\s/.test(lines[i])
      && !/^\s*([-*+]|\d+\.)\s/.test(lines[i])
      && !/^\s*>/.test(lines[i])
    ) {
      paragraph.push(lines[i]);
      i++;
    }
    out.push(`<p>${paragraph.map(inline).join("<br />")}</p>`);
  }
  closeList();
  return out.join("\n") || '<p class="md-empty">（暂无内容）</p>';
}

const html = computed(() => renderMarkdown(props.content));
</script>

<template>
  <div class="md-body" v-html="html"></div>
</template>

<style scoped>
.md-body { font-size: 14px; line-height: 1.75; color: #344054; word-break: break-word; }
.md-body :deep(h2),
.md-body :deep(h3),
.md-body :deep(h4),
.md-body :deep(h5) { margin: 18px 0 8px; color: #101828; line-height: 1.4; }
.md-body :deep(h2) { font-size: 19px; }
.md-body :deep(h3) { font-size: 17px; }
.md-body :deep(h4) { font-size: 15px; }
.md-body :deep(h5) { font-size: 14px; }
.md-body :deep(p) { margin: 8px 0; }
.md-body :deep(a) { color: #2563eb; text-decoration: none; }
.md-body :deep(a:hover) { text-decoration: underline; }
.md-body :deep(ul),
.md-body :deep(ol) { margin: 8px 0; padding-left: 22px; }
.md-body :deep(li) { margin: 3px 0; }
.md-body :deep(blockquote) { margin: 10px 0; padding: 8px 14px; border-left: 3px solid #bfdbfe; background: #f8fbff; color: #475467; border-radius: 0 8px 8px 0; }
.md-body :deep(hr) { border: none; border-top: 1px solid #eaecf0; margin: 16px 0; }
.md-body :deep(code) { padding: 1px 5px; border-radius: 4px; background: #f2f4f7; color: #b42318; font-size: 12.5px; font-family: "JetBrains Mono", Consolas, monospace; }
.md-body :deep(.md-code) { position: relative; margin: 12px 0; padding: 14px 16px; background: #0f172a; border-radius: 10px; overflow-x: auto; }
.md-body :deep(.md-code code) { padding: 0; background: none; color: #e2e8f0; font-size: 12.5px; line-height: 1.65; font-family: "JetBrains Mono", Consolas, monospace; }
.md-body :deep(.md-code-lang) { position: absolute; top: 6px; right: 10px; font-size: 10px; letter-spacing: .06em; text-transform: uppercase; color: #64748b; }
.md-body :deep(.md-empty) { color: #98a2b3; }
.md-body :deep(.hljs-keyword),
.md-body :deep(.hljs-selector-tag) { color: #c792ea; }
.md-body :deep(.hljs-string) { color: #a5d6a7; }
.md-body :deep(.hljs-number),
.md-body :deep(.hljs-literal) { color: #f78c6c; }
.md-body :deep(.hljs-comment) { color: #64748b; font-style: italic; }
.md-body :deep(.hljs-title),
.md-body :deep(.hljs-function) { color: #82aaff; }
.md-body :deep(.hljs-type),
.md-body :deep(.hljs-built_in) { color: #ffcb6b; }
</style>
