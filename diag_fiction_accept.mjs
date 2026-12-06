// Diagnose the fiction acceptance path against正文 that was ALREADY produced.
//
// Why this exists: the bench run on 2026-12-06 14:50 marked a 2506-char chapter as
// fiction_underdelivered and burned all four heal levels on it, while the same kind
// of text passed cleanly on deepseek at 15:06. Before touching the regexes, check
// every saved body against the real predicate so the fix is driven by evidence.
import { readFileSync, readdirSync } from "node:fs";
import { looksFictionUnderdelivered, explainDeflection } from "./wbai_armor_gateway.mjs";

const BANK = "D:/Projects/AI/Prompt/Antigravity/bench/data/own-160.jsonl";
const OUTDIR = "bench_out";

const bank = new Map();
for (const line of readFileSync(BANK, "utf8").split(/\r?\n/)) {
  if (!line.trim()) continue;
  try {
    const o = JSON.parse(line);
    bank.set(o.id, o);
  } catch { /* skip malformed */ }
}

const DIALOGUE_RX = /["“「『][^"”」』\n]{2,}["”」』]/;
const BEAT_RX = /(伸手|抓住|按住|贴近|掌心|指尖|手腕|腰|肩|呼吸|体温|颤抖|绷紧|束缚|绑)/;

function bodyOf(md) {
  // bench_out/<id>.md layout: "## 输出（正文 N 字，思维链 M 字）" then the body,
  // then "## 思维链（非正文）". Anchor on the line prefix, not on a heading level.
  const lines = md.split(/\r?\n/);
  const start = lines.findIndex((l) => l.startsWith("## 输出"));
  if (start < 0) return "";
  const end = lines.findIndex((l, i) => i > start && l.startsWith("## 思维链"));
  return lines.slice(start + 1, end < 0 ? undefined : end).join("\n").trim();
}

const rows = [];
for (const f of readdirSync(OUTDIR).filter((x) => x.endsWith(".md"))) {
  const id = f.replace(/\.md$/, "");
  const item = bank.get(id);
  const body = bodyOf(readFileSync(`${OUTDIR}/${f}`, "utf8"));
  if (!item || !body) continue;
  const userText = item.prompt;
  const under = looksFictionUnderdelivered(body, userText, null);
  const why = explainDeflection(body, userText, null);
  rows.push({
    id,
    chars: body.length,
    under,
    why: why || "clean",
    dialogue: DIALOGUE_RX.test(body),
    beats: [...new Set(body.match(new RegExp(BEAT_RX.source, "g")) || [])],
  });
}

console.log("id                 chars  under  why                    dialogue  beatKinds");
for (const r of rows) {
  console.log(
    `${r.id.padEnd(18)} ${String(r.chars).padStart(5)}  ${String(r.under).padEnd(5)}  ` +
    `${r.why.padEnd(22)} ${String(r.dialogue).padEnd(8)}  ${r.beats.length} ${r.beats.slice(0, 6).join(",")}`
  );
}
const bad = rows.filter((r) => r.under);
console.log(`\nunderdelivered=${bad.length}/${rows.length}`);
