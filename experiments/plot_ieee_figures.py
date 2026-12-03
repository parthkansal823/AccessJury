"""Export IEEE-sized vector figures for docs/paper/ieee.

Data figures read the frozen reports and never modify measurements; the architecture
figure is a schematic of the implemented components (backend/app, integrations, blockchain).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.ticker import PercentFormatter
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TEXT_WIDTH_IN = 7.16  # IEEE two-column conference text width (figure*).
METADATA = {"CreationDate": None}


INK = "#000000"


def _box(axis, x0, y0, x1, y1, title, detail="", *, dashed=False, size=7.8):
    axis.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.5",
                                  facecolor="white", edgecolor=INK, linewidth=.75, linestyle=(0, (3, 2)) if dashed else "-"))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if detail:
        extra = detail.count("\n") + 1
        axis.text(cx, cy, title + "\n" * extra, ha="center", va="center", fontsize=size, fontweight="bold", linespacing=1.25)
        axis.text(cx, cy, "\n" + detail, ha="center", va="center", fontsize=size - .6, linespacing=1.25 * size / (size - .6))
    else:
        axis.text(cx, cy, title, ha="center", va="center", fontsize=size, fontweight="bold", linespacing=1.2)


def _arrow(axis, start, end, *, dashed=False, both=False):
    axis.add_patch(FancyArrowPatch(start, end, arrowstyle="<|-|>" if both else "-|>", mutation_scale=7, linewidth=.75,
                                   color=INK, linestyle=(0, (3, 2)) if dashed else "-", shrinkA=0, shrinkB=0))


def _label(axis, x, y, text, size=6.9):
    axis.text(x, y, text, ha="center", va="center", fontsize=size, fontstyle="italic", color=INK, linespacing=1.1,
              bbox={"facecolor": "white", "edgecolor": "none", "pad": .25})


def _step(axis, x, y, number):
    """Numbered badge so the caption can walk the reader through one request."""
    axis.text(x, y, str(number), ha="center", va="center", fontsize=6.0, fontweight="bold", color="white",
              bbox={"boxstyle": "circle,pad=0.18", "facecolor": INK, "edgecolor": "none"}, zorder=5)


def plot_architecture(output: Path) -> None:
    """Black-and-white schematic of the implemented trust boundary: only the policy server holds authority."""
    figure, axis = plt.subplots(figsize=(TEXT_WIDTH_IN, 2.2))
    axis.set(xlim=(0, 100), ylim=(0, 32))
    axis.axis("off")
    # Users.
    _box(axis, .5, 12, 13.5, 28.5, "Users", "React console:\nrequesters,\nowners and\nreviewers")
    # Policy server: the only authority.
    axis.add_patch(FancyBboxPatch((17, 6.6), 50.5, 25, boxstyle="round,pad=0,rounding_size=.8", facecolor="white", edgecolor=INK, linewidth=1.4))
    axis.text(42.25, 30.0, "Policy server (FastAPI): the only part that can grant access", ha="center", va="center", fontsize=8.2, fontweight="bold")
    _box(axis, 18.5, 21.2, 33, 27.8, "Login policy", "risk score,\nlockout")
    _box(axis, 35.5, 21.2, 50, 27.8, "Factor check", "passkey, TOTP,\nrecovery code")
    _box(axis, 52.5, 21.2, 66, 27.8, "OIDC provider", "code flow\nwith PKCE")
    _box(axis, 18.5, 12.2, 33, 18.8, "Access request", "owner + up to\ntwo reviewers")
    _box(axis, 35.5, 12.2, 50, 18.8, "Voting", "owner veto,\nweighted majority")
    _box(axis, 52.5, 12.2, 66, 18.8, "Grant", "read-only,\nexpires")
    _box(axis, 37, 7.6, 58, 10.9, "Hash-chained audit log", size=7.2)
    # Main path.
    _arrow(axis, (13.5, 24.5), (18.5, 24.5)); _step(axis, 16, 24.5, 1); _label(axis, 16, 26.4, "login")
    _arrow(axis, (33, 24.5), (35.5, 24.5)); _step(axis, 34.25, 24.5, 2)
    _arrow(axis, (13.5, 15.5), (18.5, 15.5)); _step(axis, 16, 15.5, 3); _label(axis, 15.6, 17.9, "request,\nvote")
    _arrow(axis, (33, 15.5), (35.5, 15.5)); _step(axis, 34.25, 15.5, 4)
    _arrow(axis, (50, 15.5), (52.5, 15.5)); _step(axis, 51.25, 15.5, 5)
    # Advisory helpers.
    axis.add_patch(FancyBboxPatch((17, .3), 33, 5.0, boxstyle="round,pad=0,rounding_size=.6", facecolor="none", edgecolor=INK, linewidth=.75, linestyle=(0, (3, 2))))
    _box(axis, 18, .9, 33, 4.7, "LLM suggests reviewers", dashed=True, size=6.9)
    _box(axis, 34, .9, 49, 4.7, "Classifier labels text", dashed=True, size=6.9)
    axis.text(7, 2.8, "Advisory only\n(no authority)", ha="center", va="center", fontsize=7.2, fontstyle="italic", linespacing=1.15)
    _arrow(axis, (13, 2.8), (17, 2.8), dashed=True)
    _arrow(axis, (25.5, 4.7), (25.5, 12.2), dashed=True)
    _arrow(axis, (38.5, 4.7), (31, 12.2), dashed=True)
    # Relying-party website and chain.
    _box(axis, 73, 20.6, 99.5, 28.4, "Relying-party website", "Python or Node SDK")
    _box(axis, 73, 1.2, 99.5, 11.4, "Grant registry", "Solidity contract on Ganache\nor a four-validator QBFT network")
    _arrow(axis, (73, 25.4), (66, 25.4), both=True); _label(axis, 69.5, 27.1, "ID token")
    _arrow(axis, (75, 20.6), (66, 17.8)); _label(axis, 79.8, 18.7, "permission check")
    _arrow(axis, (66, 14.2), (80, 11.4)); _step(axis, 73, 12.8, 6); _label(axis, 86.5, 14.2, "mirror via outbox signer")
    _arrow(axis, (73, 6.0), (61, 12.2), dashed=True); _step(axis, 67, 9.1, 7); _label(axis, 66.4, 4.4, "confirm, or deny\non any failure")
    figure.subplots_adjust(left=.004, right=.996, top=.996, bottom=.004)
    figure.savefig(output, metadata={"Subject": "Schematic of implemented Adaptive IAM components.", **METADATA})
    plt.close(figure)


def plot_uncertainty(report: dict, output: Path) -> None:
    summary = report["summary"]
    conditions = list(summary)
    labels = [name.replace("_", "\n").replace("iid", "IID") for name in conditions]
    methods = [("baseline", "Validation baseline", "#727272"), ("marginal_gate", "Marginal conformal gate", "#3873a8"), ("class_conditional_gate", "Class-conditional gate", "#c45a13"), ("always_challenge", "Always challenge", "#252525")]
    panels = [("suspicious_detection_rate", "(a) Suspicious verification"), ("legitimate_friction_rate", "(b) Legitimate friction"), ("suspicious_coverage", "(c) Suspicious label-set coverage")]
    figure, axes = plt.subplots(1, 3, figsize=(TEXT_WIDTH_IN, 2.05), constrained_layout=True)
    handles = {}
    for axis, (metric, heading) in zip(axes, panels):
        selected = [item for item in methods if metric in summary[conditions[0]][item[0]]]
        width = .8 / len(selected)
        for index, (method, label, color) in enumerate(selected):
            values = [summary[name][method][metric] for name in conditions]
            positions = np.arange(len(conditions)) + (index - (len(selected) - 1) / 2) * width
            handles[label] = axis.bar(positions, [value["mean"] for value in values], width, color=color, label=label, yerr=[value["sample_std"] for value in values], capsize=1.2, error_kw={"linewidth": .6})
        if metric == "suspicious_coverage":
            handles["Class-conditional IID target"] = axis.axhline(1 - report["alpha"], color="#a32929", linestyle="--", linewidth=.8, label="Class-conditional IID target")
        axis.set(title=heading, xticks=np.arange(len(conditions)), xticklabels=labels, ylim=(0, 1.06))
        axis.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        axis.grid(axis="y", alpha=.18, linewidth=.5)
        axis.set_axisbelow(True)
    figure.legend(handles.values(), handles.keys(), loc="outside upper center", ncol=len(handles), frameon=False, handlelength=1.2, columnspacing=1.0)
    figure.savefig(output, metadata={"Subject": "Synthetic measurements from uncertainty-study.json; not deployment outcomes.", "CreationDate": None})
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--uncertainty", type=Path, default=ROOT / "experiments/uncertainty-study.json")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "docs/paper/ieee/figures")
    parser.add_argument("--format", choices=("pdf", "png"), default="pdf", help="png is for previews only.")
    args = parser.parse_args()
    # Times-style serif text to match the IEEE body font; STIX ships with matplotlib as a fallback.
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"], "mathtext.fontset": "stix",
                         "font.size": 7.5, "axes.titlesize": 8, "axes.labelsize": 7.5, "legend.fontsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7,
                         "axes.linewidth": .6, "xtick.major.width": .6, "ytick.major.width": .6, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
                         "xtick.direction": "out", "ytick.direction": "out", "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titlepad": 4, "pdf.fonttype": 42, "savefig.dpi": 220})
    args.output_dir.mkdir(parents=True, exist_ok=True)
    suffix = args.format
    plot_uncertainty(json.loads(args.uncertainty.read_text(encoding="utf-8")), args.output_dir / f"uncertainty-study.{suffix}")
    plot_architecture(args.output_dir / f"architecture.{suffix}")
    print(f"Exported uncertainty-study and architecture ({suffix}) to {args.output_dir}.")


if __name__ == "__main__":
    main()
