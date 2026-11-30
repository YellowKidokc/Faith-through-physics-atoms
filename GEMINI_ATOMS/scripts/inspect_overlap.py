import json
from pathlib import Path

reg_path = Path(r"D:\GitHub\pipeline-workflows\API\06_ATOMS\069_AXIOM_OPERATOR_MAP\OUTBOX\REGISTRY\AXIOM_OPERATOR_REGISTRY.json")
with open(reg_path, "r", encoding="utf-8") as f:
    reg = json.load(f)

nodes = reg.get("nodes", [])
print(f"Registry total nodes: {len(nodes)}")
node_map = {n["node_id"]: n for n in nodes}
print("Sample node IDs:", list(node_map.keys())[:20])

best_claims_dir = Path(r"D:\GitHub\Faith-through-physics-atoms\_BEST_ATOMS\claims")
claim_files = list(best_claims_dir.glob("*.json"))
print(f"Best atoms claim files: {len(claim_files)}")

samples = []
for cf in claim_files[:10]:
    with open(cf, "r", encoding="utf-8") as f:
        c = json.load(f)
    samples.append((c.get("claim_id"), c.get("node_id"), c.get("source_claim_class"), c.get("beacon", {}).get("source_pill")))

for s in samples:
    print(s)
