import json
import math
import time
import random
from itertools import combinations
import pandas as pd
import gurobipy as gp
from gurobipy import GRB


# ---------------------------------------------------------
# 1. ASYMMETRIC 2D-CVRP INSTANCE GENERATOR
# ---------------------------------------------------------
def generate_instance(num_customers, seed, W_max=50.0, V_max=50.0, grid_size=100.0):
    rng = random.Random(seed)
    nodes = {
        0: {"id": 0, "name": "Depot", "x": grid_size / 2, "y": grid_size / 2, "weight": 0.0, "volume": 0.0}
    }
    for i in range(1, num_customers + 1):
        # Independent demands (weight and volume are not proportional)
        w = round(rng.uniform(5.0, 0.55 * W_max), 2)
        v = round(rng.uniform(5.0, 0.55 * V_max), 2)
        nodes[i] = {
            "id": i,
            "name": f"Customer_{i}",
            "x": round(rng.uniform(0, grid_size), 2),
            "y": round(rng.uniform(0, grid_size), 2),
            "weight": w,
            "volume": v,
        }

    # Asymmetric distance matrix (simulating one-way streets)
    distances = {i: {} for i in nodes}
    for i in nodes:
        for j in nodes:
            if i == j:
                distances[i][j] = 0.0
            else:
                euclid = math.hypot(nodes[i]["x"] - nodes[j]["x"], nodes[i]["y"] - nodes[j]["y"])
                asym_factor = rng.uniform(0.85, 1.30)
                distances[i][j] = round(euclid * asym_factor, 2)

    return {
        "instance_name": f"2DCVRP_n{num_customers}_s{seed}",
        "num_customers": num_customers,
        "seed": seed,
        "vehicle_capacities": {"weight": W_max, "volume": V_max},
        "nodes": nodes,
        "distances": distances,
    }


# ---------------------------------------------------------
# 2. INDEPENDENT SOLUTION AUDITOR
# ---------------------------------------------------------
def extract_and_validate_routes(instance, active_arcs):
    n = instance["num_customers"]
    W_max = instance["vehicle_capacities"]["weight"]
    V_max = instance["vehicle_capacities"]["volume"]
    nodes = instance["nodes"]
    dist = instance["distances"]

    # Build successor map
    succ = {}
    depot_starts = []
    for i, j in active_arcs:
        if i == 0:
            depot_starts.append(j)
        else:
            if i in succ:
                return False, "Customer has more than one outgoing arc", []
            succ[i] = j

    visited = set()
    routes = []
    total_cost = 0.0

    for start in depot_starts:
        route = [0, start]
        curr = start
        w_sum = nodes[curr]["weight"]
        v_sum = nodes[curr]["volume"]
        total_cost += dist[0][start]
        visited.add(curr)

        while curr != 0:
            if curr not in succ:
                return False, f"Broken route at node {curr}", []
            nxt = succ[curr]
            total_cost += dist[curr][nxt]
            route.append(nxt)
            if nxt != 0:
                if nxt in visited:
                    return False, f"Customer {nxt} visited twice", []
                visited.add(nxt)
                w_sum += nodes[nxt]["weight"]
                v_sum += nodes[nxt]["volume"]
            curr = nxt

        if w_sum > W_max + 1e-5 or v_sum > V_max + 1e-5:
            return False, f"Route {route} exceeds capacity (W={w_sum:.2f}, V={v_sum:.2f})", routes
        routes.append(route)

    if len(visited) != n:
        return False, f"Disconnected subtour: only {len(visited)}/{n} customers connected to depot", routes

    return True, "OK", routes


