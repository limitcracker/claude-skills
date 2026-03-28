# Task Juggler Strategies

Each strategy is a scoring engine. Switch with: "use [strategy] strategy".
New strategies can be added here without changing anything else — just ask Claude.

---

## gut_roi (default)
**When to use:** Default. Balances urgency, impact, and resource cost.

```
score = (urgency×3 + value×2 + influence×2 + interest) / (8 × weighted_cost)
```

Ranks the task with the best return on invested resources right now.

---

## balance
**When to use:** When you feel a pylon is being neglected.

```
score = gut_roi × (1 + gap × 0.15)
gap = pylon.target - pylon.level  (min 0)
```

Pylons furthest from their target get a boost. Forces attention to weak areas.

---

## compound
**When to use:** When you want to unlock chains of work (projects with dependencies).

```
score = gut_roi × (leverage ? 2 : 1)
```

Leverage tasks rank much higher. Use when you want to clear blockers fast.

---

## weakest_pylon
**When to use:** When you want to focus on the pylon with the lowest current level.

```
score = gut_roi / pylon.level
```

Tasks in low-level pylons rank first regardless of urgency.

---

## How to add a new strategy
Just ask Claude: "Create a strategy that [describes your logic]."
Claude will add a new section here with name, formula, and when to use it.
Then reference it in tasks.json under `"strategy"`.
