#!/usr/bin/env python3
"""Reproduce the pooled and UTC-hour-adjusted SolarNL temperature estimates.

The source arrays are embedded in SolarNL/index.html as window.SolarNLData.
This script uses only the Python standard library and prints one CSV row per
panel. Bootstrap resampling uses complete calendar days as blocks.
"""
from __future__ import annotations

import csv
import json
import math
import re
from collections import defaultdict
from pathlib import Path

N_BOOT = 2000
SEED = 20261202
HTML_PATH = Path(__file__).resolve().parents[1] / "index.html"


def load_data():
    text = HTML_PATH.read_text(encoding="utf-8")
    match = re.search(
        r"window\.SolarNLData=(\{.*?\});\s*window\.initSolarNLResults",
        text,
        flags=re.DOTALL,
    )
    if not match:
        raise RuntimeError(f"Could not find SolarNLData in {HTML_PATH}")
    return json.loads(match.group(1))


def pearson(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((v - mx) ** 2 for v in x)
    syy = sum((v - my) ** 2 for v in y)
    if sxx == 0 or syy == 0:
        return float("nan")
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sxx * syy)


def average_ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        rank = ((i + 1) + j) / 2.0
        for k in range(i, j):
            ranks[order[k]] = rank
        i = j
    return ranks


def slope(indices, times, air, panel, by_hour=False):
    if by_hour:
        groups = defaultdict(list)
        for i in indices:
            groups[int(times[i][11:13])].append(i)
        xdev, ydev = [], []
        for members in groups.values():
            mx = sum(air[i] for i in members) / len(members)
            my = sum(panel[i] for i in members) / len(members)
            xdev.extend(air[i] - mx for i in members)
            ydev.extend(panel[i] - my for i in members)
        x, y = xdev, ydev
    else:
        x = [air[i] for i in indices]
        y = [panel[i] for i in indices]
        mx, my = sum(x) / len(x), sum(y) / len(y)
        x = [v - mx for v in x]
        y = [v - my for v in y]
    denominator = sum(v * v for v in x)
    return sum(a * b for a, b in zip(x, y)) / denominator


def within_day_stats(times, air, panel, by_day):
    pooled_r = pearson(air, panel)
    x_centered, y_centered = [], []
    daily_r = []
    for indices in by_day.values():
        day_air = [air[i] for i in indices]
        day_panel = [panel[i] for i in indices]
        mx, my = sum(day_air) / len(day_air), sum(day_panel) / len(day_panel)
        x_centered.extend(v - mx for v in day_air)
        y_centered.extend(v - my for v in day_panel)
        daily_r.append(pearson(day_air, day_panel))
    return pooled_r, pearson(x_centered, y_centered), sum(r > 0 for r in daily_r)


def main():
    data = load_data()
    times, air = data["times"], data["air"]
    by_day = defaultdict(list)
    for i, timestamp in enumerate(times):
        by_day[timestamp[:10]].append(i)
    days = list(by_day.values())
    all_indices = list(range(len(times)))

    # Reproducible 32-bit LCG matching the report's seeded block resampling.
    state = SEED

    def uniform():
        nonlocal state
        state = (1664525 * state + 1013904223) % (2**32)
        return state / (2**32)

    bootstrap = {
        label: {"pooled": [], "hour_adjusted": []}
        for label in data["panels"]
    }
    for _ in range(N_BOOT):
        sample = []
        for _day in days:
            sample.extend(days[int(uniform() * len(days))])
        for label, item in data["panels"].items():
            y = item["y"]
            bootstrap[label]["pooled"].append(slope(sample, times, air, y))
            bootstrap[label]["hour_adjusted"].append(
                slope(sample, times, air, y, by_hour=True)
            )

    fields = [
        "panel", "n", "days", "pearson_r", "spearman_rho",
        "pooled_slope", "pooled_ci_low", "pooled_ci_high",
        "utc_hour_adjusted_slope", "adjusted_ci_low", "adjusted_ci_high",
        "within_day_r", "positive_day_correlations",
    ]
    writer = csv.DictWriter(__import__("sys").stdout, fieldnames=fields)
    writer.writeheader()
    for label, item in data["panels"].items():
        pooled, within, positive_days = within_day_stats(times, air, item["y"], by_day)
        pearson_boot = sorted(bootstrap[label]["pooled"])
        adjusted_boot = sorted(bootstrap[label]["hour_adjusted"])
        q_low = math.floor(0.025 * (N_BOOT - 1))
        q_high = math.floor(0.975 * (N_BOOT - 1))
        writer.writerow({
            "panel": label,
            "n": item["n"],
            "days": item["days"],
            "pearson_r": f"{pooled:.4f}",
            "spearman_rho": f"{pearson(average_ranks(air), average_ranks(item['y'])):.4f}",
            "pooled_slope": f"{slope(all_indices, times, air, item['y']):.4f}",
            "pooled_ci_low": f"{pearson_boot[q_low]:.4f}",
            "pooled_ci_high": f"{pearson_boot[q_high]:.4f}",
            "utc_hour_adjusted_slope": f"{slope(all_indices, times, air, item['y'], by_hour=True):.4f}",
            "adjusted_ci_low": f"{adjusted_boot[q_low]:.4f}",
            "adjusted_ci_high": f"{adjusted_boot[q_high]:.4f}",
            "within_day_r": f"{within:.4f}",
            "positive_day_correlations": positive_days,
        })


if __name__ == "__main__":
    main()
