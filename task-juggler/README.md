# Task Juggler

A Claude Skill for managing tasks across life areas (Pylons). Instead of a to-do list, Task Juggler scores and ranks your tasks automatically based on what matters most — right now.

> Built by [@Giftakis](https://github.com/giftakis)

---

## What it does

- Organise tasks into **Pylons** (life areas: Career, Health, Creative, etc.)
- Each task has 7 attributes: `urgency`, `value`, `influence`, `interest`, `duration`, `dependencies`, `state`
- Claude **scores and ranks** tasks automatically using a formula you can tune
- Pylons inherit their score from the tasks they contain
- Switch **ranking strategies** on the fly — or ask Claude to create a custom one
- Also includes a **CLI tool** (`tjg.py`) to manage tasks from the terminal

---

## Requirements

- Claude account (Pro or above)
- [Claude Code](https://claude.ai/download) installed

---

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/giftakis/task-juggler.git
cd task-juggler
```

### 2. Edit your pylons
Open `tasks.json` and replace the example pylons with your own life areas:
```json
{ "id": "career", "name": "Career", "color": "#c4411c", "level": 5, "target": 8 }
```
- `level` — where you are now (1–10)
- `target` — where you want to be (1–10)

### 3. Open Claude Code inside the folder
```bash
claude
```

### 4. Start juggling
```
Add task: finish project proposal, pylon career, urgent
```

---

## First 5 commands to try

```
What should I do today?
Add task: [your task], pylon [pylon name]
Mark done: t001
How are my pylons?
Use balance strategy
```

---

## Strategies (built-in)

| Strategy | When to use |
|---|---|
| `gut_roi` (default) | Best ROI on current resources |
| `balance` | Boost pylons furthest from target |
| `compound` | Prioritise leverage tasks that unlock others |
| `weakest_pylon` | Focus on the lowest-level pylon first |

Add your own: just ask Claude — `"Create a strategy that prioritises tasks under 2 hours"`

---

## CLI tool (optional)

```bash
python tjg.py show                          # list all tasks + pylon stats
python tjg.py show --pylon career --sort urgency --desc
python tjg.py add "Fix CV" --pylon career --urgency 8 --value 7
python tjg.py done t001
python tjg.py update t002 --urgency 9 --state started
python tjg.py delete t003
```

---

## File structure

```
task-juggler/
├── CLAUDE.md       ← Claude identity + behavior rules
├── SKILL.md        ← Scoring logic + triggers
├── strategies.md   ← Pluggable ranking engines
├── tasks.json      ← Your pylons + tasks + period weights
├── tjg.py          ← CLI tool
└── README.md
```

---

## Install globally (optional)

To use Task Juggler from any folder:
```bash
mkdir -p ~/.claude/skills/task-juggler
cp CLAUDE.md SKILL.md strategies.md tasks.json ~/.claude/skills/task-juggler/
```

---

## License

MIT — free to use, adapt, and share.
