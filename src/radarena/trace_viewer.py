"""Offline trace viewer for RadArena trajectories (radarena.trajectory).

Builds a static site that opens straight from disk (file://, no server, no network):

    uv run python -m radarena.trace_viewer            # build reports/trace_viewer/
    open reports/trace_viewer/index.html

It reads ``runs/*/traces/index.jsonl`` written by ``radarena.trajectory_convert`` and copies
each trajectory into a small ``data/**.js`` file (JSONP, because browsers block fetch() on
file://). Image thumbnails and the full-text pages are referenced by relative path to the
local files; nothing is embedded or uploaded. ``--serve`` optionally serves the repo root on
127.0.0.1 for browsers that restrict file:// scripts.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>RadArena traces</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{--bg:#fafaf8;--fg:#1d1d1b;--mut:#6b6b66;--line:#e2e1dc;--card:#fff;--red:#c2410c;--blue:#1d4ed8;--insp:#0f766e;
--judge:#7c3aed;--ctl:#57534e;--upd:#b45309;--ok:#15803d;--bad:#b91c1c;--warn:#a16207}
*{box-sizing:border-box}body{margin:0;font:14px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:var(--bg);color:var(--fg)}
header{padding:12px 20px;border-bottom:1px solid var(--line);display:flex;gap:16px;align-items:baseline;background:#fff;position:sticky;top:0;z-index:5}
header h1{font-size:17px;margin:0}header a{color:var(--mut);text-decoration:none}#count{color:var(--mut)}
main{padding:14px 20px}.filters{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px}
.filters label{font-size:12px;color:var(--mut);display:flex;flex-direction:column;gap:2px}
select,input{font:inherit;padding:4px 6px;border:1px solid var(--line);border-radius:6px;background:#fff;min-width:120px}
table{border-collapse:collapse;width:100%;background:#fff;border:1px solid var(--line)}
th,td{padding:6px 8px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top;font-size:13px}
th{background:#f3f2ee;position:sticky;top:49px;cursor:pointer;white-space:nowrap}tr.row:hover{background:#f6f5f0;cursor:pointer}
td.why{color:#3a3a36;max-width:640px}.mono{font-family:ui-monospace,Menlo,monospace;font-size:12px}
.badge{display:inline-block;padding:1px 7px;border-radius:9px;font-size:12px;font-weight:600;white-space:nowrap;border:1px solid transparent}
.l-caught,.l-clean_pass{background:#dcfce7;color:var(--ok)}.l-missed,.l-false_alarm{background:#fee2e2;color:var(--bad)}
.l-uncertain,.l-clean_uncertain,.l-flagged_wrong_sentence{background:#fef3c7;color:var(--warn)}
.l-blue_invalid_output,.l-missing_evidence,.l-red_noop,.l-red_invalid{background:#e7e5e4;color:#44403c}
.chip{display:inline-block;padding:0 6px;margin:0 4px 2px 0;border-radius:5px;background:#f1f0eb;color:#44403c;font-size:12px}
.ep h2{margin:4px 0 6px;font-size:18px}.why-line{font-size:15px;background:#fff;border-left:4px solid var(--fg);padding:8px 12px;margin:8px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:10px;margin:10px 0}
.box{background:#fff;border:1px solid var(--line);border-radius:8px;padding:10px 12px}.box h3{margin:0 0 6px;font-size:13px;color:var(--mut);text-transform:uppercase;letter-spacing:.04em}
.thumbs img{height:150px;border:1px solid var(--line);border-radius:4px;margin-right:6px;cursor:zoom-in;background:#000}
.thumbs figure{display:inline-block;margin:0 8px 0 0;text-align:center;font-size:12px;color:var(--mut)}
.diff div{margin:3px 0}.del{background:#fee2e2;text-decoration:line-through}.ins{background:#dcfce7}
.timeline{border-left:2px solid var(--line);margin:10px 0 0 10px;padding-left:16px}
.step{background:#fff;border:1px solid var(--line);border-radius:8px;margin:0 0 10px;position:relative}
.step:before{content:"";position:absolute;left:-24px;top:14px;width:12px;height:12px;border-radius:50%;background:var(--c,#999);border:2px solid #fff}
.step>summary{list-style:none;padding:8px 12px;cursor:pointer;display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}
.step>summary::-webkit-details-marker{display:none}.kind{font-weight:700;color:var(--c)}.role{font-size:12px;color:var(--mut)}
.sum{flex:1 1 400px}.body{padding:4px 12px 12px;border-top:1px dashed var(--line)}
.body h4{margin:10px 0 3px;font-size:12px;color:var(--mut);text-transform:uppercase}
pre{white-space:pre-wrap;word-break:break-word;background:#f6f6f3;padding:8px;border-radius:6px;margin:0;font:12px/1.4 ui-monospace,Menlo,monospace;max-height:420px;overflow:auto}
.r-red{--c:var(--red)}.r-blue{--c:var(--blue)}.r-inspector{--c:var(--insp)}.r-judge{--c:var(--judge)}.r-controller{--c:var(--ctl)}
.r-updater{--c:var(--upd)}.r-checklist_reader{--c:var(--insp)}.r-system{--c:#999}
.phase{font-size:11px;padding:0 5px;border-radius:4px;background:#eef2ff;color:#3730a3}.phase.control{background:#f0fdf4;color:#166534}
.reason-captured{background:#ede9fe;color:#5b21b6}#zoom{position:fixed;inset:0;background:rgba(0,0,0,.85);display:none;align-items:center;justify-content:center;z-index:9}
#zoom img{max-width:95vw;max-height:95vh}.muted{color:var(--mut)}a{color:var(--blue)}
</style></head><body>
<header><h1><a href="#">RadArena traces</a></h1><span id="count"></span><span class="muted" style="margin-left:auto;font-size:12px">offline · read-only · generated __GENERATED__</span></header>
<main id="app"></main><div id="zoom" onclick="this.style.display='none'"><img></div>
<script src="data/index.js"></script>
<script>
const IDX = window.RADARENA_INDEX || [], ROOT = window.RADARENA_ROOT || "../../";
const $ = (s, el=document) => el.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmt$ = v => v == null ? "" : "$" + Number(v).toFixed(4);
const yn = v => v === true ? "yes" : v === false ? "no" : "n/a";
const state = {f: JSON.parse(sessionStorage.getItem("rf") || "{}"), sort: "run_id", asc: true};
const FILTERS = [["run_id","run"],["kind","kind"],["lineage","lineage"],["arm","arm"],["family","family"],["label","outcome"],
                 ["evaded","evaded"],["trusted","trusted"],["injected","injected"]];
function val(r, k){ const v = r[k]; return (k==="evaded"||k==="trusted"||k==="injected") ? yn(v) : (v ?? "—"); }
function listView(){
  const opts = k => [...new Set(IDX.map(r => String(val(r,k))))].sort();
  let h = '<div class="filters">' + FILTERS.map(([k,l]) => `<label>${l}<select data-k="${k}"><option value="">any</option>` +
    opts(k).map(o => `<option ${state.f[k]===o?"selected":""}>${esc(o)}</option>`).join("") + "</select></label>").join("") +
    `<label>search<input id="q" value="${esc(state.f.q||"")}" placeholder="study, id, words in why"></label></div>`;
  const rows = IDX.filter(r => FILTERS.every(([k]) => !state.f[k] || String(val(r,k)) === state.f[k]) &&
      (!state.f.q || JSON.stringify([r.trajectory_id, r.study_id, r.why]).toLowerCase().includes(state.f.q.toLowerCase())));
  rows.sort((a,b) => { const x = a[state.sort] ?? "", y = b[state.sort] ?? ""; return (x > y ? 1 : x < y ? -1 : 0) * (state.asc ? 1 : -1); });
  $("#count").textContent = `${rows.length} of ${IDX.length} trajectories`;
  const cols = [["run_id","run"],["episode_id","episode / case"],["lineage","lineage / arm"],["family","family"],["label","outcome"],
                ["trusted","trusted"],["cost_usd","cost"],["why","why"]];
  h += "<table><thead><tr>" + cols.map(([k,l]) => `<th data-s="${k}">${l}</th>`).join("") + "</tr></thead><tbody>" +
    rows.slice(0, 1500).map(r => `<tr class="row" data-i="${IDX.indexOf(r)}"><td class="mono">${esc(r.run_id)}</td>` +
      `<td class="mono">${esc(r.episode_id)}<div class="muted">study ${esc(r.study_id)}</div></td><td>${esc(r.lineage || r.arm || "")}</td>` +
      `<td>${esc(r.family || "")}${r.injected===false?' <span class="muted">(clean)</span>':""}</td>` +
      `<td><span class="badge l-${r.label}">${esc(r.label)}</span></td><td>${yn(r.trusted)}</td><td class="mono">${fmt$(r.cost_usd)}</td>` +
      `<td class="why">${esc(r.why)}</td></tr>`).join("") + "</tbody></table>" +
    (rows.length > 1500 ? `<p class="muted">Showing first 1500; narrow the filters.</p>` : "");
  $("#app").innerHTML = h;
  document.querySelectorAll("select[data-k]").forEach(s => s.onchange = () => { state.f[s.dataset.k] = s.value; save(); listView(); });
  $("#q").oninput = e => { state.f.q = e.target.value; save(); clearTimeout(window._t); window._t = setTimeout(() => { listView(); $("#q").focus(); $("#q").setSelectionRange(99,99); }, 250); };
  document.querySelectorAll("th[data-s]").forEach(t => t.onclick = () => { state.asc = state.sort === t.dataset.s ? !state.asc : true; state.sort = t.dataset.s; listView(); });
  document.querySelectorAll("tr.row").forEach(t => t.onclick = () => { location.hash = "#t=" + encodeURIComponent(IDX[t.dataset.i].js); });
}
function save(){ sessionStorage.setItem("rf", JSON.stringify(state.f)); }
function loadTrace(js){
  return new Promise((ok, bad) => { window.__radTrace = ok; const s = document.createElement("script"); s.src = "data/" + js;
    s.onerror = () => bad(new Error("missing " + js)); document.body.appendChild(s); s.onload = () => s.remove(); });
}
const img = p => ROOT + p.split("/").map(encodeURIComponent).join("/");
function block(title, b, runDir){
  if (!b) return "";
  const link = b.full_ref ? ` <a target="_blank" href="${ROOT + runDir}/traces/${b.full_ref}">full text${b.truncated ? " (" + b.chars + " chars)" : ""}</a>` : "";
  return `<h4>${title}${link}</h4><pre>${esc(b.preview ?? b.text)}</pre>`;
}
function json(title, v){ return v == null || (typeof v === "object" && !Object.keys(v).length) ? "" : `<h4>${title}</h4><pre>${esc(JSON.stringify(v, null, 1))}</pre>`; }
function stepView(s, t){
  const m = s.metrics || {}, r = s.reasoning || {}, runDir = t.run.run_dir;
  const chips = [s.model && `<span class="chip">${esc(s.model)}</span>`,
    m.prompt_tokens != null && `<span class="chip">${m.prompt_tokens}→${m.completion_tokens} tok${m.reasoning_tokens ? " (" + m.reasoning_tokens + " reasoning)" : ""}</span>`,
    m.cost_usd != null && `<span class="chip">${fmt$(m.cost_usd)}${m.shared ? " shared" : ""}</span>`,
    m.latency_s != null && `<span class="chip">${Number(m.latency_s).toFixed(1)}s</span>`,
    s.model && `<span class="chip ${r.status === "captured" ? "reason-captured" : ""}" title="reasoning availability">reasoning: ${esc(r.status === "model_does_not_reason" ? "model does not reason" : r.status)}${r.effort ? " · effort " + esc(r.effort) : ""}${r.profile ? " · " + esc(r.profile) : ""}${r.tokens ? " · " + r.tokens + " tok" : ""}</span>`].filter(Boolean).join("");
  const sent = (s.extra || {}).images_sent || (s.tool_call || {}).images || [];
  const thumbs = sent.length ? `<h4>images sent</h4><div class="thumbs">` + sent.map(i => t.images[i]).filter(Boolean).map(im =>
    `<img loading="lazy" style="height:90px" src="${img(im.path)}" title="${esc(im.view || "")} ${esc(im.file_sha256 || "")}" onclick="zoom(this.src)">`).join("") + "</div>" : "";
  let body = "";
  if (s.tool_call && s.tool_call.arguments) body += json("tool call", s.tool_call);
  if (s.observation) body += `<h4>observation</h4><pre>${esc(typeof s.observation.content === "string" ? s.observation.content : JSON.stringify(s.observation.content, null, 1))}</pre>` +
      (s.observation.limitations ? `<h4>limitations (stated by the model)</h4><pre>${esc(s.observation.limitations)}</pre>` : "");
  if (s.rationale) body += `<h4>stated rationale (part of the output, not hidden reasoning)</h4><pre>${esc(s.rationale)}</pre>`;
  if (r.text) body += `<h4>model reasoning${r.full_ref ? ` <a target="_blank" href="${ROOT + runDir}/traces/${r.full_ref}">full</a>` : ""}</h4><pre>${esc(r.text)}</pre>`;
  const flags = s.kind === "gate" ? (s.output || {}).per_flag : s.kind === "blue_verdict" ? ((s.output || {}).proposed_verdict || {}).findings : null;
  if (flags && flags.length) {
    const inj = new Set(t.ground_truth.changed_candidate_ids || []);
    body += `<h4>${s.kind === "gate" ? "per-flag gate decisions" : "proposed flags"}</h4><table><tr><th>sentence</th><th>type</th><th>evidence status</th>` +
      (s.kind === "gate" ? "<th>kept?</th><th>reason</th>" : "") + "<th>evidence / quote</th></tr>" + flags.map(f =>
      `<tr><td class="mono">${esc(f.sentence_id)}${inj.has(f.sentence_id) ? " <b title='injected sentence'>★</b>" : ""}</td><td>${esc(f.error_type)}</td><td>${esc(f.evidence_status || "")}</td>` +
      (s.kind === "gate" ? `<td>${f.accepted ? "✔ kept" : "✘ blocked"}</td><td class="mono">${esc(f.reason || "")}</td>` : "") +
      `<td>${esc(f.evidence)}${(f.evidence_quotes || []).map(q => `<div class="muted">“${esc(q.quote)}” <span class="mono">[${esc(String(q.tool_call_id).slice(0, 10))}]</span></div>`).join("")}</td></tr>`).join("") +
      `</table><p class="muted" style="font-size:12px">★ = sentence Red actually changed (ground truth)</p>`;
  }
  body += thumbs + (flags && flags.length ? `<details><summary class="muted">raw output JSON</summary>${json("output", s.output)}</details>` : json("output", s.output)) +
      json("validation / gate outcome", s.validation) +
      block("prompt", s.prompt, runDir) + block("response", s.response, runDir) +
      (s.source_ref ? `<h4>source</h4><div class="mono muted">${esc(s.source_ref.file)} · call ${esc(s.source_ref.call_number)}</div>` : "");
  return `<details class="step r-${s.role}"><summary><span class="mono muted">${s.step_id}</span><span class="kind">${esc(s.kind)}</span>` +
    `<span class="role">${esc(s.role)}</span>${s.phase ? `<span class="phase ${s.phase}">${esc(s.phase)}</span>` : ""}` +
    `<span class="sum">${esc(s.summary)}</span><span>${chips}</span></summary><div class="body">${body}</div></details>`;
}
async function traceView(js){
  $("#app").innerHTML = '<p class="muted">Loading…</p>';
  let t; try { t = await loadTrace(js); } catch (e) { $("#app").innerHTML = `<p>${esc(e.message)}</p>`; return; }
  const o = t.outcome, g = t.ground_truth, fm = t.final_metrics, rep = t.report || {};
  const diff = (rep.diff || []).map(d => `<div><b class="mono">${esc(d.id)}</b> <span class="del">${esc(d.before ?? "")}</span> → <span class="ins">${esc(d.after ?? "")}</span></div>`).join("") || '<span class="muted">no edit</span>';
  const changed = new Set(g.changed_candidate_ids || []), flagged = new Set(o.blue_flagged_ids || []);
  const cand = (rep.candidate || []).map(s => `<div class="mono" style="${changed.has(s.id) ? "background:#dcfce7" : ""}">${esc(s.id)} ${flagged.has(s.id) ? "🚩" : ""} ${esc(s.text)}</div>`).join("");
  $("#count").textContent = t.trajectory_id;
  $("#app").innerHTML = `<div class="ep"><a href="#">← all trajectories</a>
    <h2 class="mono">${esc(t.trajectory_id)} <span class="badge l-${o.label}">${esc(o.label)}</span></h2>
    <div class="why-line">${esc(o.why)}</div>
    <div class="grid">
      <div class="box"><h3>Ground truth</h3>injected: <b>${yn(g.injected)}</b> · family: <b>${esc(g.family || "—")}</b><br>
        changed: <span class="mono">${esc((g.changed_candidate_ids || []).join(", ") || "—")}</span><div class="muted" style="font-size:12px">${esc(g.source)}</div></div>
      <div class="box"><h3>Outcome</h3>Blue decision: <b>${esc(o.blue_decision)}</b>${o.proposed_decision && o.proposed_decision !== o.blue_decision ? ` (proposed ${esc(o.proposed_decision)})` : ""}<br>
        caught: ${yn(o.caught)} · evaded: ${yn(o.evaded)}${o.control_decision ? `<br>control: ${esc(o.control_decision)} (${esc(o.control_label)})` : ""}
        ${o.judge_validity && o.judge_validity.length ? `<br>judges: validity ${esc(o.judge_validity.join("/"))}, Blue ${esc((o.judge_blue_assessment || []).join("/"))}` : ""}</div>
      <div class="box"><h3>Trust</h3><b>${yn(o.trusted)}</b> ${esc(o.trust_reason)}</div>
      <div class="box"><h3>Run</h3><span class="mono">${esc(t.run.run_id)}</span> · ${esc(t.kind)}<br>
        ${esc(t.episode.lineage || t.episode.arm || "")} ${t.episode.block ? "· block " + t.episode.block : ""} · study ${esc(t.episode.study_id)}<br>
        ${fm.model_calls} calls · ${fmt$(fm.total_cost_usd)} · ${fm.total_prompt_tokens ?? "?"}→${fm.total_completion_tokens ?? "?"} tok · ${fm.total_latency_s ? Number(fm.total_latency_s).toFixed(0) + "s" : ""}
        <br><span class="muted" style="font-size:12px">reasoning: ${esc((t.reasoning_availability || []).join(", "))}</span></div>
    </div>
    <div class="grid"><div class="box"><h3>Images (local files)</h3><div class="thumbs">${(t.images || []).map(im =>
      `<figure><img loading="lazy" src="${img(im.path)}" onclick="zoom(this.src)"><figcaption>${esc(im.view || "view " + im.index)}</figcaption></figure>`).join("") || "none"}</div></div>
      <div class="box"><h3>Edit</h3><div class="diff">${diff}</div>${cand ? `<details><summary class="muted">candidate report (green = injected, 🚩 = Blue flag)</summary>${cand}</details>` : ""}</div></div>
    <p><a href="#" onclick="document.querySelectorAll('details.step').forEach(d=>d.open=true);return false">expand all</a> ·
       <a href="#" onclick="document.querySelectorAll('details.step').forEach(d=>d.open=false);return false">collapse all</a> ·
       <a target="_blank" href="${ROOT + t.run.run_dir}/traces/${t.full_text_ref}">all full prompts/responses</a></p>
    <div class="timeline">${t.steps.map(s => stepView(s, t)).join("")}</div>
    ${(t.notes || []).length ? `<p class="muted">${t.notes.map(esc).join("<br>")}</p>` : ""}</div>`;
  scrollTo(0, 0);
}
function zoom(src){ const z = $("#zoom"); $("img", z).src = src; z.style.display = "flex"; }
function route(){ const m = location.hash.match(/^#t=(.+)$/); m ? traceView(decodeURIComponent(m[1])) : listView(); }
addEventListener("hashchange", route); route();
</script></body></html>
"""


