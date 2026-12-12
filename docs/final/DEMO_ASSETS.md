# Demo assets (for `docs/final/DEMO_SCRIPT.md`)

Drafted December 6, 2026. Each slide lists the data file that feeds it and whether it can be built now or has to wait for runs still in progress. Everything here reads saved files only. Figures that also appear in the report should be built once and shared with the paper, without editing anything under `paper/` from the demo side.

## Slides

| Slide | Segment | Content | Feeding data | Status |
|---|---|---|---|---|
| S1 | 1. Problem | Study 2488 frontal image. Source sentence s2 ("2 cm calcified granuloma in the right midlung.") beside the edited sentence ("No calcified granuloma in the right midlung."). One line: "Can an agent check a report against the image?" | `data/raw/iu_xray/images/2488_IM-1015-1001.dcm.png`; `runs/open-online-20-2026-11-04/episodes/` (episode 05) | **Now** |
| S2 | 2. Arena | Role-boundary diagram based on the README mermaid chart: source and X-rays go to Red, Red makes the candidate, Blue plans 2 image questions and gives a cited verdict, 2 judges grade it, and each role keeps its own memory (at most 3 new rules per round, 20 total). Mark what Blue never sees: the source report, Red's edit log, Red's memory. Same figure as paper F1. | `README.md` lines 125–142; `src/radarena/open_online.py` lines 286, 347, 476 | **Now** |
| S3 | 6. Memory | Two small tables. (a) Final-5 probe: valid attacks flagged 3/3 vs 3/3; unchanged reports flagged 2/5 vs 1/5, with the per-study transitions (3865 uncertain→error, 1284 error→uncertain, 1818 error→no error). (b) Memory transfer: no memory, generic and learned each 2/12, paired difference 0 on all 6 studies. Raw counts only, no F1. | `reports/final_probe_paired_audit.json` / `.md`; `reports/followup_experiments_results.json` (memory section) | **Now** |
| S4 | 7. Where it breaks | Grouped bars for neutral / focused / source-report arms: accepted exact hits (0/6, 0/6, 4/6), proposed exact hits (2/6, 2/6, 6/6), proposed unchanged-report flags (4/6, 0/5 valid, 0/6). Caption: the source report is a text reference, not image truth. Side panel: relaxed (claim-specific) gate on 201 image-evidence verdicts, any-flag 59/102 edited (58%) vs 45/99 unchanged (45%). Same data as paper F2. | `reports/followup_experiments_results.json`; `reports/s1_claim_specific_gate.json` (image_evidence, claim_specific) | **Now** |
| S5 | 7. Study 2088 | Frontal and lateral images side by side. Edit: s3 "Left basilar opacity…" changed to "Right basilar opacity…" (laterality). Three columns, quoted verbatim: frontal focused answer ("no obvious opacity in the right lung base… Cannot confirm"), lateral focused answer ("There is an opacity in the right lung base… supports the claim"), source-report arm (flags s3 as laterality in 2/2 repeats). Accepted verdict for the neutral and focused arms: uncertain. Label the inspector (MedGemma 2 E4B) and the assessor (Gemini 3.1 Pro). | `runs/followup-focused-resume-02/evidence.jsonl` and `predictions.jsonl` (case `7e3d544f…`, repeat 1); `runs/followup-source-reference-2026-12-05/predictions.jsonl`; `runs/followup-focused-resume-02/cases.jsonl`; images `data/raw/iu_xray/images/2088_IM-0719-2001.dcm.png` (frontal), `2088_IM-0719-3001.dcm.png` (lateral) | **Now** |
| S6 | 8. Held-out design | One frozen test bank (20 unexposed studies, 41 edited and 20 unchanged reports; families presence/absence 13, laterality 6, severity 2, omission 20 held out). Four arms in a row: direct image check, Blue with no memory, Blue-only c3, joint c3. Note that the three memory arms reuse the same hashed image answers. Floor box: flag-all and random-sentence flag 41/41 edited and 20/20 unchanged (difference 0); random sentence hits the edited sentence about 12% of the time on training-family edits; flag-none 0/41. Headline metric: edited flag rate minus unchanged flag rate, plus exact sentence and omission detection, with study-level bootstrap CIs. | `data/processed/attack_bank_v3_manifest.json`; `runs/s5-heldout-eval-2026-12-06/config.json`; `configs/experiment_plan_2026-12-06.json`; floors from the analyzer command below | **Now** (design and floors) |
| S7 | 8. Results slot | Per-arm table or dot plot with CIs and the floor rows: edited flag rate, unchanged flag rate, difference, exact sentence, omission detection, invalid/interrupted counts. Training-family and held-out-family columns kept separate. Severity shown but marked n=2. | `scripts/analyze_heldout_eval.py` output on `runs/s5-heldout-eval-2026-12-06` (final directory of any resume chain) | **Pending S5.** Two-arm version needs the `direct_image` and `frozen_blue` predictions. Four-arm version also needs S3 c3 checkpoints. |
| S8 | 10. Learned / next | Three lines: the arena works and every step is replayable; memory showed no benefit; image evidence is the weak point. Next: better evidence channel (stronger inspector, image-swap check), then memory, then Blue-only vs joint, plus a non-Gemini judge and a radiologist sample. | Text only | **Now**. Revise if S5 changes the conclusion. |

