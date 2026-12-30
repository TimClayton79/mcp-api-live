import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
CHARS_DIR = DATA_DIR / "characters"
AFFS_DIR = DATA_DIR / "affiliations"

REQUIRED_CHAR_FIELDS = {
    "id", "slug", "name", "alter_ego", "threat",
    "base_size", "affiliations", "status", "healthy", "injured"
}
REQUIRED_SIDE_FIELDS = {
    "stamina", "speed", "size", "defenses", "attacks", "superpowers"
}

errors = []
characters_index = []
affiliations_index = []

# 1. Validate & index characters
for path in sorted(CHARS_DIR.glob("*.json")):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        errors.append(f"{path.name}: Invalid JSON ({e})")
        continue

    missing = REQUIRED_CHAR_FIELDS - data.keys()
    if missing:
        errors.append(f"{path.name}: Missing fields {sorted(missing)}")
        continue

    if data["slug"] != path.stem:
        errors.append(f"{path.name}: slug '{data['slug']}' does not match filename '{path.stem}'")

    for side in ("healthy", "injured"):
        side_missing = REQUIRED_SIDE_FIELDS - data[side].keys()
        if side_missing:
            errors.append(f"{path.name} ({side}): Missing fields {sorted(side_missing)}")

    characters_index.append({
        "slug": data["slug"],
        "name": data["name"],
        "alter_ego": data["alter_ego"],
        "threat": data["threat"],
        "affiliations": data["affiliations"],
        "status": data["status"],
        "url": f"./data/characters/{path.name}",
    })

# 2. Validate & index affiliations
for path in sorted(AFFS_DIR.glob("*.json")):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        errors.append(f"{path.name}: Invalid JSON ({e})")
        continue

    if not {"id", "slug", "name", "leaders", "leadership_rules", "members"}.issubset(data.keys()):
        errors.append(f"{path.name}: Missing required affiliation fields")
        continue

    affiliations_index.append({
        "slug": data["slug"],
        "name": data["name"],
        "url": f"./data/affiliations/{path.name}",
    })

# 3. Stop if any errors were found
if errors:
    print("Validation failed:")
    for err in errors:
        print(f"  - {err}")
    sys.exit(1)

# 4. Write data/index.json
index_payload = {
    "characters": characters_index,
    "affiliations": affiliations_index,
}
(DATA_DIR / "index.json").write_text(
    json.dumps(index_payload, indent=2) + "\n", encoding="utf-8"
)

# 5. Update data/meta.json
meta_path = DATA_DIR / "meta.json"
meta = json.loads(meta_path.read_text(encoding="utf-8"))
meta["last_updated"] = date.today().isoformat()
meta["counts"]["characters"] = len(characters_index)
meta["counts"]["affiliations"] = len(affiliations_index)
meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

print(f"OK: Indexed {len(characters_index)} character(s) and {len(affiliations_index)} affiliation(s).")