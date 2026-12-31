import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Instance { input: string; output: string; label: "yes" | "no" }
interface Case { case_id: string; cohort_rank: number; instruction: string; instances: Instance[] }
interface Interval { name: string; claim: string; share: number; ci95: [number, number]; instances: number }

const PREFS_KEY = "selfinstruct-labels-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const yesCount = (c: Case) => c.instances.filter((i) => i.label === "yes").length;

function claimText(data: StudyData, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return esc(c.text);
}

function tally(c: Case): string {
  const marks = c.instances.map((i) => `<span class="mark ${i.label}" aria-hidden="true"></span>`).join("");
  return `<span class="tally" role="img" aria-label="${yesCount(c)} yes and ${c.instances.length - yesCount(c)} no">${marks}</span>`;
}

function ruler(intervals: Interval[], margin: [number, number]): string {
  const lo = 0.44, hi = 0.56, w = 640, left = 24, right = 24, rowH = 56, top = 28;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (w - left - right);
  const h = top + rowH * intervals.length + 32;
  const rows = intervals.map((iv, i) => {
    const y = top + rowH * i + 30;
    const dash = iv.claim === "C5" ? ' stroke-dasharray="6 4"' : "";
    return `<g class="stroke-row" data-row="${i}">
      <text x="${left}" y="${y - 12}" class="row-label">${esc(iv.name)}</text>
      <line x1="${x(iv.ci95[0])}" x2="${x(iv.ci95[1])}" y1="${y}" y2="${y}" class="stroke"${dash}/>
      <line x1="${x(iv.share)}" x2="${x(iv.share)}" y1="${y - 7}" y2="${y + 7}" class="tick"/>
    </g>`;
  }).join("");
  const axisY = h - 24;
  const ticks = [margin[0], 0.5, margin[1]].map((v) => `<line x1="${x(v)}" x2="${x(v)}" y1="${axisY - 4}" y2="${axisY + 4}" class="axis"/><text x="${x(v)}" y="${axisY + 18}" text-anchor="middle" class="axis-label">${v === 0.5 ? "0.5" : v.toFixed(2)}</text>`).join("");
  return `<svg viewBox="0 0 ${w} ${h + 4}" role="img" aria-labelledby="ruler-title ruler-desc">
    <title id="ruler-title">Yes share with 95% intervals against the sealed margin</title>
    <desc id="ruler-desc">Four intervals, each listed in the table below the chart. All four sit inside the shaded margin.</desc>
    <rect x="${x(margin[0])}" y="${top - 8}" width="${x(margin[1]) - x(margin[0])}" height="${axisY - top}" class="band"/>
    ${rows}
    <line x1="${left}" x2="${w - right}" y1="${axisY}" y2="${axisY}" class="axis"/>${ticks}
  </svg>`;
}

function caseOption(c: Case): string {
  const label = c.instruction.length > 70 ? `${c.instruction.slice(0, 70)}...` : c.instruction;
  return `<option value="${c.case_id}">Task ${c.cohort_rank}: ${esc(label)} (${c.instances.length} instances)</option>`;
}

function caseCard(c: Case, slot: string): string {
  const rows = c.instances.map((i) => `<li><span class="mark ${i.label}" aria-hidden="true"></span><span class="lab">${i.label}</span><pre>${esc(i.input || "(empty input)")}</pre></li>`).join("");
  return `<article class="case" aria-labelledby="case-${slot}-h">
    <h3 id="case-${slot}-h">Task ${c.cohort_rank} in cohort order</h3>
    <p class="instr">${esc(c.instruction)}</p>
    <p class="count">${tally(c)} ${yesCount(c)} of ${c.instances.length} labelled yes</p>
    <ol class="instances">${rows}</ol>
  </article>`;
}

