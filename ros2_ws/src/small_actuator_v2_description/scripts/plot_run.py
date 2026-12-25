#!/usr/bin/env python3
"""Plot one or more load_test.py CSV files.   usage: plot_run.py out.png run1.csv [run2.csv ...]"""
import csv
import math
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out, files = sys.argv[1], sys.argv[2:]
runs = [list(csv.DictReader(open(f))) for f in files]
joints = [c[:-4] for c in runs[0][0] if c.endswith("_ref")]
fig, ax = plt.subplots(2, len(joints), figsize=(4 * len(joints), 6), sharex=True, squeeze=False, constrained_layout=True)
for n, (f, rows) in enumerate(zip(files, runs)):
    t = [float(r["t"]) for r in rows]
    for i, j in enumerate(joints):
        if n == 0:
            ax[0, i].plot(t, [math.degrees(float(r[j + "_ref"])) for r in rows], "k--", lw=1, label="reference")
        ax[0, i].plot(t, [math.degrees(float(r[j + "_pos"])) for r in rows], lw=1, label=f)
        ax[1, i].plot(t, [float(r[j + "_tau"]) for r in rows], lw=.8)
for i, j in enumerate(joints):
    ax[0, i].set_title(j)
    ax[1, i].set_xlabel("time (s)")
ax[0, 0].set_ylabel("angle (deg)")
ax[1, 0].set_ylabel("torque (N m)")
ax[0, -1].legend(fontsize=8)
fig.savefig(out, dpi=130)