# ---------------------------------------------------------
# 3A. BASELINE MODEL (2-Index Full Enumeration)
# ---------------------------------------------------------
def solve_baseline_static(instance, time_limit=60.0):
    n = instance["num_customers"]
    if n > 10:
        return {
            "status": "SKIPPED_MEM",
            "obj": None,
            "bound": None,
            "gap": None,
            "nodes": 0,
            "time": 0.0,
            "valid": None,
            "msg": "n > 14 (2^n constraint explosion)",
        }

    W_max = instance["vehicle_capacities"]["weight"]
    V_max = instance["vehicle_capacities"]["volume"]
    nodes = instance["nodes"]
    dist = instance["distances"]
    V = list(range(n + 1))
    V0 = list(range(1, n + 1))
    A = [(i, j) for i in V for j in V if i != j]

    m = gp.Model("baseline_static")
    m.Params.OutputFlag = 0
    m.Params.TimeLimit = time_limit

    x = m.addVars(A, vtype=GRB.BINARY, name="x")
    m.setObjective(gp.quicksum(dist[i][j] * x[i, j] for i, j in A), GRB.MINIMIZE)

    m.addConstrs((gp.quicksum(x[j, i] for j in V if j != i) == 1 for i in V0))
    m.addConstrs((gp.quicksum(x[i, j] for j in V if j != i) == 1 for i in V0))
    m.addConstr(gp.quicksum(x[0, j] for j in V0) - gp.quicksum(x[j, 0] for j in V0) == 0)

    for size in range(1, n + 1):
        for subset in combinations(V0, size):
            S = set(subset)
            w_tot = sum(nodes[i]["weight"] for i in S)
            v_tot = sum(nodes[i]["volume"] for i in S)
            rhs = max(math.ceil(w_tot / W_max), math.ceil(v_tot / V_max))
            m.addConstr(gp.quicksum(x[i, j] for i in S for j in V if j not in S) >= rhs)

    t0 = time.time()
    m.optimize()
    elapsed = time.time() - t0

    if m.SolCount > 0:
        active = [(i, j) for (i, j) in A if x[i, j].X > 0.5]
        valid, msg, _ = extract_and_validate_routes(instance, active)
        return {
            "status": m.Status,
            "obj": round(m.ObjVal, 2),
            "bound": round(m.ObjBound, 2),
            "gap": round(m.MIPGap * 100, 2),
            "nodes": int(m.NodeCount),
            "time": round(elapsed, 3),
            "valid": valid,
            "msg": msg,
        }
    return {
        "status": m.Status,
        "obj": None,
        "bound": round(m.ObjBound, 2),
        "gap": None,
        "nodes": int(m.NodeCount),
        "time": round(elapsed, 3),
        "valid": False,
        "msg": "No solution found",
    }