function render(data: StudyData): void {
  const cases = data.cases as Case[];
  const intervals = data.intervals as Interval[];
  const margin = data.margin as [number, number];
  const prefs = readPrefs(PREFS_KEY, { a: cases[0].case_id, b: cases.find((c) => c.instances.length >= 3)?.case_id ?? cases[1].case_id });
  const byId = (id: string) => cases.find((c) => c.case_id === id) ?? cases[0];
  const saved = cases.find((c) => c.instances.length >= 4) ?? cases[0];
  const options = cases.map(caseOption).join("");

  app.innerHTML = `
  <section class="first" aria-labelledby="q">
    <div class="lead">
      <h1 id="q">How often does Self-Instruct generate a yes label?</h1>
      <p><strong>About 51% of 989 yes-or-no instances had a yes label. Most tasks contained just one example of each answer.</strong></p>
      <p class="paper-line">Self-Instruct generates instruction data from a language model. For classification tasks the paper has the model write the label first and the input second, because inputs written first leaned toward one label. Its limitations section names balanced labels as hard and gives no number.</p>
      <h2 class="finding-h">Yes/no labels in 500 Self-Instruct evaluation tasks</h2>
      <p class="finding">${claimText(data, "C1")}</p>
      <p class="caveat">${claimText(data, "C4")}</p>
      <h2 class="finding-h">Human-written SuperNI control</h2>
      <p>${claimText(data, "C5")}</p>
      <p><a class="action" href="#viewer">Open the case viewer</a></p>
    </div>
    <figure class="saved" aria-labelledby="saved-cap">
      <figcaption id="saved-cap">One saved task from the cohort, as generated</figcaption>
      <p class="instr">${esc(saved.instruction)}</p>
      <ol class="instances compact">${saved.instances.map((i) => `<li><span class="mark ${i.label}" aria-hidden="true"></span><span class="lab">${i.label}</span><pre>${esc(i.input)}</pre></li>`).join("")}</ol>
      <p class="legend"><span class="mark yes" aria-hidden="true"></span> yes <span class="mark no" aria-hidden="true"></span> no</p>
    </figure>
  </section>

  <section aria-labelledby="ruler-h" class="chart">
    <h2 id="ruler-h">Yes share in each setting, against the sealed 0.45 to 0.55 margin</h2>
    <div class="controls">
      <button id="play" type="button">Draw intervals</button>
      <button id="pause" type="button">Pause</button>
      <span id="playstate" aria-live="polite">ready</span>
    </div>
    <div class="scroll-region" tabindex="0" role="region" aria-label="Interval chart">${ruler(intervals, margin)}</div>
    <div class="scroll-region" tabindex="0" role="region" aria-label="Values behind the chart"><table class="iv-table">
      <caption>Values behind the chart</caption>
      <thead><tr><th scope="col">Setting</th><th scope="col">Instances</th><th scope="col">Share</th><th scope="col">95% interval</th></tr></thead>
      <tbody>${intervals.map((iv) => `<tr><th scope="row">${esc(iv.name)}</th><td>${iv.instances.toLocaleString("en-US")}</td><td>${iv.share.toFixed(4)}</td><td>[${iv.ci95[0].toFixed(4)}, ${iv.ci95[1].toFixed(4)}]</td></tr>`).join("")}</tbody>
    </table></div>
    <p class="note">The SuperNI stroke is dashed because that control is descriptive only; no difference between the two sources was tested.</p>
  </section>

  <section id="viewer" aria-labelledby="viewer-h" class="viewer">
    <h2 id="viewer-h">Case viewer: real generated tasks from the evaluation cohort</h2>
    <p>Pick two tasks from the ${cases.length} saved here, read each generated input with the label the model wrote, and export the comparison. The saved tasks include all tasks in the cohort with three or more yes/no instances.</p>
    <p class="redaction">Generated text is shown as released, except that email addresses, phone numbers and full personal names were replaced with [redacted] (${data.redactions as number} replacements in these tasks).</p>
    <div class="pickers">
      <label>Task A <select id="pick-a">${options}</select></label>
      <label>Task B <select id="pick-b">${options}</select></label>
    </div>
    <div class="compare" id="compare"></div>
    <p id="compare-line" class="compare-line" aria-live="polite"></p>
    <button id="export" type="button">Export comparison (JSON)</button>
    <p class="note">The export carries the data hash and claim ids; <code>tools/check_export.py</code> in the repository checks it against the published data.</p>
  </section>

  <section class="disclosures" aria-labelledby="more-h">
    <h2 id="more-h">The paper, our reproduction and our extension</h2>
    <details><summary>What the paper set out to do</summary>
      <p>Self-Instruct asks whether a language model can write its own instruction-tuning data. Starting from a small pool of human-written seed tasks, the model proposes new instructions, decides whether each is a classification task, and writes instances for it. Near-duplicate instructions are filtered by ROUGE-L overlap. The paper then finetunes the model on the result and evaluates it.</p>
    </details>
    <details><summary>What we reproduced, and how close we came</summary>
      <p>${claimText(data, "C7")}</p>
      <p>The mean instruction, input and output lengths and the ROUGE-L overlap shape on a development slice also fell within the stated tolerance. This is a replay of the released file, not a regeneration with the model.</p>
    </details>
    <details><summary>Our extension: label balance in the evaluation cohort</summary>
      <p>${claimText(data, "C1")}</p>
      <p>${claimText(data, "C2")}</p>
      <p>${claimText(data, "C3")}</p>
      <p>${claimText(data, "C4")}</p>
      <p>${claimText(data, "C6")}</p>
    </details>
    <details><summary>Split rule wording</summary>
      <p>${claimText(data, "C9")}</p>
    </details>
    <details><summary>Methods and limits</summary>
      <ul>
        <li>Labels are exact matches on yes or no (and true or false for the secondary measure) after light normalization; other label words are not counted.</li>
        <li>The released file has no classification flag, so the study cannot restrict to the paper's own classification tasks.</li>
        <li>No model was run. The study reads released outputs and says nothing about other models or prompts.</li>
        <li>Intervals come from a bootstrap that resamples whole tasks.</li>
      </ul>
    </details>
    <details><summary>Evidence</summary>
      <p>${claimText(data, "C8")}</p>
      <p>${claimText(data, "C10")}</p>
    </details>
    <details><summary>Sources and licenses</summary>
      <ul>
        <li>Paper: Self-Instruct: Aligning Language Models with Self-Generated Instructions, arXiv 2212.10560.</li>
        <li>Data and code: github.com/yizhongw/self-instruct, Apache License 2.0. Task text shown here comes from its released generations.</li>
        <li>Interface review used the Unslop signs list by Damir Sokolovsky, CC BY 4.0.</li>
      </ul>
    </details>
  </section>`;

  const pickA = app.querySelector<HTMLSelectElement>("#pick-a")!;
  const pickB = app.querySelector<HTMLSelectElement>("#pick-b")!;
  pickA.value = byId(prefs.a).case_id;
  pickB.value = byId(prefs.b).case_id;
  const compare = app.querySelector<HTMLElement>("#compare")!;
  const line = app.querySelector<HTMLElement>("#compare-line")!;
  const update = () => {
    const a = byId(pickA.value), b = byId(pickB.value);
    compare.innerHTML = caseCard(a, "a") + caseCard(b, "b");
    const both = a.case_id === b.case_id ? "Both pickers show the same task." : `Task A has ${yesCount(a)} of ${a.instances.length} yes; task B has ${yesCount(b)} of ${b.instances.length} yes.`;
    line.textContent = both;
    writePrefs(PREFS_KEY, { a: a.case_id, b: b.case_id });
  };
  pickA.addEventListener("change", update);
  pickB.addEventListener("change", update);
  update();

  app.querySelector("#export")!.addEventListener("click", () => {
    const a = byId(pickA.value), b = byId(pickB.value);
    const summary = (c: Case) => ({ case_id: c.case_id, cohort_rank: c.cohort_rank, labels: c.instances.map((i) => i.label), yes: yesCount(c), instances: c.instances.length });
    downloadJson("selfinstruct-label-comparison.json", { task_a: summary(a), task_b: summary(b) }, data, ["C1", "C3", "C4"]);
  });

  const rows = Array.from(app.querySelectorAll<SVGGElement>(".stroke-row"));
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = app.querySelector<HTMLButtonElement>("#pause")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;
  const show = (n: number) => rows.forEach((r, i) => r.classList.toggle("dim", i > n));
  const playback = new Playback(rows.length, 600, show, (s) => { playState.textContent = s; });
  const syncMotion = () => {
    playBtn.hidden = reducedMotion.matches;
    pauseBtn.hidden = reducedMotion.matches;
    playState.hidden = reducedMotion.matches;
    show(rows.length - 1);
  };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();
  playBtn.addEventListener("click", () => { playback.reset(); playback.play(); });
  pauseBtn.addEventListener("click", () => playback.pause());
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
