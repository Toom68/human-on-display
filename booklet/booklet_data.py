"""Live design numbers for the booklet, read from print/inventory.csv and cad/gears/layout/gear_layout.json."""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
NOT_PRINTED = {"EXCLUDED", "ELIMINATED_HIDDEN_TILE", "EXCLUDED_4EYE"}
MASS_COL = 22
TIER_COL = 23


def _f(v: str) -> float:
    try:
        return float(v)
    except ValueError:
        return 0.0


def _plate_key(pid: str):
    tail = pid.split("_", 1)[1]
    return (0, int(tail), "") if tail.isdigit() else (1, 0, tail)


def load_print_stats(repo_root: Path = REPO_ROOT) -> dict:
    rows = list(csv.reader((repo_root / "print" / "inventory.csv").open(encoding="utf-8")))
    h, body = rows[0], rows[1:]
    col = {name: h.index(name) for name in ("rel_path", "plate_id", "material", "qty", "subsystem", "walls", "infill_pct", "infill_pattern", "phase_name")}
    printed = [r for r in body if r[TIER_COL] not in NOT_PRINTED and r[col["plate_id"]]]
    plates = defaultdict(lambda: {"parts": 0, "mass": 0.0, "materials": set(), "profiles": set(), "phase": ""})
    by_mat = defaultdict(lambda: {"mass": 0.0, "plates": set(), "parts": 0})
    by_tier = defaultdict(lambda: {"parts": 0, "mass": 0.0, "profiles": Counter()})
    by_sub = defaultdict(float)
    for r in printed:
        mass, pid, mat = _f(r[MASS_COL]), r[col["plate_id"]], r[col["material"]]
        prof = f"{r[col['walls']]}w / {r[col['infill_pct']]}% {r[col['infill_pattern']]}"
        p = plates[pid]
        p["parts"] += int(_f(r[col["qty"]]) or 1)
        p["mass"] += mass
        p["materials"].add(mat)
        p["profiles"].add(prof)
        p["phase"] = r[col["phase_name"]]
        by_mat[mat]["mass"] += mass
        by_mat[mat]["plates"].add(pid)
        by_mat[mat]["parts"] += 1
        t = by_tier[r[TIER_COL]]
        t["parts"] += 1
        t["mass"] += mass
        t["profiles"][f"{mat} {prof}"] += 1
        by_sub[r[col["subsystem"]]] += mass
    tiles = Counter(
        (r[col["rel_path"]].rsplit("/", 1)[-1].split("_", 1)[0], r[TIER_COL])
        for r in body
        if r[col["rel_path"]].rsplit("/", 1)[-1].startswith(("plate1_", "plate2_"))
    )
    return {
        "total_plates": len(plates),
        "total_parts": len(printed),
        "total_mass_g": round(sum(_f(r[MASS_COL]) for r in printed), 1),
        "by_material": {k: {"mass": round(v["mass"], 1), "plates": len(v["plates"]), "parts": v["parts"]} for k, v in by_mat.items()},
        "by_tier": dict(by_tier),
        "by_subsystem": {k: round(v, 1) for k, v in by_sub.items()},
        "plates": [(pid, plates[pid]) for pid in sorted(plates, key=_plate_key)],
        "tiles_kept": {"plate1": tiles[("plate1", "THIN_SHELL_TILE")], "plate2": tiles[("plate2", "THIN_SHELL_TILE")]},
        "tiles_eliminated": tiles[("plate1", "ELIMINATED_HIDDEN_TILE")] + tiles[("plate2", "ELIMINATED_HIDDEN_TILE")],
    }


def load_gear_stats(repo_root: Path = REPO_ROOT) -> dict:
    d = json.loads((repo_root / "cad" / "gears" / "layout" / "gear_layout.json").read_text(encoding="utf-8"))
    v = d["verification"]
    trains = Counter(g["train"] for g in d["gears"])
    return {
        "total_gears": len(d["gears"]),
        "total_meshes": v["total_meshes"],
        "total_coaxials": v["total_coaxials"],
        "total_mechanisms": v["total_mechanisms"],
        "max_cd_error_mm": v["max_cd_error_mm"],
        "min_clearance_mm": v["min_non_mesh_clearance_mm"],
        "passed": v["passed"],
        "trains": dict(trains),
        "static": [g for g in d["gears"] if g["train"] == "STATIC"],
    }


if __name__ == "__main__":
    ps, gs = load_print_stats(), load_gear_stats()
    print(f"plates={ps['total_plates']} parts={ps['total_parts']} mass_g={ps['total_mass_g']}")
    print("by_material", ps["by_material"])
    print("by_subsystem", ps["by_subsystem"])
    print("tiles_kept", ps["tiles_kept"], "tiles_eliminated", ps["tiles_eliminated"])
    print(f"gears={gs['total_gears']} meshes={gs['total_meshes']} coax={gs['total_coaxials']} mechs={gs['total_mechanisms']} trains={gs['trains']}")