# ---------------------------------------------------------
# 3B. IMPROVEMENT 1: 2-INDEX BRANCH-AND-CUT (LAZY CONSTRAINTS)
# ---------------------------------------------------------
def solve_branch_and_cut(instance, time_limit=60.0):
    n = instance["num_customers"]
    W_max = instance["vehicle_capacities"]["weight"]
    V_max = instance["vehicle_capacities"]["volume"]
    nodes = instance["nodes"]
    dist = instance["distances"]
    V = list(range(n + 1))
    V0 = list(range(1, n + 1))
    A = [(i, j) for i in V for j in V if i != j]

    m = gp.Model("branch_and_cut")
    m.Params.OutputFlag = 0
    m.Params.TimeLimit = time_limit
    m.Params.LazyConstraints = 1

    x = m.addVars(A, vtype=GRB.BINARY, name="x")
    m.setObjective(gp.quicksum(dist[i][j] * x[i, j] for i, j in A), GRB.MINIMIZE)

    m.addConstrs((gp.quicksum(x[j, i] for j in V if j != i) == 1 for i in V0))
    m.addConstrs((gp.quicksum(x[i, j] for j in V if j != i) == 1 for i in V0))
    m.addConstr(gp.quicksum(x[0, j] for j in V0) - gp.quicksum(x[j, 0] for j in V0) == 0)

    def separation_callback(model, where):
        if where == GRB.Callback.MIPSOL:
            x_val = model.cbGetSolution(x)
            succ = {i: j for (i, j) in A if i != 0 and x_val[i, j] > 0.5}
            depot_next = [j for j in V0 if x_val[0, j] > 0.5]

            visited_from_depot = set()
            # 1. Check routes starting at depot for weight/volume violations
            for start in depot_next:
                route_nodes = []
                curr = start
                while curr != 0:
                    route_nodes.append(curr)
                    visited_from_depot.add(curr)
                    curr = succ[curr]

                w_tot = sum(nodes[i]["weight"] for i in route_nodes)
                v_tot = sum(nodes[i]["volume"] for i in route_nodes)
                if w_tot > W_max + 1e-5 or v_tot > V_max + 1e-5:
                    S = set(route_nodes)
                    rhs = max(2, math.ceil(w_tot / W_max), math.ceil(v_tot / V_max))
                    model.cbLazy(gp.quicksum(x[i, j] for i in S for j in V if j not in S) >= rhs)

            # 2. Check for disconnected subtours
            unvisited = set(V0) - visited_from_depot
            while unvisited:
                start = next(iter(unvisited))
                comp = set()
                curr = start
                while curr not in comp:
                    comp.add(curr)
                    curr = succ[curr]
                unvisited -= comp
                w_tot = sum(nodes[i]["weight"] for i in comp)
                v_tot = sum(nodes[i]["volume"] for i in comp)
                rhs = max(1, math.ceil(w_tot / W_max), math.ceil(v_tot / V_max))
                model.cbLazy(gp.quicksum(x[i, j] for i in comp for j in V if j not in comp) >= rhs)

    t0 = time.time()
    m.optimize(separation_callback)
    elapsed = time.time() - t0

    if m.SolCount > 0:
        active = [(i, j) for (i, j) in A if x[i, j].X > 0.5]
        valid, msg, _ = extract_and_validate_routes(instance, active)
        return {
            "status": m.Status,
            "obj": round(m.ObjVal, 2),
            "bound": round(m.ObjBound, 2),
            "gap": round(m.MIPGap * 100, 2),
            "nodes": int(m.NodeCount),
            "time": round(elapsed, 3),
            "valid": valid,
            "msg": msg,
        }
    return {
        "status": m.Status,
        "obj": None,
        "bound": round(m.ObjBound, 2),
        "gap": None,
        "nodes": int(m.NodeCount),
        "time": round(elapsed, 3),
        "valid": False,
        "msg": "No solution found",
    }


