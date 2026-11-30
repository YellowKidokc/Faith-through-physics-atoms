"""
Best Atoms Aggregator
Scans Faith-through-physics-atoms repo, finds the strongest atoms
(theorems, machine-verified, real claims with kill conditions),
and copies them + Lean proofs + jsonld originals into one folder.
"""
import json, os, shutil, glob
from pathlib import Path

REPO = Path(r"D:\GitHub\Faith-through-physics-atoms")
CLAIMS_DIR = REPO / "canon" / "claim-evidence" / "claims"
LEAN_DIR = REPO / "lean" / "Theophysics"
STANDARD_DIR = REPO / "claim-atom-standard-1.0" / "tp-standard" / "claims"
SYMBOLS_DIR = REPO / "canon" / "atoms" / "symbols"
EQUATIONS_DIR = REPO / "canon" / "atoms" / "equations"
GOLD_DIR = REPO / "gold"
OUT = REPO / "_BEST_ATOMS"

os.makedirs(OUT / "claims", exist_ok=True)
os.makedirs(OUT / "lean", exist_ok=True)
os.makedirs(OUT / "jsonld", exist_ok=True)
os.makedirs(OUT / "symbols", exist_ok=True)
os.makedirs(OUT / "equations", exist_ok=True)
os.makedirs(OUT / "gold", exist_ok=True)

kept = []
skipped_demo = 0
skipped_empty = 0

for jf in sorted(CLAIMS_DIR.glob("*.json")):
    try:
        data = json.loads(jf.read_text(encoding="utf-8"))
    except:
        continue

    claim = data.get("claim_text", "")
    src_role = data.get("source_role", "")
    claim_class = data.get("source_claim_class", "")
    verify = data.get("source_verification_status", "")
    kill = data.get("kill_condition", {}).get("text", "")
    review = data.get("review_status", "")

    # Skip demos
    if src_role == "source_atom" and "demo" in claim.lower():
        skipped_demo += 1
        continue
    if not claim.strip():
        skipped_empty += 1
        continue

    # Score: theorem > axiom > claim; machine-verified > unverified; has kill condition > none
    score = 0
    if claim_class == "theorem": score += 3
    elif claim_class == "axiom": score += 2
    elif claim_class: score += 1
    if verify == "machine-verified": score += 3
    if kill and "not applicable" not in kill.lower(): score += 1
    if data.get("evidence_present"): score += 1

    kept.append({"file": jf.name, "score": score, "class": claim_class,
                 "verified": verify, "claim": claim[:120], "id": data.get("claim_id","")})

    # Copy claim
    shutil.copy2(jf, OUT / "claims" / jf.name)

# Sort by score descending
kept.sort(key=lambda x: x["score"], reverse=True)

# Copy all Lean files
for lf in LEAN_DIR.glob("*.lean"):
    shutil.copy2(lf, OUT / "lean" / lf.name)

# Copy jsonld originals
for jld in STANDARD_DIR.rglob("*.jsonld"):
    shutil.copy2(jld, OUT / "jsonld" / jld.name)

# Copy symbols
for sf in SYMBOLS_DIR.glob("*.json"):
    shutil.copy2(sf, OUT / "symbols" / sf.name)

# Copy equations
for ef in EQUATIONS_DIR.glob("*.json"):
    shutil.copy2(ef, OUT / "equations" / ef.name)

# Copy gold
for gf in GOLD_DIR.rglob("*.json"):
    shutil.copy2(gf, OUT / "gold" / gf.name)

# Write index
index_path = OUT / "INDEX.md"
lines = [f"# Best Atoms — Aggregated {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M')}",
         f"",
         f"Total claims kept: {len(kept)} (skipped {skipped_demo} demos, {skipped_empty} empty)",
         f"Lean files: {len(list((OUT/'lean').glob('*.lean')))}",
         f"JSONLD originals: {len(list((OUT/'jsonld').glob('*.jsonld')))}",
         f"Symbols: {len(list((OUT/'symbols').glob('*.json')))}",
         f"Equations: {len(list((OUT/'equations').glob('*.json')))}",
         f"Gold: {len(list((OUT/'gold').glob('*.json')))}",
         f"",
         f"## Top 30 by score",
         f"| Score | Class | Verified | ID | Claim |",
         f"|-------|-------|----------|----|-------|"]
for r in kept[:30]:
    lines.append(f"| {r['score']} | {r['class']} | {r['verified']} | {r['id']} | {r['claim']} |")

lines.append(f"\n## All {len(kept)} claims (by score)")
for r in kept:
    lines.append(f"- [{r['score']}] `{r['file']}` — {r['claim']}")

index_path.write_text("\n".join(lines), encoding="utf-8")

print(f"Done. {len(kept)} claims, {skipped_demo} demos skipped, {skipped_empty} empty skipped.")
print(f"Output: {OUT}")
