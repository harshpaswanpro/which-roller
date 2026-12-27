# Which roller?

> **Foil has tiny holes in it. Which of eight rollers is dirty?** Lay the turns of each roller over nine metres of foil and count the places with a hole. That found the right answer in 97 of 100 simulated cases, and the line stood still for 20 minutes instead of 73.

A roller that is dirty in one place touches the foil there once in every turn. So the holes come at equal distances, and the distance gives the diameter.

**[Find the roller](https://harshpaswanpro.github.io/which-roller/)**

[![A foil line in a dark hall, with light shining through tiny holes in the foil](assets/line.jpg)](https://harshpaswanpro.github.io/which-roller/)

**You get three rolls of foil.** Tap a roller to lay its turns over the holes. In one of the rolls no roller is to blame.

## Why I made it

I read that [Trefoil Packaging near Hyderabad makes foil for medicine packs](https://trefoil.co.in/product/blister-foil/), some of it only 25 to 28 thousandths of a millimetre thick. Medicine foil must keep water and air out, so a hole matters. I do not know their machines or their numbers, and nothing here describes them.

## What it found

2,000 simulated cases. The camera misses a third of the holes and dust adds about nine more. In one case of five there is only dust.

![The turns of two rollers laid over the same holes, and the minutes that the line stands still](assets/plans.png)

| Way | Right answer | Minutes without foil |
|---|---|---|
| Clean all eight rollers | | 106 |
| Check one after the other | | 73 |
| Middle distance between neighbours | 20% | 67 |
| **Fit the turns of each roller** | **97%** | **20** |

- **Neighbours lie.** One missed hole doubles a distance and one speck of dust cuts it. So the obvious way is right in only one case of five.
- **Empty places count.** A roller half as big also meets every hole of the big one. Only its empty places give it away.
- **Short pieces are not enough.** With three metres of foil only 44% were right, with six 87%.

## How it works

- `src/foil/model.py` makes the holes, then tries each roller at every possible start. A place with a hole gives one point, an empty place costs half a point. Below 40% it blames nobody.
- I chose the 40% with one set of cases and report the result on another.
- `web/` runs the same search in the browser. A test checks that it matches Python.

```
pip install -e ".[dev]"
python -m foil      # writes reports/, assets/plans.png and web/data.json
pytest -q
npm install && npm run build
```

## Limits

The rollers, times and error rates are my guesses. In a rolling mill the foil gets longer with every pass, so the distances must be corrected first. Rollers of the same size cannot be told apart in this way. The first real step would be to use the hole positions from one camera and the list of roller sizes.

A practice project by Harsh Paswan. Not connected to any company.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