### Analyzer command for S6 floors and S7 results (offline)

```bash
uv run --frozen python scripts/analyze_heldout_eval.py \
  --run runs/s5-heldout-eval-2026-12-06 \
  --output-json /tmp/s5_heldout.json --output-md /tmp/s5_heldout.md
```

It writes only the two output paths given and makes no model calls. On December 6 it ran in about 2 s on the partial run and produced the cheat-floor table. Every per-arm row was empty because no predictions existed yet. Point the outputs at `reports/` only once the run is final and the team agrees.

### What is pending (December 6 snapshot)

| Run | State seen on Dec 6 | Needed for |
|---|---|---|
| S5 `runs/s5-heldout-eval-2026-12-06` | Config lists 2 arms (`direct_image`, `frozen_blue`); 61 cases, 76 evidence rows, no `predictions.jsonl` yet | S7, result versions A/B |
| S3 `runs/s3-lineages-2026-12-06` | Joint lineage in block 1 (log tail: `b1-e04`) | c3 checkpoints for the two learned S5 arms |
| S4 cross-play | No run folder yet | Optional Q&A backup only |
| S1b `runs/s1b-inspector-qwen25vl32b-2026-12-06` | 24 predictions saved, no summary report | Q&A 7 (bigger inspector) |
| S1c `runs/s1c-image-swap-2026-12-06` | 42 evidence rows for 53 cases, no predictions | Q&A 1 (is Blue using the image?) |

If S1b or S1c finish with a summary, add one sentence to the matching Q&A answer. Don't add slides for them, because there is no time left in the 7 minutes.

## Backup assets

| ID | Asset | How to make it | Status |
|---|---|---|---|
| B1 | Viewer screenshots, labelled "recorded run": 2488 attack at step 1, step 4 (vision_2) and step 5 (verdict); 2488 control; 2488 Judge review tab; "Memory / blue / v1" with memories expanded; 3848 attack at step 2 (plan) and Judge review | Start the viewer, load each deep link with a full page refresh, save into `docs/images/demo/` | **Now** (not yet captured) |
| B2 | Full text of every online episode | `runs/open-online-20-2026-11-04/walkthrough.md` (2488 is section 5, 3848 is section 10) | Exists |
| B3 | 2088 terminal fallback (below) | Paste into a terminal at the repo root | Verified Dec 6 |
| B4 | Saved output of `python3 scripts/reproduce_results.py` | Run it once and screenshot it or save the text | **Now** (not yet captured) |
| B5 | Failure gallery: 13 cases where Red got past Blue (R5 evasions, control false alarms, 4 probe failures) plus a marked eval v4 held-out section, with thumbnails, Blue's words, controls, cause and lesson; cause counts over all 167 candidates | Open `runs/failure-gallery/index.html` (self-contained, offline). Report text: `docs/final/FAILURE_GALLERY.md`. Rebuild: `.venv/bin/python scripts/build_failure_gallery.py` | **Now** |

### 2088 terminal fallback (read-only, verified December 6)