# ---------------------------------------------------------
# 3C. IMPROVEMENT 2: FLOW FORMULATION WITH TIGHTENED BOUNDS
# ---------------------------------------------------------
def solve_flow_tightened(instance, time_limit=60.0):
    n = instance["num_customers"]
    W_max = instance["vehicle_capacities"]["weight"]
    V_max = instance["vehicle_capacities"]["volume"]
    nodes = instance["nodes"]
    dist = instance["distances"]
    V = list(range(n + 1))
    V0 = list(range(1, n + 1))
    A = [(i, j) for i in V for j in V if i != j]

    m = gp.Model("flow_tightened")
    m.Params.OutputFlag = 0
    m.Params.TimeLimit = time_limit

    x = m.addVars(A, vtype=GRB.BINARY, name="x")
    fw = m.addVars(A, lb=0.0, name="fw")
    fv = m.addVars(A, lb=0.0, name="fv")

    m.setObjective(gp.quicksum(dist[i][j] * x[i, j] for i, j in A), GRB.MINIMIZE)

    # Degree and depot flow conservation
    m.addConstrs((gp.quicksum(x[j, i] for j in V if j != i) == 1 for i in V0))
    m.addConstrs((gp.quicksum(x[i, j] for j in V if j != i) == 1 for i in V0))
    m.addConstr(gp.quicksum(x[0, j] for j in V0) - gp.quicksum(x[j, 0] for j in V0) == 0)

    # Commodity flow conservation at customers and depot
    m.addConstrs((gp.quicksum(fw[j, i] for j in V if j != i) - gp.quicksum(fw[i, j] for j in V if j != i) == nodes[i]["weight"] for i in V0))
    m.addConstrs((gp.quicksum(fv[j, i] for j in V if j != i) - gp.quicksum(fv[i, j] for j in V if j != i) == nodes[i]["volume"] for i in V0))
    m.addConstr(gp.quicksum(fw[0, j] for j in V0) == sum(nodes[i]["weight"] for i in V0))
    m.addConstr(gp.quicksum(fv[0, j] for j in V0) == sum(nodes[i]["volume"] for i in V0))
    m.addConstr(gp.quicksum(fw[j, 0] for j in V0) == 0)
    m.addConstr(gp.quicksum(fv[j, 0] for j in V0) == 0)

    # Tightened capacity bounds
    for i, j in A:
        w_i, w_j = nodes[i]["weight"], nodes[j]["weight"]
        v_i, v_j = nodes[i]["volume"], nodes[j]["volume"]
        m.addConstr(fw[i, j] >= w_j * x[i, j])
        m.addConstr(fw[i, j] <= (W_max - w_i) * x[i, j])
        m.addConstr(fv[i, j] >= v_j * x[i, j])
        m.addConstr(fv[i, j] <= (V_max - v_i) * x[i, j])

    t0 = time.time()
    m.optimize()
    elapsed = time.time() - t0

    if m.SolCount > 0:
        active = [(i, j) for (i, j) in A if x[i, j].X > 0.5]
        valid, msg, _ = extract_and_validate_routes(instance, active)
        return {
            "status": m.Status,
            "obj": round(m.ObjVal, 2),
            "bound": round(m.ObjBound, 2),
            "gap": round(m.MIPGap * 100, 2),
            "nodes": int(m.NodeCount),
            "time": round(elapsed, 3),
            "valid": valid,
            "msg": msg,
        }
    return {
        "status": m.Status,
        "obj": None,
        "bound": round(m.ObjBound, 2),
        "gap": None,
        "nodes": int(m.NodeCount),
        "time": round(elapsed, 3),
        "valid": False,
        "msg": "No solution found",
    }


# ---------------------------------------------------------
# 4. RUN BENCHMARK SUITE
# ---------------------------------------------------------
if __name__ == "__main__":
    instances = []
    for fname in ["instance_n5.json", "instance_n10.json", "instance_n15.json", "instance_n20.json"]:
        with open(f"data/instances/{fname}", encoding="utf-8") as f:
            inst = json.load(f)
        inst["nodes"] = {int(k): v for k, v in inst["nodes"].items()}
        inst["distances"] = {int(k1): {int(k2): d for k2, d in row.items()} for k1, row in inst["distances"].items()}
        instances.append(inst)

    # Load baseline instance first to verify exact match (expected obj = 237.26)
    with open("data/instances/instance_n5.json", encoding="utf-8") as f:
        base_inst = json.load(f)
    # Ensure integer keys after JSON load
    base_inst["nodes"] = {int(k): v for k, v in base_inst["nodes"].items()}
    base_inst["distances"] = {int(k1): {int(k2): d for k2, d in row.items()} for k1, row in base_inst["distances"].items()}

    instances = [base_inst]
    for n in [8, 10, 12, 15, 20]:
        for seed in [101, 102]:
            instances.append(generate_instance(n, seed=seed))

    results = []
    for inst in instances:
        name = inst["instance_name"]
        n = inst["num_customers"]
        print(f"Testing {name} (n={n})...")
        for method_name, solver_fn in [
            ("1_Baseline_Static", solve_baseline_static),
            ("2_BranchAndCut", solve_branch_and_cut),
            ("3_Flow_Tightened", solve_flow_tightened),
        ]:
            res = solver_fn(inst, time_limit=30.0)
            results.append({"instance": name, "n": n, "method": method_name, **res})

    df_res = pd.DataFrame(results)
    print("\n=== BENCHMARK SUMMARY ===")
    print(df_res.to_string(index=False))
    df_res.to_csv("benchmark_results.csv", index=False)
