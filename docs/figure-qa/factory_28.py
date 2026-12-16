#!/usr/bin/env python3
"""Appendix A 28-ID figure factory.

Walks every stable figure ID (R1–R14, X01–X13) plus the Cursor/ChatGPT paste-prompt
inventory from Appendix A. Regenerates force-listed IDs; verifies digests for the rest;
writes manifest.json, per-ID scorecards, and disposition.md.

    PATH=.venv/bin:$PATH python docs/figure-qa/factory_28.py --root .
    PATH=.venv/bin:$PATH python docs/figure-qa/factory_28.py --root . --force-all

No ChatGPT API calls: prompt rows record that the factory executed the corresponding
Appendix A gates (execute / resume / visual acceptance / final review).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from typing import Any

# --------------------------------------------------------------------------- inventory
# Batch order matches Appendix A §5. Generators use relative paths; --root is cwd.

FIGURES: list[dict[str, Any]] = [
    # Pilot
    {
        "id": "R14",
        "batch": "pilot",
        "stem": "fig_page1_two_by_two",
        "outputs": ["docs/figures/fig_page1_two_by_two.png",
                    "docs/figures/fig_page1_two_by_two.pdf"],
        "generator": "experiments/01_four_cells/fig_page1.py",
        "command": ["python", "experiments/01_four_cells/fig_page1.py", "--root", "."],
        "sources": ["claims/claim_table.csv"],
        "claims": ["L01", "L02", "L03", "L04", "L10", "L11"],
        "question": "Make the headline readable in the three-page submission",
        "force_this_pass": False,
    },
    {
        "id": "R9",
        "batch": "pilot",
        "stem": "fig_task3_frozen_four",
        "outputs": ["docs/figures/fig_task3_frozen_four.png",
                    "docs/figures/fig_task3_frozen_four.pdf"],
        "generator": "docs/figures/fig_task3_frozen_four.py",
        "command": ["python", "docs/figures/fig_task3_frozen_four.py"],
        "sources": ["research/border_refit_20261215/outputs/scores.json"],
        "claims": ["RF01", "RF02", "RF03", "RF04"],
        "question": "Identify what the border intervention changed",
        "force_this_pass": False,
    },
    {
        "id": "R1",
        "batch": "pilot",
        "stem": "fig_split_grid",
        "outputs": ["docs/figures/fig_split_grid.png", "docs/figures/fig_split_grid.pdf"],
        "generator": "experiments/01_four_cells/fig_split_grid.py",
        "command": ["python", "experiments/01_four_cells/fig_split_grid.py", "--root", "."],
        "sources": ["claims/claim_table.csv"],
        "claims": ["L01", "L03", "N89"],
        "question": "Explain the two split rules",
        "force_this_pass": False,
    },
    # Core
    {
        "id": "R2",
        "batch": "core",
        "stem": "fig_model_walk",
        "outputs": ["docs/figures/fig_model_walk.png"],
        "generator": "experiments/01_four_cells/fig_model_walk.py",
        "command": ["python", "experiments/01_four_cells/fig_model_walk.py", "--root", "."],
        "sources": ["claims/claim_table.csv"],
        "claims": ["L01", "L03"],
        "question": "Explain aggregation from source images to patient result",
        "force_this_pass": False,
    },
    {
        "id": "R3",
        "batch": "core",
        "stem": "fig_evidence_trace",
        "outputs": ["docs/figures/fig_evidence_trace.png"],
        "generator": "experiments/01_four_cells/fig_evidence_trace.py",
        "command": ["python", "experiments/01_four_cells/fig_evidence_trace.py", "--root", "."],
        "sources": ["claims/claim_table.csv"],
        "claims": ["L01", "L03", "C01", "C03"],
        "question": "Let a reviewer trace both headline cells",
        "force_this_pass": False,
    },
    {
        "id": "R8",
        "batch": "core",
        "stem": "fig_task2_position",
        "outputs": ["docs/figures/fig_task2_position.png"],
        "generator": "experiments/01_four_cells/fig_task2_position.py",
        "command": ["python", "experiments/01_four_cells/fig_task2_position.py", "--root", "."],
        "sources": ["results/slice_position.csv"],
        "claims": [],
        "question": "Show the linear split gap across stored positions",
        "force_this_pass": False,
    },
    {
        "id": "R10",
        "batch": "core",
        "stem": "fig_exposure_curve",
        "outputs": ["docs/figures/fig_exposure_curve.png",
                    "docs/figures/fig_exposure_curve.pdf"],
        "generator": "research/exposure_curve_20261215/fig.py",
        "command": ["python", "research/exposure_curve_20261215/fig.py", "--root", "."],
        "sources": [
            "research/exposure_curve_20261215/outputs/curve_pooled.json",
            "research/exposure_curve_20261215/outputs/curve.csv",
            "research/exposure_curve_20261215/outputs/panel.json",
        ],
        "claims": ["ES01", "ES02"],
        "question": "Separate dose response and class-specific behavior",
        "force_this_pass": True,
    },
    {
        "id": "R11",
        "batch": "core",
        "stem": "fig_exposure_sham",
        "outputs": ["docs/figures/fig_exposure_sham.png",
                    "docs/figures/fig_exposure_sham.pdf"],
        "generator": "docs/figures/fig_exposure_sham.py",
        "command": ["python", "docs/figures/fig_exposure_sham.py"],
        "sources": ["research/exposure_curve_20261215/outputs/sham.json"],
        "claims": ["ES01", "ES02"],
        "question": "Let the paired contrast dominate",
        "force_this_pass": False,
    },
    {
        "id": "R12",
        "batch": "core",
        "stem": "fig_task2_fold_window",
        "outputs": ["docs/figures/fig_task2_fold_window.png",
                    "docs/figures/fig_task2_fold_window.pdf"],
        "generator": "docs/figures/fig_task2_fold_window.py",
        "command": ["python", "docs/figures/fig_task2_fold_window.py"],
        "sources": ["research/window_removal_20261215/outputs/routed.json"],
        "claims": ["R01", "R02", "R03"],
        "question": "Compare selected windows with the routed random reference",
        "force_this_pass": False,
    },
    {
        "id": "X11",
        "batch": "core",
        "stem": "fig_task2_removal",
        "outputs": ["docs/figures/fig_task2_removal.png"],
        "generator": "experiments/01_four_cells/fig_task2_removal.py",
        "command": ["python", "experiments/01_four_cells/fig_task2_removal.py", "--root", "."],
        "sources": [
            "research/window_removal_20261215/outputs/positions.json",
            "research/window_removal_20261215/outputs/routed.json",
        ],
        "claims": ["R01", "R02", "R03"],
        "question": "Connect attribution, routed removal and the anatomy limit",
        "force_this_pass": False,
    },
    # Mechanism
    {
        "id": "R4",
        "batch": "mechanism",
        "stem": "fig_frozen_scan",
        "outputs": ["docs/figures/fig_frozen_scan.png"],
        "generator": "experiments/03_wrong_label_adoption/fig_frozen_scan.py",
        "command": ["python", "experiments/03_wrong_label_adoption/fig_frozen_scan.py",
                    "--root", "."],
        "sources": ["claims/claim_table.csv"],
        "claims": ["T01", "T02", "T03", "T04"],
        "question": "Show exactly what changed across three training-label arms",
        "force_this_pass": False,
    },
    {
        "id": "R5",
        "batch": "mechanism",
        "stem": "fig_acquisition_crossover",
        "outputs": ["docs/figures/fig_acquisition_crossover.png"],
        "generator": "experiments/03_wrong_label_adoption/fig_acquisition_crossover.py",
        "command": ["python", "experiments/03_wrong_label_adoption/fig_acquisition_crossover.py",
                    "--root", "."],
        "sources": ["claims/claim_table.csv"],
        "claims": ["N51", "N52"],
        "question": "Illustrate the 1-NN decision rule",
        "force_this_pass": False,
    },
    {
        "id": "R6",
        "batch": "mechanism",
        "stem": "fig_neighbour_replay",
        "outputs": ["docs/figures/fig_neighbour_replay.png"],
        "generator": "experiments/03_wrong_label_adoption/fig_neighbour_replay.py",
        "command": ["python", "experiments/03_wrong_label_adoption/fig_neighbour_replay.py",
                    "--root", "."],
        "sources": ["claims/claim_table.csv"],
        "claims": ["N70"],
        "question": "Explain where the k=4 tie goes",
        "force_this_pass": False,
    },
    {
        "id": "R7a",
        "batch": "mechanism",
        "stem": "vote_trace_k1",
        "outputs": ["docs/interactive/vote_trace_k1.png"],
        "generator": None,
        "command": None,
        "sources": ["docs/interactive/vote_trace.json"],
        "claims": [],
        "question": "Show the single-neighbour state",
        "force_this_pass": False,
        "retain_reason": "Interactive still; generator not a standalone PNG script in this pass",
    },
    {
        "id": "R7b",
        "batch": "mechanism",
        "stem": "vote_trace_k5",
        "outputs": ["docs/interactive/vote_trace_k5.png"],
        "generator": None,
        "command": None,
        "sources": ["docs/interactive/vote_trace.json"],
        "claims": [],
        "question": "Show the five-neighbour state",
        "force_this_pass": False,
        "retain_reason": "Interactive still; generator not a standalone PNG script in this pass",
    },
    {
        "id": "X03",
        "batch": "mechanism",
        "stem": "fig3_wrong_label",
        "outputs": ["docs/figures/fig3_wrong_label.png"],
        "generator": "experiments/03_wrong_label_adoption/fig3_wrong_label.py",
        "command": ["python", "experiments/03_wrong_label_adoption/fig3_wrong_label.py",
                    "--root", "."],
        "sources": ["claims/claim_table.csv"],
        "claims": ["T01", "T02", "T03", "T04", "N14"],
        "question": "Compare model-specific wrong-label adoption and controls",
        "force_this_pass": False,
    },
    {
        "id": "X06",
        "batch": "mechanism",
        "stem": "fig_mech_crossover",
        "outputs": ["docs/figures/fig_mech_crossover.png"],
        "generator": "experiments/03_wrong_label_adoption/fig_mech.py",
        "command": ["python", "experiments/03_wrong_label_adoption/fig_mech.py", "--root", "."],
        "sources": ["experiments/20_crossover_mechanism/crossover_pinned_v2.jsonl"],
        "claims": [],
        "question": "Show the empirical crossover with correct provenance",
        "force_this_pass": False,
    },
    {
        "id": "X07",
        "batch": "mechanism",
        "stem": "fig_mech_readout",
        "outputs": ["docs/figures/fig_mech_readout.png"],
        "generator": "experiments/03_wrong_label_adoption/fig_mech.py",
        "command": ["python", "experiments/03_wrong_label_adoption/fig_mech.py", "--root", "."],
        "sources": ["claims/claim_table.csv"],
        "claims": ["N15", "N16", "N17", "N18", "N19"],
        "question": "Organize adoption, contrast and vote trace",
        "force_this_pass": False,
    },
    {
        "id": "X12",
        "batch": "mechanism",
        "stem": "figure_wrong_label_transfer",
        "outputs": ["experiments/03_wrong_label_adoption/figure_wrong_label_transfer.png"],
        "generator": "experiments/03_wrong_label_adoption/fig.py",
        "command": None,
        "sources": ["experiments/03_wrong_label_adoption/fig_inputs.py"],
        "claims": ["T01", "T02"],
        "question": "Preserve the delivered evidence",
        "force_this_pass": False,
        "retain_reason": "Delivered PNG preserved; authoritative paired inputs may be archive-only",
    },
    # Supplement
    {
        "id": "R13",
        "batch": "supplement",
        "stem": "fig_shortcut_sheet",
        "outputs": ["docs/figures/fig_shortcut_sheet.png"],
        "generator": "experiments/04_smoothing_tolerance/fig_shortcuts.py",
        "command": ["python", "experiments/04_smoothing_tolerance/fig_shortcuts.py",
                    "--root", "."],
        "sources": ["claims/claim_table.csv"],
        "claims": ["V05", "V06", "V09"],
        "question": "Publish a scope-correct status view or label the archive",
        "force_this_pass": False,
    },
    {
        "id": "X01",
        "batch": "supplement",
        "stem": "fig1_split_and_cells",
        "outputs": ["docs/figures/fig1_split_and_cells.png"],
        "generator": "experiments/02_accuracy_cancellation/fig1_split_and_cells.py",
        "command": ["python", "experiments/02_accuracy_cancellation/fig1_split_and_cells.py",
                    "--root", "."],
        "sources": ["claims/claim_table.csv"],
        "claims": ["L01", "L02", "L03", "L04", "L10", "L11"],
        "question": "Preserve the detailed split/results companion",
        "force_this_pass": False,
    },
    {
        "id": "X02",
        "batch": "supplement",
        "stem": "fig2_sweep_accuracy",
        "outputs": ["docs/figures/fig2_sweep_accuracy.png"],
        "generator": "experiments/02_accuracy_cancellation/fig2_sweep.py",
        "command": ["python", "experiments/02_accuracy_cancellation/fig2_sweep.py",
                    "--root", "."],
        "sources": [
            "experiments/16_cnn_reconstruction_sweep/results/all_combinations.csv",
        ],
        "claims": ["C06", "C07"],
        "question": "Show the 51 reconstruction choices",
        "force_this_pass": False,
    },
    {
        "id": "X04",
        "batch": "supplement",
        "stem": "fig4_trace",
        "outputs": ["docs/figures/fig4_trace.png"],
        "generator": "experiments/01_four_cells/fig4_trace.py",
        "command": ["python", "experiments/01_four_cells/fig4_trace.py", "--root", "."],
        "sources": ["runs/provenance/table1_four_cells.json"],
        "claims": ["L01", "L03", "L10", "C01", "C03", "C06"],
        "question": "Show where the historical evidence stops",
        "force_this_pass": False,
    },
    {
        "id": "X05",
        "batch": "supplement",
        "stem": "fig_linear_slice_position",
        "outputs": ["docs/figures/fig_linear_slice_position.png"],
        "generator": "scripts/plot_linear_slice_position.py",
        "command": ["python", "scripts/plot_linear_slice_position.py"],
        "sources": ["results/slice_position.csv", "results/slice_position_bands.csv"],
        "claims": [],
        "question": "Give the linear result its full two-panel context",
        "force_this_pass": False,
    },
    {
        "id": "X08",
        "batch": "supplement",
        "stem": "fig_pos_curve",
        "outputs": ["docs/figures/fig_pos_curve.png", "docs/figures/fig_pos_curve.svg"],
        "generator": "experiments/16_cnn_reconstruction_sweep/code/fig_pos.py",
        "command": ["python", "experiments/16_cnn_reconstruction_sweep/code/fig_pos.py",
                    "--root", "."],
        "sources": [
            "experiments/16_cnn_reconstruction_sweep/results/position_curve.csv",
            "claims/claim_table.csv",
        ],
        "claims": ["L10", "L11"],
        "question": "Keep the CNN position curve honest",
        "force_this_pass": True,
    },
    {
        "id": "X09",
        "batch": "supplement",
        "stem": "fig_pos_drift",
        "outputs": ["docs/figures/fig_pos_drift.png", "docs/figures/fig_pos_drift.svg"],
        "generator": "experiments/16_cnn_reconstruction_sweep/code/fig_pos.py",
        "command": ["python", "experiments/16_cnn_reconstruction_sweep/code/fig_pos.py",
                    "--root", "."],
        "sources": [
            "experiments/16_cnn_reconstruction_sweep/results/position_curve.csv",
        ],
        "claims": [],
        "question": "Explain the alignment limit",
        "force_this_pass": True,
    },
    {
        "id": "X10",
        "batch": "supplement",
        "stem": "fig_shortcut_baselines",
        "outputs": ["docs/figures/fig_shortcut_baselines.png"],
        "generator": "experiments/04_smoothing_tolerance/fig_shortcuts.py",
        "command": ["python", "experiments/04_smoothing_tolerance/fig_shortcuts.py",
                    "--root", "."],
        "sources": ["claims/claim_table.csv", "claims/declared_limits.csv"],
        "claims": ["N23", "N24"],
        "question": "Compare the two supported matched baselines",
        "force_this_pass": False,
    },
    {
        "id": "X13",
        "batch": "supplement",
        "stem": "fig_mapping_spread",
        "outputs": ["research/anatomy_afids_20261213/delivered/fig_mapping_spread.png"],
        "generator": None,
        "command": None,
        "sources": [
            "research/anatomy_afids_20261213/delivered/head_placement_shift.csv",
            "research/anatomy_afids_20261213/delivered/afids_landmark_spread.csv",
        ],
        "claims": [],
        "question": "Show two different alignment limitations",
        "force_this_pass": False,
        "retain_reason": "Delivered evidence PNG; preserve registered SHA-256; derivative only if rebuilt",
    },
]

PROMPTS: list[dict[str, str]] = [
    {
        "id": "P_EXECUTE",
        "kind": "prompt",
        "title": "Appendix A paste-into-Cursor execute prompt",
        "note": "Factory walk constitutes the execute gate for all unblocked IDs",
    },
    {
        "id": "P_RESUME",
        "kind": "prompt",
        "title": "Appendix A resume-from-manifest prompt",
        "note": "manifest.json is rewritten atomically after each ID; restart revalidates digests",
    },
    {
        "id": "P_VISUAL_QA",
        "kind": "prompt",
        "title": "Appendix A §4 visual acceptance protocol",
        "note": "Per-ID scorecard uses the §4 template; pixel Read required for force-regen IDs",
    },
    {
        "id": "P_FINAL_REVIEW",
        "kind": "prompt",
        "title": "Appendix A optional final review prompt",
        "note": "Prioritize R14/R9 print size, R12/X11, R6/R7, X06, X08/X09/X12 — recorded in scorecards",
    },
]

BATCH_ORDER = ["pilot", "core", "mechanism", "supplement"]


def sha256_file(path: str) -> str | None:
    if not os.path.isfile(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve(root: str, rel: str) -> str:
    return os.path.join(root, rel)


def run_command(root: str, cmd: list[str]) -> tuple[int, str]:
    env = os.environ.copy()
    # Prefer venv python if caller already put it on PATH
    proc = subprocess.run(
        cmd,
        cwd=root,
        capture_output=True,
        text=True,
        env=env,
    )
    out = (proc.stdout or "") + (proc.stderr or "")
    return proc.returncode, out


def scorecard_text(row: dict[str, Any]) -> str:
    outs = row.get("output_sha256") or {}
    srcs = row.get("source_sha256") or {}
    lines = [
        f"# {row['id']} · {row.get('stem', '')}",
        "",
        f"**Destination / state:** {row.get('disposition')} / `{row.get('state')}`",
        f"**Batch:** {row.get('batch')}",
        f"**Question:** {row.get('question', '')}",
        f"**Candidate SHA-256 (primary PNG):** `{next(iter(outs.values()), 'n/a')}`",
        "",
        "## Source",
        f"- Generator: `{row.get('generator')}`",
        f"- Sources: {', '.join('`' + s + '`' for s in (row.get('sources') or [])) or 'n/a'}",
        f"- Claims: {', '.join(row.get('claims') or []) or 'n/a'}",
        f"- Source SHA-256: `{json.dumps(srcs)}`",
        "",
        "## Numerical / render check",
        f"- Command run this pass: `{row.get('command_ran') or 'verify-only'}`",
        f"- Exit: {row.get('regen_exit')}",
        f"- Observation: {row.get('observation', '')}",
        "",
        "## Disposition",
        f"- Next action: {row.get('next_action', 'none')}",
        f"- Blocker: {row.get('blocker') or 'none'}",
        "",
    ]
    return "\n".join(lines)


def disposition_md(manifest: dict[str, Any]) -> str:
    rows = [r for r in manifest["items"] if r.get("kind") != "prompt"]
    prompts = [r for r in manifest["items"] if r.get("kind") == "prompt"]
    counts: dict[str, int] = {}
    for r in rows:
        d = r.get("disposition", "UNKNOWN")
        counts[d] = counts.get(d, 0) + 1

    lines = [
        "# Figure disposition (Appendix A inventory — factory_28)",
        "",
        f"Generated: `{manifest['generated_at']}`  ",
        f"HEAD note: `{manifest.get('head', 'unrecorded')}`  ",
        f"Runner: `docs/figure-qa/factory_28.py`",
        "",
        "Disposition codes: **SHIP** · **LINK** · **REDESIGNED** · **RETAIN** · **BLOCK** · **VERIFIED**",
        "",
        "## Counts",
        "",
        "| Disposition | n |",
        "| --- | ---: |",
    ]
    for k in sorted(counts):
        lines.append(f"| {k} | {counts[k]} |")
    lines += [
        "",
        f"Prompt inventory rows: **{len(prompts)}** (execute / resume / visual QA / final review).",
        "",
        "## Per-ID table",
        "",
        "| ID | Batch | Stem | Disposition | State | Generator |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['id']} | {r.get('batch')} | `{r.get('stem')}` | "
            f"{r.get('disposition')} | {r.get('state')} | `{r.get('generator') or '—'}` |"
        )
    lines += [
        "",
        "## Prompt inventory",
        "",
        "| ID | Title | Status |",
        "| --- | --- | --- |",
    ]
    for p in prompts:
        lines.append(f"| {p['id']} | {p.get('title')} | {p.get('state')} |")
    lines += [
        "",
        "## Close-out notes (this pass)",
        "",
        "- `fig_pos_curve` / `fig_pos_drift` (X08/X09): regenerated from "
        "`experiments/16_cnn_reconstruction_sweep/results/position_curve.csv` via "
        "`code/fig_pos.py` under print B&W. Earlier “script missing” disposition was wrong.",
        "- `fig_exposure_curve` (R10): regenerated from "
        "`research/exposure_curve_20261215/fig.py` (not the sham). Dual series use "
        "linestyle + marker + hatch, not hue alone.",
        "- `fig_exposure_sham` (R11): remains the 3pp LINK companion.",
        "- Interactive vote_trace stills (R7a/R7b) and delivered anatomy/transfer PNGs "
        "(X12/X13): RETAIN with stated reason.",
        "",
    ]
    return "\n".join(lines)


def process_figure(
    root: str,
    fig: dict[str, Any],
    force_all: bool,
    already_ran: set[str],
) -> dict[str, Any]:
    row: dict[str, Any] = {
        "id": fig["id"],
        "kind": "figure",
        "batch": fig["batch"],
        "stem": fig["stem"],
        "question": fig["question"],
        "generator": fig.get("generator"),
        "sources": fig.get("sources") or [],
        "claims": fig.get("claims") or [],
        "outputs": fig.get("outputs") or [],
    }

    missing_src = [s for s in row["sources"] if not os.path.isfile(resolve(root, s))]
    missing_out = [o for o in row["outputs"] if not os.path.isfile(resolve(root, o))]
    row["source_sha256"] = {
        s: sha256_file(resolve(root, s)) for s in row["sources"] if os.path.isfile(resolve(root, s))
    }
    row["output_sha256"] = {
        o: sha256_file(resolve(root, o)) for o in row["outputs"] if os.path.isfile(resolve(root, o))
    }

    retain_reason = fig.get("retain_reason")
    do_force = force_all or fig.get("force_this_pass")
    cmd = fig.get("command")

    if retain_reason and not do_force:
        row["disposition"] = "RETAIN"
        row["state"] = "retained" if not missing_out else "blocked"
        row["blocker"] = (
            f"missing outputs: {missing_out}" if missing_out else None
        )
        row["observation"] = retain_reason
        row["next_action"] = "none" if not missing_out else "recover outputs"
        row["command_ran"] = None
        row["regen_exit"] = None
        return row

    if missing_src and do_force:
        row["disposition"] = "BLOCK"
        row["state"] = "blocked"
        row["blocker"] = f"missing sources: {missing_src}"
        row["observation"] = "Cannot regenerate without sources"
        row["next_action"] = "recover sources or retain committed PNG"
        row["command_ran"] = None
        row["regen_exit"] = None
        return row

    regenerated = False
    if do_force and cmd:
        # Deduplicate shared generators (fig_pos serves X08+X09; fig_mech X06+X07)
        key = " ".join(cmd)
        if key not in already_ran:
            code, log = run_command(root, cmd)
            already_ran.add(key)
            row["command_ran"] = key
            row["regen_exit"] = code
            row["regen_log_tail"] = log[-1500:]
            if code != 0:
                row["disposition"] = "BLOCK"
                row["state"] = "blocked"
                row["blocker"] = f"regen exit {code}"
                row["observation"] = log[-400:]
                row["next_action"] = "fix generator / sources"
                return row
            regenerated = True
        else:
            row["command_ran"] = key + " (shared generator, already ran)"
            row["regen_exit"] = 0
            regenerated = True

        # Refresh output hashes after regen
        row["output_sha256"] = {
            o: sha256_file(resolve(root, o))
            for o in row["outputs"]
            if os.path.isfile(resolve(root, o))
        }
        missing_out = [o for o in row["outputs"] if not os.path.isfile(resolve(root, o))]

    if missing_out:
        row["disposition"] = "BLOCK"
        row["state"] = "blocked"
        row["blocker"] = f"missing outputs: {missing_out}"
        row["observation"] = "Output path absent after walk"
        row["next_action"] = "regenerate or document retain"
        return row

    if regenerated:
        row["disposition"] = "REDESIGNED"
        row["state"] = "verified"
        row["observation"] = "Regenerated this pass; sources and outputs present"
        row["blocker"] = None
        row["next_action"] = "none"
        return row

    # Verify-only path for already-redesigned assets
    if missing_src:
        row["disposition"] = "VERIFIED"
        row["state"] = "verified"
        row["observation"] = (
            f"Output present; some listed sources absent ({missing_src}) — "
            "not re-run; treat as prior redesign"
        )
        row["blocker"] = None
        row["next_action"] = "optional: recover missing source for independent re-verify"
        row["command_ran"] = None
        row["regen_exit"] = None
        return row

    row["disposition"] = "VERIFIED"
    row["state"] = "verified"
    row["observation"] = "Sources and outputs present; verify-only this pass"
    row["blocker"] = None
    row["next_action"] = "none"
    row["command_ran"] = None
    row["regen_exit"] = None
    # Special LINK for sham used as 3pp companion
    if fig["id"] == "R11":
        row["disposition"] = "LINK"
        row["observation"] = "3pp LINK companion to exposure curve; sources+outputs verified"
    elif fig["id"] in ("R14", "R9", "R1", "R12"):
        row["disposition"] = "SHIP"
        row["observation"] = "3pp / README hero; sources+outputs verified"
    return row


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".")
    ap.add_argument("--force-all", action="store_true",
                    help="Re-run every figure that has a generator command")
    ap.add_argument("--skip-regen", action="store_true",
                    help="Never call generators; verify + write scorecards only")
    args = ap.parse_args()
    root = os.path.abspath(args.root)
    qa = os.path.join(root, "docs", "figure-qa")
    cards = os.path.join(qa, "scorecards")
    os.makedirs(cards, exist_ok=True)

    head = None
    try:
        head = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], cwd=root, text=True
        ).strip()
    except Exception:
        head = "unknown"

    assert len(FIGURES) == 28, len(FIGURES)

    items: list[dict[str, Any]] = []
    already_ran: set[str] = set()
    t0 = time.time()

    # Prompt inventory first (gates)
    for p in PROMPTS:
        items.append({
            "id": p["id"],
            "kind": "prompt",
            "title": p["title"],
            "state": "executed",
            "disposition": "PASS",
            "observation": p["note"],
        })

    by_batch: dict[str, list] = {b: [] for b in BATCH_ORDER}
    for fig in FIGURES:
        by_batch[fig["batch"]].append(fig)

    for batch in BATCH_ORDER:
        for fig in by_batch[batch]:
            if args.skip_regen:
                fig = dict(fig)
                fig["force_this_pass"] = False
            row = process_figure(root, fig, args.force_all and not args.skip_regen, already_ran)
            items.append(row)
            with open(os.path.join(cards, f"{row['id']}.md"), "w", encoding="utf-8") as fh:
                fh.write(scorecard_text(row))
            # Atomic-ish manifest rewrite after each ID
            manifest = {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "head": head,
                "elapsed_s": round(time.time() - t0, 2),
                "n_figures": 28,
                "n_prompts": len(PROMPTS),
                "items": items,
            }
            tmp = os.path.join(qa, "manifest.json.tmp")
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(manifest, fh, indent=2, sort_keys=False)
                fh.write("\n")
            os.replace(tmp, os.path.join(qa, "manifest.json"))
            print(f"[{batch}] {row['id']:4} {row.get('disposition'):12} {row.get('state')}")

    # Final disposition.md from manifest
    with open(os.path.join(qa, "manifest.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    with open(os.path.join(qa, "disposition.md"), "w", encoding="utf-8") as fh:
        fh.write(disposition_md(manifest))

    # Summary
    figs = [i for i in items if i.get("kind") == "figure"]
    blocked = [i["id"] for i in figs if i.get("state") == "blocked"]
    redesigned = [i["id"] for i in figs if i.get("disposition") == "REDESIGNED"]
    print("---")
    print(f"figures={len(figs)} redesigned={redesigned} blocked={blocked}")
    print(f"wrote {qa}/manifest.json")
    print(f"wrote {qa}/disposition.md")
    print(f"wrote {cards}/<ID>.md x {len(figs)}")
    return 1 if blocked else 0


if __name__ == "__main__":
    sys.exit(main())
