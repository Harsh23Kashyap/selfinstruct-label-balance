(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const a of document.querySelectorAll('link[rel="modulepreload"]'))r(a);new MutationObserver(a=>{for(const n of a)if(n.type==="childList")for(const c of n.addedNodes)c.tagName==="LINK"&&c.rel==="modulepreload"&&r(c)}).observe(document,{childList:!0,subtree:!0});function i(a){const n={};return a.integrity&&(n.integrity=a.integrity),a.referrerPolicy&&(n.referrerPolicy=a.referrerPolicy),a.crossOrigin==="use-credentials"?n.credentials="include":a.crossOrigin==="anonymous"?n.credentials="omit":n.credentials="same-origin",n}function r(a){if(a.ep)return;a.ep=!0;const n=i(a);fetch(a.href,n)}})();async function M(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const t=await e.json();if(t.schema!==1||!Array.isArray(t.claims))throw new Error("unexpected data shape");return t}function P(e,t,i,r){const a={schema:1,package_version:i.package_version,data_sha256:i.data_sha256,claim_ids:r,exported_at:new Date().toISOString(),...t},n=new Blob([JSON.stringify(a,null,1)],{type:"application/json"}),c=document.createElement("a");c.href=URL.createObjectURL(n),c.download=e,c.click(),URL.revokeObjectURL(c.href)}const x=window.matchMedia("(prefers-reduced-motion: reduce)");class N{constructor(t,i,r,a){this.steps=t,this.intervalMs=i,this.onStep=r,this.onState=a,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(x.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(t){this.step=Math.max(0,Math.min(t,this.steps-1)),this.onStep(this.step)}stop(t){window.clearInterval(this.timer),this.timer=void 0,this.onState(t)}}function B(e,t){try{const i=localStorage.getItem(e);if(!i)return t;const r=JSON.parse(i);return typeof r=="object"&&r!==null?{...t,...r}:t}catch{return t}}function U(e,t){try{localStorage.setItem(e,JSON.stringify(t))}catch{}}const T="selfinstruct-labels-prefs",b=document.querySelector("#status"),j=document.querySelector("#error"),h=document.querySelector("#app"),y=e=>e.replace(/[&<>"]/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[t]),g=e=>e.instances.filter(t=>t.label==="yes").length;function d(e,t){const i=e.claims.find(r=>r.id===t);if(!i)throw new Error(`claim ${t} missing`);return y(i.text)}function R(e){const t=e.instances.map(i=>`<span class="mark ${i.label}" aria-hidden="true"></span>`).join("");return`<span class="tally" role="img" aria-label="${g(e)} yes and ${e.instances.length-g(e)} no">${t}</span>`}function F(e,t){const l=o=>24+(o-.44)/.12000000000000005*592,S=28+56*e.length+32,C=e.map((o,v)=>{const m=28+56*v+30,L=o.claim==="C5"?' stroke-dasharray="6 4"':"";return`<g class="stroke-row" data-row="${v}">
      <text x="24" y="${m-12}" class="row-label">${y(o.name)}</text>
      <line x1="${l(o.ci95[0])}" x2="${l(o.ci95[1])}" y1="${m}" y2="${m}" class="stroke"${L}/>
      <line x1="${l(o.share)}" x2="${l(o.share)}" y1="${m-7}" y2="${m+7}" class="tick"/>
    </g>`}).join(""),u=S-24,$=[t[0],.5,t[1]].map(o=>`<line x1="${l(o)}" x2="${l(o)}" y1="${u-4}" y2="${u+4}" class="axis"/><text x="${l(o)}" y="${u+18}" text-anchor="middle" class="axis-label">${o===.5?"0.5":o.toFixed(2)}</text>`).join("");return`<svg viewBox="0 0 640 ${S+4}" role="img" aria-labelledby="ruler-title ruler-desc">
    <title id="ruler-title">Yes share with 95% intervals against the sealed margin</title>
    <desc id="ruler-desc">Four intervals, each listed in the table below the chart. All four sit inside the shaded margin.</desc>
    <rect x="${l(t[0])}" y="20" width="${l(t[1])-l(t[0])}" height="${u-28}" class="band"/>
    ${C}
    <line x1="24" x2="616" y1="${u}" y2="${u}" class="axis"/>${$}
  </svg>`}function H(e){const t=e.instruction.length>70?`${e.instruction.slice(0,70)}...`:e.instruction;return`<option value="${e.case_id}">Task ${e.cohort_rank}: ${y(t)} (${e.instances.length} instances)</option>`}function O(e,t){const i=e.instances.map(r=>`<li><span class="mark ${r.label}" aria-hidden="true"></span><span class="lab">${r.label}</span><pre>${y(r.input||"(empty input)")}</pre></li>`).join("");return`<article class="case" aria-labelledby="case-${t}-h">
    <h3 id="case-${t}-h">Task ${e.cohort_rank} in cohort order</h3>
    <p class="instr">${y(e.instruction)}</p>
    <p class="count">${R(e)} ${g(e)} of ${e.instances.length} labelled yes</p>
    <ol class="instances">${i}</ol>
  </article>`}function Y(e){const t=e.cases,i=e.intervals,r=e.margin,a=B(T,{a:t[0].case_id,b:t.find(s=>s.instances.length>=3)?.case_id??t[1].case_id}),n=s=>t.find(p=>p.case_id===s)??t[0],c=t.find(s=>s.instances.length>=4)??t[0],_=t.map(H).join("");h.innerHTML=`
  <section class="first" aria-labelledby="q">
    <div class="lead">
      <h1 id="q">How often does Self-Instruct generate a yes label?</h1>
      <p><strong>About 51% of 989 yes-or-no instances had a yes label. Most tasks contained just one example of each answer.</strong></p>
      <p class="paper-line">Self-Instruct generates instruction data from a language model. For classification tasks the paper has the model write the label first and the input second, because inputs written first leaned toward one label. Its limitations section names balanced labels as hard and gives no number.</p>
      <h2 class="finding-h">Yes/no labels in 500 Self-Instruct evaluation tasks</h2>
      <p class="finding">${d(e,"C1")}</p>
      <p class="caveat">${d(e,"C4")}</p>
      <h2 class="finding-h">Human-written SuperNI control</h2>
      <p>${d(e,"C5")}</p>
      <p><a class="action" href="#viewer">Open the case viewer</a></p>
    </div>
    <figure class="saved" aria-labelledby="saved-cap">
      <figcaption id="saved-cap">One saved task from the cohort, as generated</figcaption>
      <p class="instr">${y(c.instruction)}</p>
      <ol class="instances compact">${c.instances.map(s=>`<li><span class="mark ${s.label}" aria-hidden="true"></span><span class="lab">${s.label}</span><pre>${y(s.input)}</pre></li>`).join("")}</ol>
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
    <div class="scroll-region" tabindex="0" role="region" aria-label="Interval chart">${F(i,r)}</div>
    <div class="scroll-region" tabindex="0" role="region" aria-label="Values behind the chart"><table class="iv-table">
      <caption>Values behind the chart</caption>
      <thead><tr><th scope="col">Setting</th><th scope="col">Instances</th><th scope="col">Share</th><th scope="col">95% interval</th></tr></thead>
      <tbody>${i.map(s=>`<tr><th scope="row">${y(s.name)}</th><td>${s.instances.toLocaleString("en-US")}</td><td>${s.share.toFixed(4)}</td><td>[${s.ci95[0].toFixed(4)}, ${s.ci95[1].toFixed(4)}]</td></tr>`).join("")}</tbody>
    </table></div>
    <p class="note">The SuperNI stroke is dashed because that control is descriptive only; no difference between the two sources was tested.</p>
  </section>

  <section id="viewer" aria-labelledby="viewer-h" class="viewer">
    <h2 id="viewer-h">Case viewer: real generated tasks from the evaluation cohort</h2>
    <p>Pick two tasks from the ${t.length} saved here, read each generated input with the label the model wrote, and export the comparison. The saved tasks include all tasks in the cohort with three or more yes/no instances.</p>
    <p class="redaction">Generated text is shown as released, except that email addresses, phone numbers and full personal names were replaced with [redacted] (${e.redactions} replacements in these tasks).</p>
    <div class="pickers">
      <label>Task A <select id="pick-a">${_}</select></label>
      <label>Task B <select id="pick-b">${_}</select></label>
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
      <p>${d(e,"C7")}</p>
      <p>The mean instruction, input and output lengths and the ROUGE-L overlap shape on a development slice also fell within the stated tolerance. This is a replay of the released file, not a regeneration with the model.</p>
    </details>
    <details><summary>Our extension: label balance in the evaluation cohort</summary>
      <p>${d(e,"C1")}</p>
      <p>${d(e,"C2")}</p>
      <p>${d(e,"C3")}</p>
      <p>${d(e,"C4")}</p>
      <p>${d(e,"C6")}</p>
    </details>
    <details><summary>Split rule wording</summary>
      <p>${d(e,"C9")}</p>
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
      <p>${d(e,"C8")}</p>
      <p>${d(e,"C10")}</p>
    </details>
    <details><summary>Sources and licenses</summary>
      <ul>
        <li>Paper: Self-Instruct: Aligning Language Models with Self-Generated Instructions, arXiv 2212.10560.</li>
        <li>Data and code: github.com/yizhongw/self-instruct, Apache License 2.0. Task text shown here comes from its released generations.</li>
        <li>Interface review used the Unslop signs list by Damir Sokolovsky, CC BY 4.0.</li>
      </ul>
    </details>
  </section>`;const w=h.querySelector("#pick-a"),l=h.querySelector("#pick-b");w.value=n(a.a).case_id,l.value=n(a.b).case_id;const S=h.querySelector("#compare"),C=h.querySelector("#compare-line"),u=()=>{const s=n(w.value),p=n(l.value);S.innerHTML=O(s,"a")+O(p,"b");const f=s.case_id===p.case_id?"Both pickers show the same task.":`Task A has ${g(s)} of ${s.instances.length} yes; task B has ${g(p)} of ${p.instances.length} yes.`;C.textContent=f,U(T,{a:s.case_id,b:p.case_id})};w.addEventListener("change",u),l.addEventListener("change",u),u(),h.querySelector("#export").addEventListener("click",()=>{const s=n(w.value),p=n(l.value),f=k=>({case_id:k.case_id,cohort_rank:k.cohort_rank,labels:k.instances.map(A=>A.label),yes:g(k),instances:k.instances.length});P("selfinstruct-label-comparison.json",{task_a:f(s),task_b:f(p)},e,["C1","C3","C4"])});const $=Array.from(h.querySelectorAll(".stroke-row")),o=h.querySelector("#play"),v=h.querySelector("#pause"),m=h.querySelector("#playstate"),L=s=>$.forEach((p,f)=>p.classList.toggle("dim",f>s)),I=new N($.length,600,L,s=>{m.textContent=s}),E=()=>{o.hidden=x.matches,v.hidden=x.matches,m.hidden=x.matches,L($.length-1)};x.addEventListener("change",E),E(),o.addEventListener("click",()=>{I.reset(),I.play()}),v.addEventListener("click",()=>I.pause())}async function q(){b.setAttribute("aria-busy","true"),b.textContent="Loading saved results",j.hidden=!0;try{const e=await M();Y(e),h.hidden=!1,h.setAttribute("data-ready",""),b.setAttribute("aria-busy","false"),b.textContent="Saved results loaded"}catch{b.setAttribute("aria-busy","false"),b.textContent="",j.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{q()});q();