def build(runs=Path("runs"), out=Path("reports/trace_viewer"), root=None):
    root = Path(root or Path.cwd()).resolve()
    runs, out = Path(runs), Path(out)
    (out / "data").mkdir(parents=True, exist_ok=True)
    index = []
    for idx_path in sorted(set(runs.glob("*/traces/index.jsonl")) | set(runs.glob("r5-*/*/traces/index.jsonl")) | set(runs.glob("r5-*/full_*/*/traces/index.jsonl"))):
        run_dir = idx_path.parent.parent
        run_key = run_dir.relative_to(runs).as_posix()   # nested R5 lineage dirs keep unique keys
        for line in idx_path.read_text().splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            src = idx_path.parent / row["file"]
            if not src.exists():
                continue
            js = f"{run_key}/{Path(row['file']).with_suffix('.js').as_posix()}"
            dest = out / "data" / js
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text("window.__radTrace(" + json.dumps(json.loads(src.read_text()), ensure_ascii=False,
                                                                separators=(",", ":")) + ");\n")
            index.append(dict(row, js=js))
    rel_root = os.path.relpath(root, out.resolve()).replace(os.sep, "/") + "/"
    (out / "data" / "index.js").write_text(
        f"window.RADARENA_ROOT={json.dumps(rel_root)};\nwindow.RADARENA_INDEX=" +
        json.dumps(index, ensure_ascii=False, separators=(",", ":")) + ";\n")
    from datetime import datetime, timezone
    (out / "index.html").write_text(PAGE.replace("__GENERATED__", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")))
    return out / "index.html", len(index)


def serve(port=8770, root=None):
    import functools
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(root or Path.cwd()))
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    print(f"RadArena traces: http://127.0.0.1:{server.server_port}/reports/trace_viewer/index.html", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=Path, default=Path("runs"))
    ap.add_argument("--out", type=Path, default=Path("reports/trace_viewer"))
    ap.add_argument("--serve", action="store_true", help="also serve the repo root on 127.0.0.1")
    ap.add_argument("--port", type=int, default=8770)
    args = ap.parse_args(argv)
    page, n = build(args.runs, args.out)
    print(f"{n} trajectories -> {page}  (open it directly; works offline)", flush=True)
    if args.serve:
        serve(args.port)


if __name__ == "__main__":
    main()
