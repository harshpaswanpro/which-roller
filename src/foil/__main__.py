"""python -m foil : writes reports/, assets/plans.png and web/data.json"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml

from .model import case, comb, fit, gap, many

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    c = yaml.safe_load((ROOT / "config.yml").read_text())
    t = many(c)
    more = {v: many({**c, "view": v}, 400)["right"] for v in (3000, 6000, 9000, 12000, 18000)}
    print(t, "\nright by length of foil", more)
    game = {}
    for name, dirty, dust in (("easy", 4, 4), ("hard", 7, 9), ("dust", -1, 11)):
        q = {**c, "dust": dust}
        for s in range(1, 500):
            x = case(q, s, dirty)
            f = [fit(q, x["holes"], i) for i in range(8)]
            top = sorted((a[0] for a in f), reverse=True)
            ok = comb(q, x["holes"]) == dirty and gap(q, x["holes"]) != dirty and (dirty < 0 and len(x["holes"]) > 10 or top[0] - top[1] >= 2.5)
            if ok and all(b - a > 60 for a, b in zip(x["holes"], x["holes"][1:])):
                game[name] = x
                break
    print({k: (v["dirty"], len(v["holes"])) for k, v in game.items()})
    (ROOT / "reports/results.json").write_text(json.dumps({**t, "right_by_length": more}, indent=1))
    (ROOT / "web/data.json").write_text(json.dumps({"config": c, "table": t, "more": more, "game": game}))
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.7), width_ratios=[1.35, 1])
    x = game["easy"]
    a.scatter(x["holes"], [0] * len(x["holes"]), s=34, color="#1b2a4a", zorder=3)
    for y, i in ((1, 2), (2, 4)):
        _, hit, n, start = fit(c, x["holes"], i)
        places = [start + k * 3.14159265 * c["rollers"][i] for k in range(n)]
        good = [min(abs(p - h) for h in x["holes"]) <= c["close"] for p in places]
        col = "#e0861a" if i == 4 else "#9aa5b8"
        a.scatter(places, [y] * n, s=60, marker="|", color=col, lw=2.4)
        a.scatter([p for p, g in zip(places, good) if g], [y] * sum(good), s=26, color=col)
        a.text(9150, y, f"{c['rollers'][i]} mm: {hit} of {n}", va="center", color="#1b2a4a", fontsize=10)
    a.text(9150, 0, "Holes", va="center", color="#1b2a4a", fontsize=10)
    a.set(xlim=(0, 9000), ylim=(-0.6, 2.7), yticks=[], xticks=[0, 3000, 6000, 9000], xticklabels=["0", "3 m", "6 m", "9 m"])
    a.set_title("Turns of two rollers laid over the same holes", loc="left", fontsize=11)
    names = [("comb", "Fit the turns"), ("gap", "Middle distance"), ("order", "One after the other"), ("all", "Clean all eight")]
    for k, (p, n) in enumerate(names):
        b.barh(k, t["minutes"][p], color="#e0861a" if p == "comb" else "#c4ccd8", height=0.6)
        b.text(t["minutes"][p] + 2, k, f"{t['minutes'][p]:.0f}", va="center", fontsize=10)
    b.set_yticks(range(4), [n for _, n in names])
    b.set(xticks=[], xlim=(0, 120))
    b.set_title("Minutes that the line stands still (simulated)", loc="left", fontsize=11, x=-0.35)
    for q in (a, b):
        q.spines[["top", "right", "left"]].set_visible(False)
    b.spines["bottom"].set_visible(False)
    b.tick_params(left=False)
    fig.tight_layout(w_pad=9)
    fig.savefig(ROOT / "assets/plans.png", dpi=130)


if __name__ == "__main__":
    main()
