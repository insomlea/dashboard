#!/usr/bin/env python3
"""Add the cut-out birds and their tags (max 3) to the dashboard. Never overwrites a bird.

Usage: python3 add_new_birds.py
"""
import json
import shutil
import time
from pathlib import Path

DESK = Path.home() / "Desktop"
BATCH = DESK / "New Batch"
CUTOUTS = DESK / "New Batch cutouts"
BIRDS = DESK / "dashboard/weatherbirds"
INDEX = DESK / "dashboard/weatherbird-index.json"
URL = "https://raw.githubusercontent.com/insomlea/dashboard/main/weatherbirds/"
ORDER = ["holidays", "significant_dates", "seasons", "weather", "animals", "food",
         "sports", "activities", "themes", "places"]


def pick_tags(entry):
    tags = entry.get("tags") or {}
    if isinstance(tags, list):
        return tags[:3]
    if tags.get("holidays"):  # holiday birds get holiday tags only
        return tags["holidays"][:3]
    picked = []
    # one tag from each category first, then fill any space left
    for group in ([tags.get(k, [])[:1] for k in ORDER] + [tags.get(k, [])[1:] for k in ORDER]):
        picked += [t for t in group if t not in picked]
    return picked[:3]


def main():
    index = json.loads(INDEX.read_text())
    new = json.loads((BATCH / "weatherbird-index.json").read_text())
    is_dict = isinstance(index, dict)
    old = list(index.values()) if is_dict else index
    # copy the shape your existing entries use
    bare = bool(old) and isinstance(old[0], list)
    taken = {p.name.lower() for p in BIRDS.iterdir()}
    taken |= {(k if is_dict else k["filename"]).lower() for k in index}

    backup = DESK / f"weatherbird-index-backup-{time.strftime('%Y%m%d-%H%M%S')}.json"
    shutil.copy(INDEX, backup)

    added = 0
    for old_name, entry in new.items():
        stem = Path(old_name).stem
        image = CUTOUTS / f"{stem}.png"
        if not image.exists():
            print(f"skipped (no cutout): {old_name}")
            continue
        name, n = f"{stem}.png", 2
        while name.lower() in taken:
            name, n = f"{stem}_{n}.png", n + 1
        taken.add(name.lower())
        tags = pick_tags(entry)
        record = {"filename": name, "url": URL + name,
                  "description": entry.get("description", ""), "tags": tags}
        shutil.copy(image, BIRDS / name)
        if is_dict:
            index[name] = tags if bare else record
        else:
            index.append(record)
        added += 1
        print(f"{name}: {', '.join(tags)}")

    INDEX.write_text(json.dumps(index, indent=2))
    print(f"\nAdded {added} birds. Index backup: {backup}")


if __name__ == "__main__":
    main()
