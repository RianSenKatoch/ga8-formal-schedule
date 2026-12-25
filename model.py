"""Meridian Logistics night shift, instance FG-0BDEC33A43. Solver: OR-Tools CP-SAT. Run: uv run --with ortools model.py"""
from ortools.sat.python import cp_model
LINES = ["M1", "M2", "M3", "M4", "M5", "M6"]                 # tier = position, M1 is the highest priority
COST = {"J1": [9,1,8,8,11,8], "J2": [10,8,10,12,8,1], "J3": [3,12,11,7,8,10], "J4": [7,8,2,12,10,1], "J5": [11,1,12,12,12,13],
        "J6": [11,11,1,8,10,8], "J7": [2,8,9,12,10,9], "J8": [2,9,10,12,8,7], "J9": [7,7,9,12,2,9], "J10": [9,13,13,2,12,7],
        "J11": [8,8,8,10,8,1], "J12": [9,7,9,1,13,9], "J13": [10,8,8,11,11,1], "J14": [12,13,7,13,3,11], "J15": [13,1,11,13,7,13],
        "J16": [9,13,7,9,13,1], "J17": [11,7,9,10,2,9], "J18": [7,7,3,9,7,10]}
# Section B. J2 keeps M6: Section G waives the provisional bar in Section F (the data export is stale here).
CLEARED = {"J1": "M1 M2 M6", "J2": "M3 M6", "J3": "M1 M3 M5", "J4": "M3 M6", "J5": "M2 M3 M4", "J6": "M2 M3 M5 M6", "J7": "M1 M6",
           "J8": "M1 M2 M5", "J9": "M4 M5", "J10": "M1 M4", "J11": "M1 M3 M4 M6", "J12": "M1 M3 M4 M6", "J13": "M3 M4 M5 M6",
           "J14": "M2 M3 M4 M5", "J15": "M1 M2 M4 M5", "J16": "M2 M3 M5 M6", "J17": "M2 M3 M5 M6", "J18": "M1 M3"}
APART = [("J2","J5"), ("J5","J9"), ("J12","J4"), ("J12","J13"), ("J6","J9")]          # Section C
HIGHER = [("J8","J12"), ("J1","J14"), ("J15","J18"), ("J3","J5")]                      # Section D: first has the lower tier number

def solve():
    m = cp_model.CpModel()
    x = {(j, l): m.new_bool_var(f"{j}_{l}") for j in COST for l in LINES}
    tier = {j: sum((k + 1) * x[j, l] for k, l in enumerate(LINES)) for j in COST}
    for j in COST:
        m.add_exactly_one(x[j, l] for l in LINES)
        for l in LINES:
            if l not in CLEARED[j].split(): m.add(x[j, l] == 0)
    for l in LINES: m.add(sum(x[j, l] for j in COST) <= 4)                             # Section A
    m.add(sum(x[j, "M1"] for j in COST) == 3)                                           # Section E2 (Section E is guidance only)
    for a, b in APART:
        for l in LINES: m.add(x[a, l] + x[b, l] <= 1)
    for a, b in HIGHER: m.add(tier[a] < tier[b])
    m.minimize(sum(COST[j][k] * x[j, l] for j in COST for k, l in enumerate(LINES)))
    s = cp_model.CpSolver(); st = s.solve(m)
    assert st == cp_model.OPTIMAL, s.status_name(st)
    return {j: next(l for l in LINES if s.value(x[j, l])) for j in COST}, int(s.objective_value)

if __name__ == "__main__":
    import json
    a, c = solve(); print(json.dumps({"assignment": a, "objective": c}))
