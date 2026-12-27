import json
import math
import subprocess
from pathlib import Path

import pytest
import yaml

from foil.model import case, comb, fit, many, minutes, turn

ROOT = Path(__file__).resolve().parents[1]
C = yaml.safe_load((ROOT / "config.yml").read_text())
CLEAN = {**C, "seen": 1.0, "shake": 0, "dust": 1e-9}


def test_one_turn_is_the_way_round_the_roller():
    assert turn(C, 2) == pytest.approx(math.pi * 200)


def test_without_dust_and_errors_every_roller_is_found():
    assert all(comb(CLEAN, case(CLEAN, 5 + i, i)["holes"]) == i for i in range(8))


def test_a_roller_half_as_big_also_meets_every_hole_but_has_empty_places():
    holes = case(CLEAN, 3, 7)["holes"]
    big, small = fit(CLEAN, holes, 7), fit(CLEAN, holes, 0)
    assert big[1] == big[2]
    assert small[1] == big[1] and small[2] >= 2 * big[2] - 1
    assert big[0] > small[0]


def test_only_dust_blames_nobody_most_of_the_time():
    n = sum(comb(C, case(C, s, -1)["holes"]) == -1 for s in range(3000, 3200))
    assert n > 170


def test_fitting_the_turns_beats_the_middle_distance():
    t = many(C, 300)
    assert t["right"]["comb"] > 90 > 50 > t["right"]["gap"]


def test_minutes_for_a_right_guess_and_for_cleaning_all():
    x = case(C, 1, 4)
    assert minutes(C, "all", x) == 10 + 8 * 12
    assert minutes(CLEAN, "comb", case(CLEAN, 1, 4)) == 22


def test_line_stands_still_least_with_the_fit():
    m = many(C, 300)["minutes"]
    assert min(m, key=m.get) == "comb"


def test_web_page_finds_the_same_roller():
    cases = [case(C, s)["holes"] for s in range(1, 40)]
    js = "import{fit,comb}from'./web/model.js';const{c,q}=JSON.parse(process.argv[1]);console.log(JSON.stringify(q.map(h=>({w:comb(c,h),f:h.length?c.rollers.map((_,i)=>fit(c,h,i)):[]}))))"
    got = json.loads(subprocess.run(["node", "--input-type=module", "-e", js, json.dumps({"c": C, "q": cases})], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    for h, g in zip(cases, got):
        assert g["w"] == comb(C, h)
        for i, f in enumerate(g["f"]):
            assert (f["score"], f["hit"], f["n"], f["start"]) == pytest.approx(fit(C, h, i))