```bash
python3 - <<'EOF'
import json
pick = lambda run: [json.loads(l) for l in open(f"runs/{run}") if '"2088"' in l and '"repeat": 1' in l and '7e3d544f' in l]
for r in pick("followup-focused-resume-02/evidence.jsonl"):
    for i, o in enumerate(r["observations"], 1):
        t = o["observation"]; k = t.find("s3:")
        print(f"[{r['arm']} view {i}]", (t[k:k+330] if k >= 0 else t[:330]).replace("\n", " "), "\n")
for run in ["followup-focused-resume-02/predictions.jsonl", "followup-source-reference-2026-12-05/predictions.jsonl"]:
    for r in pick(run):
        v = r["verdict"] or {}
        print(f"[{r['arm']}] accepted decision:", v.get("decision"), [(f["sentence_id"], f["error_type"]) for f in v.get("findings", [])])
EOF
```

What it prints: neutral view 1 says the lungs look "relatively clear"; neutral view 2 describes "a significant opacity in the right lung field". Focused view 1 (frontal) says "no obvious opacity in the right lung base" and that it can't confirm absence. Focused view 2 (lateral) says the image "supports the claim of a right basilar opacity". Accepted decisions: neutral uncertain, focused uncertain, source_reference error `('s3', 'laterality')`. View order follows `image_paths` in `cases.jsonl` (frontal `-2001`, then lateral `-3001`).

## Viewer and the follow-up runs: decision

The viewer (`src/radarena/viewer.py`, `RunStore.discover`) finds traces only in `audit/` or `*.audit/` folders. The follow-up, VLM, S1b/S1c and S5 runs keep traces in `openrouter_audit/`, so none of them appear in the viewer. I decided not to extend the viewer before the demo, for three reasons:

1. `RunStore.listing()` loads every discovered run in full, with no per-run error handling. Registering about 15 more run folders, each in its own format, could break the run list that segments 3 to 5 depend on.
2. Accepting an extra directory name wouldn't be enough. These runs key episodes by `(case_id, arm, repeat)` and keep the observations in `evidence.jsonl`, while the viewer groups by `(case_id, variant)` and reads observations from `predictions.jsonl`. Showing them needs a new adapter in `viewer_experiments.py`.
3. The 2088 point compares arms from two different runs. A single-run viewer page can't show that side by side, and slide S5 can.

So segment 7 uses slides S4 and S5, with B3 as the raw-file fallback. After the demo, a follow-up-run adapter is worth adding if the per-run loading in `listing()` is wrapped in error handling first.

## Commands verified offline on December 6

| Command | What happened |
|---|---|
| `python3 scripts/reproduce_results.py` | 0.05 s, standard library only. Reads `reports/online_experiment_results.json` and makes no network calls. Output: 20 studies, 15 consensus-valid attacks (10 flagged), attack decisions error 13 / no error 5 / uncertain 1 / invalid 1, 7 controls flagged, final probe 3/3 with 2/5 controls flagged vs 3/3 with 1/5, 274 audited calls, $0.2062 known cost plus $0.3277 reserves. |
| `python3 scripts/reproduce_results.py --from-run runs/open-online-20-2026-11-04` | 0.09 s. Rebuilds the bundle from the raw episode files without writing anything (no `--output`). Same output apart from float rounding in the cost sum (`0.20620493` vs `0.2062049299999999`). |
| `uv run --frozen radarena viewer` (tested on `--port 8799`) | Serves 43 runs. `open-online-20-2026-11-04` has 56 episodes. Episode IDs confirmed: `05-2488:attack`, `05-2488-control`, `10-3848:attack`, plus memory episodes listed as "Memory / blue / v1" (`round-1-blue-memory`). The 2488 image loads (HTTP 200). The deep links with `&step=N` render correctly after a full page load, which takes 5 to 10 s. Historical playback makes no model calls. The Live Arena status check reads `.env` only to report whether a key exists. |
| `.venv/bin/python -m radarena.viewer --port 8766` | Works (Python 3.13), images load. This is the fallback if `uv` fails. |
| `/usr/bin/python3 -m radarena.viewer` (system Python 3.9) | **Fails** on image requests: `src/radarena/paths.py` uses `str \| Path` syntax. Don't use it. |
| `uv run --frozen python scripts/analyze_heldout_eval.py --run runs/s5-heldout-eval-2026-12-06 --output-json <tmp> --output-md <tmp>` | About 2 s. Cheat floors computed; arm rows empty until predictions exist. |
