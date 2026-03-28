#!/usr/bin/env python3
import json
import sys
from datetime import date
from pathlib import Path

TASKS_FILE = Path(__file__).parent / "tasks.json"
VALID_STATES = {"started", "not started", "paused", "completed", "stopped", "abandoned"}

def get_valid_pylons(data):
    return {p["id"].lower() for p in data.get("pylons", [])}


def load():
    with open(TASKS_FILE) as f:
        return json.load(f)


def save(data):
    with open(TASKS_FILE, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def next_id(data):
    ids = [t["id"] for t in data["tasks"] if t["id"].startswith("t")]
    nums = [int(i[1:]) for i in ids if i[1:].isdigit()]
    return f"t{(max(nums) + 1):03d}" if nums else "t001"


def find_task(data, task_id):
    for t in data["tasks"]:
        if t["id"] == task_id:
            return t
    return None


ACTIVE_STATES = {"not started", "started", "paused"}


SORT_KEYS = {"urgency", "value", "influence", "interest", "duration", "state", "pylon", "id"}


def sort_key_fn(t, key):
    if key in {"urgency", "value", "influence", "interest"}:
        return t.get("attributes", {}).get(key, 0)
    if key == "duration":
        return t.get("duration", 0)
    return t.get(key, "")


def show_tasks(data, pylon=None, sort_by=None, desc=False):
    tasks = data["tasks"]
    if pylon:
        tasks = [t for t in tasks if t["pylon"].lower() == pylon.lower()]
    if not tasks:
        print("No tasks.")
        return
    if sort_by:
        tasks = sorted(tasks, key=lambda t: sort_key_fn(t, sort_by), reverse=desc)

    fmt = "{:<6} {:<35} {:<12} {:<13} {:>7} {:>6} {:>10} {:>9} {:>9}"
    print(fmt.format("ID", "Title", "Pylon", "State", "Urgency", "Value", "Influence", "Interest", "Duration"))
    print("-" * 110)
    for t in tasks:
        a = t.get("attributes", {})
        print(fmt.format(
            t["id"],
            t["title"][:34],
            t["pylon"],
            t["state"],
            a.get("urgency", "-"),
            a.get("value", "-"),
            a.get("influence", "-"),
            a.get("interest", "-"),
            str(t.get("duration", "-")) + "d",
        ))

    # Pylon stats
    pylon_tasks = {}
    for t in tasks:
        p = t["pylon"]
        pylon_tasks.setdefault(p, []).append(t)

    print()
    pfmt = "{:<12} {:>8} {:>8} {:>10} {:>9} {:>10}"
    print(pfmt.format("Pylon", "Urgency", "Value", "Influence", "Interest", "Duration"))
    print("-" * 60)
    for pylon, ptasks in sorted(pylon_tasks.items()):
        def avg(key):
            vals = [t["attributes"].get(key, 0) for t in ptasks if "attributes" in t]
            return round(sum(vals) / len(vals), 1) if vals else "-"
        active = [t for t in ptasks if t.get("state") in ACTIVE_STATES]
        total_dur = sum(t.get("duration", 0) for t in active)
        print(pfmt.format(pylon, avg("urgency"), avg("value"), avg("influence"), avg("interest"), str(total_dur) + "d"))


def add_task(data, args):
    # Usage: add <title> --pylon <pylon> [--urgency N] [--value N] [--influence N] [--interest N] [--notes ...]
    if not args:
        print("Usage: tjg.py add <title> --pylon <pylon> [--urgency N] [--value N] [--influence N] [--interest N] [--notes text]")
        return

    # Parse title (everything before first --)
    title_parts = []
    rest = list(args)
    while rest and not rest[0].startswith("--"):
        title_parts.append(rest.pop(0))
    title = " ".join(title_parts)

    # Parse flags
    flags = {}
    i = 0
    while i < len(rest):
        key = rest[i].lstrip("-")
        val = rest[i + 1] if i + 1 < len(rest) else None
        flags[key] = val
        i += 2

    valid_pylons = get_valid_pylons(data)
    pylon = flags.get("pylon", "")
    if not pylon or pylon.lower() not in valid_pylons:
        print(f"Invalid or missing pylon. Valid: {', '.join(sorted(valid_pylons))}")
        return

    def intflag(k, default=5):
        try:
            return int(flags[k]) if k in flags else default
        except ValueError:
            return default

    task = {
        "id": next_id(data),
        "title": title,
        "pylon": pylon,
        "state": "not started",
        "attributes": {
            "urgency":   intflag("urgency"),
            "value":     intflag("value"),
            "influence": intflag("influence"),
            "interest":  intflag("interest"),
        },
        "resources": {
            "time":   intflag("time", 2),
            "money":  intflag("money", 0),
            "energy": intflag("energy", 2),
            "social": intflag("social", 0),
        },
        "leverage": False,
        "deps": [],
        "duration": intflag("duration", 1),
        "notes": flags.get("notes", ""),
        "created": str(date.today()),
        "completed": None,
    }
    data["tasks"].append(task)
    save(data)
    print(f"Added {task['id']}: {task['title']} [{pylon}]")


def done_task(data, task_id):
    t = find_task(data, task_id)
    if not t:
        print(f"Task '{task_id}' not found.")
        return
    t["state"] = "completed"
    t["completed"] = str(date.today())
    save(data)
    print(f"{task_id} marked as completed.")


def update_task(data, args):
    # Usage: update <taskId> [--title ...] [--pylon ...] [--state ...] [--urgency N] [--value N] [--influence N] [--interest N] [--notes ...]
    if not args:
        print("Usage: tjg.py update <taskId> [--field value ...]")
        return

    task_id = args[0]
    t = find_task(data, task_id)
    if not t:
        print(f"Task '{task_id}' not found.")
        return

    rest = args[1:]
    flags = {}
    i = 0
    while i < len(rest):
        key = rest[i].lstrip("-")
        val = rest[i + 1] if i + 1 < len(rest) else None
        flags[key] = val
        i += 2

    attr_keys = {"urgency", "value", "influence", "interest"}
    res_keys = {"time", "money", "energy", "social"}

    for k, v in flags.items():
        if k == "title":
            t["title"] = v
        elif k == "pylon":
            valid_pylons = get_valid_pylons(data)
            if v.lower() not in valid_pylons:
                print(f"Invalid pylon '{v}'. Valid: {', '.join(sorted(valid_pylons))}")
                return
            t["pylon"] = v
        elif k == "state":
            if v not in VALID_STATES:
                print(f"Invalid state '{v}'. Valid: {', '.join(VALID_STATES)}")
                return
            t["state"] = v
            if v == "completed":
                t["completed"] = str(date.today())
        elif k == "duration":
            t["duration"] = int(v)
        elif k == "notes":
            t["notes"] = v
        elif k in attr_keys:
            t["attributes"][k] = int(v)
        elif k in res_keys:
            t["resources"][k] = int(v)

    save(data)
    print(f"{task_id} updated.")


def delete_task(data, task_id):
    before = len(data["tasks"])
    data["tasks"] = [t for t in data["tasks"] if t["id"] != task_id]
    if len(data["tasks"]) == before:
        print(f"Task '{task_id}' not found.")
        return
    save(data)
    print(f"Deleted {task_id}.")


def usage(data=None):
    valid_pylons = get_valid_pylons(data) if data else {"<from tasks.json>"}
    print("Commands:")
    print("  tjg.py show [--pylon <pylon>] [--sort <key>] [--desc]")
    print("  tjg.py add <title> --pylon <pylon> [--urgency N] [--value N] [--influence N] [--interest N] [--duration N] [--notes text]")
    print("  tjg.py done <taskId>")
    print("  tjg.py update <taskId> [--title ...] [--pylon ...] [--state ...] [--urgency N] [--value N] [--influence N] [--interest N] [--duration N] [--notes ...]")
    print("  tjg.py delete <taskId>")
    print(f"\nValid pylons: {', '.join(sorted(valid_pylons))}")
    print(f"Valid states: {', '.join(VALID_STATES)}")
    print(f"Sort keys: {', '.join(sorted(SORT_KEYS))}")


def parse_flags(args):
    flags = {}
    i = 0
    while i < len(args):
        if args[i].startswith("--"):
            key = args[i].lstrip("-")
            if i + 1 < len(args) and not args[i + 1].startswith("--"):
                flags[key] = args[i + 1]
                i += 2
            else:
                flags[key] = True
                i += 1
        else:
            i += 1
    return flags


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        data = load()
        usage(data)
        sys.exit(1)

    data = load()
    cmd = args[0]

    if cmd == "show":
        flags = parse_flags(args[1:])
        pylon = flags.get("pylon")
        sort_by = flags.get("sort")
        desc = "desc" in flags
        if sort_by and sort_by not in SORT_KEYS:
            print(f"Invalid sort key '{sort_by}'. Valid: {', '.join(sorted(SORT_KEYS))}")
        else:
            show_tasks(data, pylon=pylon, sort_by=sort_by, desc=desc)
    elif cmd == "add":
        add_task(data, args[1:])
    elif cmd == "done":
        if len(args) < 2:
            print("Specify a task ID. E.g.: tjg.py done t001")
        else:
            done_task(data, args[1])
    elif cmd == "update":
        update_task(data, args[1:])
    elif cmd == "delete":
        if len(args) < 2:
            print("Specify a task ID. E.g.: tjg.py delete t001")
        else:
            delete_task(data, args[1])
    else:
        usage(data)
