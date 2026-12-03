"""Export IEEE-sized vector figures for docs/paper/ieee from frozen reports; never modifies measurements."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TEXT_WIDTH_IN = 7.16  # IEEE two-column conference text width (figure*).


def plot_uncertainty(report: dict, output: Path) -> None:
    summary = report["summary"]
    conditions = list(summary)
    labels = [name.replace("_", "\n").replace("iid", "IID") for name in conditions]
    methods = [("baseline", "Validation baseline", "#727272"), ("marginal_gate", "Marginal conformal gate", "#3873a8"), ("class_conditional_gate", "Class-conditional gate", "#c45a13"), ("always_challenge", "Always challenge", "#252525")]
    panels = [("suspicious_detection_rate", "(a) Suspicious verification rate"), ("legitimate_friction_rate", "(b) Legitimate verification burden"), ("suspicious_coverage", "(c) Suspicious label-set coverage")]
    figure, axes = plt.subplots(1, 3, figsize=(TEXT_WIDTH_IN, 2.25), constrained_layout=True)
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
    args = parser.parse_args()
    plt.rcParams.update({"font.size": 7, "axes.titlesize": 7.5, "legend.fontsize": 6.5, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "axes.linewidth": .6, "xtick.major.width": .6, "ytick.major.width": .6, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
    args.output_dir.mkdir(parents=True, exist_ok=True)
    plot_uncertainty(json.loads(args.uncertainty.read_text(encoding="utf-8")), args.output_dir / "uncertainty-study.pdf")
    print(f"Exported uncertainty-study.pdf to {args.output_dir} from the measured report.")


if __name__ == "__main__":
    main()
