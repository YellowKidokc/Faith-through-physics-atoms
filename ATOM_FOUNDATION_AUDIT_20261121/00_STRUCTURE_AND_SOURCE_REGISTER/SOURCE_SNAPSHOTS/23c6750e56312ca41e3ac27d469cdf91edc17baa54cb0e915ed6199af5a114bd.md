# Station Template Specification

> Agreed template for a `forge` station.  
> `✅` = built and tested. `⬜` = agreed but not built yet.  
> Companion UI/atom prototypes referenced below are in the repo attachments: `theophysics_papercompare.html`, `theophysics_atlas_merged_atom.html`, `atom_ledger_prototype.html`, `Mage _ Agent.html`.

---

## 1. Folder structure (a "station")

- The station's front folder holds only the launchers, `BACKSIDE\`, `INBOX\` and `OUTBOX\`. Nothing else goes at the top level.

### Launchers (the "buttons")

- `1 RUN HERE.bat` runs the default job over the station's INBOX.
- `2 RUN ON FOLDER.bat` takes a dragged-in folder or file, does a dry run first, then asks before sending.
- `3 START GATEWAY.bat` starts the local server the HTML pages call.
- `CLIPS SETUP.bat` sets up the clipboard schedule (section 9).

### `BACKSIDE\`

- `forge.exe`
- `config\providers.json` and `config\settings.json`
- `templates\*.md`
- `BRIEF.md`
- `_data\forge.sqlite`
- `LOGS\`
- ⬜ `station.json`
- ⬜ `PROMPT.md`
- ⬜ `FOCUS.md`
- ⬜ `README.md`

### Inbox / Outbox

- `INBOX\00_PRIORITY\` runs first.
- OUTBOX contents:
  - `<note> · <SUFFIX>.md` is the newest result.
  - `_older\<date>\` holds anything replaced. Nothing is ever deleted.
  - `_last_run.txt` lists what just ran.

### Config lookup

- `--home`, then `FORGE_HOME`, then walk up from the current folder and from `forge.exe`'s folder looking for `config\` or `_system\config\`. Existing workbench config files work as-is.
- ⬜ Machine paths (vault, NAS) come from `_system\config\paths.json`.

---

## 2. Atom strip lens (15-slot grammar)

Keep the 15 positions fixed and change only one band of them. The header already says "Marker positions do not move between resolutions," and that rule is worth keeping: it's what lets you read any atom at a glance. Split the strip into three bands:

| Band | Slots | Changes with type? |
|---|---|---|
| **A. Who it is** | 01 Identity · 02 Home · 03 Native · 04 Bridged | No |
| **B. Lens** | 05 · 06 · 07 · 08 | **Yes**: the four questions that matter for this kind of object |
| **C. Where it stands** | 09 Commitment · 10 Standing · 11 Dispute · 12 Grade · 13 Runs · 14 Degree · 15 Alert | No |

Type moves up into the header next to `ATOM.ME.L5.C1`, since it's the switch that picks the lens.

**/PROBE on the current strip:** for a claim, slots 05 TYPE (`OBJ.CLAIM`) and 07 FUNCTION (`Claim`) say the same thing. 09 Commitment (Canon) and 10 Standing (Admitted) overlap too. That's three of fifteen slots carrying almost nothing for exactly the object type you care most about, which is why the strip feels thin for claims.

### The lens for a Claim

These are the questions a claim has to answer to be coherent. They map one-to-one onto the `derive` fields the semtag spec already requires (`sourceNodes`, `chain`, `weakestLink`, `ifBreaks`).

| Slot | Label | What goes in it | Your screenshot would show |
|---|---|---|---|
| 05 | **Rests on** | Its upstream: what must already be true | `2 · ∃ Existence, D Distinction` |
| 06 | **Weakest link** | The single step most likely to fail | e.g. `closure assumption` |
| 07 | **Kills it** | The observation or argument that would falsify it | e.g. `open-system counterexample` |
| 08 | **Support** | Evidence: full, weaker version, or none, plus a count | e.g. `Full · 3 anchored` |

Downstream impact (what breaks if it fails) is already in your Graph Signature panel as Blast Radius and Reach Down, so it doesn't need a slot.

### The same four slots for the other types

| Type | 05 | 06 | 07 | 08 |
|---|---|---|---|---|
| **Axiom** | Survived (death conditions) | Propagation | Should kill it | Unlocks |
| **Evidence** | Grounds (which claim) | Data cited | Full / weaker | Kills empirically |
| **Proof** | Proves (target) | Method (Lean · Python · hand) | Assumptions | Receipt (build id / sorry count) |
| **Bridge** | Domain A | Domain B | Isomorphism | Metaphor test |
| **Definition** | Term | Distinguishes from | Used by (count) | Invariants |

Except Definition, every row is one of the operation contracts already in the semtag spec (`establish`, `anchor`, `bridge`), with the Proof row matching the `lean_state` receipt rule in the reconciliation page. That's what keeps it coherent. The boxes aren't a new invention per type; they're the fields the AI tagger is already required to fill. In strict mode, an empty lens box shows **TODO in red**, so an unfinished claim is visible on sight.

### Two things to check

- **Two grading systems are on screen at once.** Slot 12 says **B+** while the alert says "**C0** grade label pending." If B+ and C0 come from different scales, the strip needs one of them, or a slot that says which scale it uses.
- **Lens labels need a different look from fixed labels** (say, gold instead of grey). Otherwise someone flipping between a claim and an axiom will think a position moved.

If you want this built, the clean way is a small `grammar.json`: each type mapped to its four lens labels and the field each one reads. The HTML reads that file, so adding a type or renaming a box is a data edit, not code.

---

## 3. Run-on-folder questions, in order

1. Which folder or file.
2. ⬜ Which notes:
   - With a `_PICK.md` tick-list: "N ticked of M, run those?"
   - Without one: "M notes, how many?"
   - Answering `p` writes a tick-list and stops.
3. More than 10 notes (or an estimate over $0.50) never goes to the API without a typed "yes".
4. Output folder, defaulting to the station OUTBOX.
5. How many at once (`--workers`).
6. ⬜ Up to 5 extra questions per station.
7. Confirmation showing the cost estimate and the first model the route would try.
8. One timestamped line per document while it runs.

---

## 4. Safety rules built into the template

- Ctrl+C never kills a run. Typing `stop` lets in-flight documents finish, then exits.
- A reply cut off at the token cap is an error, never a result; forge moves to the next model.
- Keys live only in environment variables, never in files, logs or prompts.
- Nothing is ever deleted. Replaced files go to `_older\`, and the ledger only marks old rows as archived.
- Clips that look like passwords or keys are held back and never sent to a model.
- The local server only accepts browser requests from local pages, so a website you visit can't spend your credits.
- ⬜ Strip semtag's own blocks from a note before sending it (semtag-core can already do these; the pipeline doesn't call it yet).

---

## 5. Routing

- Routes are ordered lists of models:
  - `default`: DeepSeek, then Claude Sonnet
  - `reasoning`
  - `free`: OpenRouter free models, then Gemini's free tier, then Ollama, then DeepSeek
  - `local`
  - `premium`
  - `test`
- A model in a route is skipped when:
  - its key is missing
  - it's cooling down after a 429
  - its daily quota is used up
  - it's outside its time window
  - the daily budget ($5) is reached
  - the prompt is too big for it
- `forge plan` shows which model a route would try and why any are skipped.
- A note can pick its own route: `route:` in its front matter, or words like `draft`/`low` → free, `deep` → reasoning, `private` → local, `final` → premium.
- Precedence: `--route` on the command line, then the note, then the template, then the default.
- ⬜ Provider batch APIs (the half-price overnight queues).

---

## 6. Memory and ledger

- One SQLite file stores:
  - every call, with tokens, cost and latency
  - the state of each document
  - lineage: which version of a source produced which output
  - a searchable context library for axioms and canon
  - the candidate graph
- Each run injects the top matches from the context library into the prompt.
- Answer cache: an identical request costs $0 and doesn't count against free-tier quotas.
- A rerun skips unchanged documents (same text + same template).
- JSON receipts go to `LOGS\`, without prompts.
- ⬜ Embedding (vector) search, only if keyword search turns out to miss things.

---

## 7. Templates

- Markdown files with a header: `route`, `json`, `system`, `context_k`, `suffix`.
- Variables: `document`, `name`, `path`, `context`, `history`, `date`. An unknown variable is an error.
- Shipped: `default`, `summarize`, `extract-claims`, `sort-clip`, `review-clips`. Add a file to add a job; no recompile needed.

---

## 8. Front doors

- CLI: `run`, `ask`, `plan`, `context`, `ledger`, `clips`, `templates`, `doctor`, `init`.
- Local server on port 8790:
  - OpenAI-compatible endpoint
  - the Atom Builder's endpoints
  - the reconciliation page's `/candidate`, `/search` and `/agenda`
- MCP server for other AIs, which reads `BRIEF.md` first.
- ⬜ A login token on the local server, so the NAS and ClipSync can call it over your home network.

---

## 9. Clipboard

- Every hour, on free models only: each clip is filed to `Library\<category>\<title>.md`.
- Every 8 hours, DeepSeek writes a review report. It moves nothing.
- `INDEX.md` lists the whole library, and `_held\` holds the secret-looking clips.
- ⬜ Read clips from ClipSync's API and write the category and tags back to them, instead of using a folder.

---

## 10. Desktop app (planned)

- ⬜ Three sizes of the same app:
  - taskbar square
  - paste bar
  - full window
- ⬜ It loads your own HTML rather than a redesign.
- ⬜ Hotkeys:
  - palette on `Ctrl+Alt+Space`
  - per-action hotkeys
  - act on selected text in any app
  - replace, insert below, copy, or show in a popup
- ⬜ An `actions.json` file defines each action: provider, model, prompt, output mode, hotkey, and when to show it.
- ⬜ Clipboard handling: save the clipboard, copy the selection, restore the clipboard afterwards. Excluded apps, such as password managers, are never touched.
- ⬜ Also planned:
  - compare mode
  - a per-action local-only flag
  - history
  - hotstrings
  - link detection
  - a Cloudflare "saved set" of 10–100 clips

---

## 11. Extensions (planned, in order)

- ⬜ Python sidecars (Rust passes JSON to your script and gets JSON back) first. Then a Lean verifier step. Rhai/WASM only if needed.
- ⬜ Agents that act on the PC: off by default, ask before each run, `Esc` stops them, and they can only run scripts you registered.

---

## 12. Deliberately not in the template (for now)

Event bus, vector database, HUD, knowledge-graph view, a second router crate, sqlx/D1. Each waits until real use asks for it.

---

## Appendix: Lean Claim Card Kernel

Governing principle for the atlas redo: **Author the honest inputs. Compute everything that could be lied about.**

```lean
/-! ## THEOPHYSICS ATLAS — Claim Card Kernel (core Lean 4, zero Mathlib) -/

/-- The 7 markings — the canon taxonomy, made into a type so Lean enforces it -/
inductive ClaimStatus where
  | leanProven            -- theorem compiled, zero sorry
  | leanDefined           -- formal object encoded, no proof claim yet
  | structurallyMapped    -- bridge passes the signature test
  | theologicallyIdentified -- naming step: real, load-bearing, NOT usable in proofs
  | empiricallyTestable   -- external-world prediction with a stated kill condition
  | open                  -- needs proof, data, or proxy
  | teachingLayer         -- public voice; no claims
deriving DecidableEq, Repr

/-- Receipts: who verified what, and how -/
inductive Verifier where | human | python | lean | api | empirical
inductive Verified where | admitted | verified | exactMatch
structure Receipt where
  verifier : Verifier
  result   : Verified
  ref      : String     -- file:line, theorem name, or dataset id

/-- The red ledger entry — structural, not optional -/
structure Dispute where
  thread   : String     -- what's contested
  severity : Nat        -- 0 = inert, 1 = local, 2 = structural
  closesWith : String   -- what would close it — the kill condition

/-- Standing is indexed by status: a leanProven card MUST carry its proof,
    an open card MUST carry its dispute. Illegal states don't compile. -/
inductive Standing : ClaimStatus → Type where
  | proven (thm : String) (axioms : List String) : Standing .leanProven
  | defined (decl : String) : Standing .leanDefined
  | mapped (sig : String) : Standing .structurallyMapped
  | identified (note : String) : Standing .theologicallyIdentified
  | testable (kill : String) : Standing .empiricallyTestable
  | open_ (d : Dispute) : Standing .open
  | teaching : Standing .teachingLayer

structure ClaimCard (s : ClaimStatus) where
  identity  : String                 -- ATOM.ME.L5.C1
  home      : String                 -- TECH/MASTER_EQUATION/F/...
  native    : List String            -- [MAT, PHY, INF]
  bridged   : Option String          -- THE — only if s ≥ structurallyMapped
  ctype     : String                 -- OBJ | CLAIM
  family    : String                 -- Closure
  function  : String                 -- Claim
  source    : String                 -- Equation derivation
  register  : String                 -- Canon | Declaration
  standing  : Standing s             -- the proof-gated slot
  runs      : Nat                    -- gauntlet executions
  upstream  : List String            -- dependency spine: backward only

/-- GRADE IS A FUNCTION. Nobody types B+ ever again. -/
def gradeOf (c : ClaimCard s) (deps : List (ClaimCard s)) : String :=
  let base := match s with
    | .leanProven => 4.0
    | .structurallyMapped => 3.0
    | .leanDefined => 2.5
    | .empiricallyTestable => 2.0
    | .theologicallyIdentified => 1.5
    | .open => 1.0
    | .teachingLayer => 0.0
  let depPenalty := deps.filter (fun d => d.register == "open") |>.length
  -- + run bonuses, - dispute penalties...
  toLetterGrade base depPenalty

/-- The validator — this is what fills the ALERT box, automatically -/
inductive Alert where
  | c0GradePending
  | bridgeUnderReview (target : String)
  | openDispute (thread : String)
  | axiomDrift (found expected : List String)

def validate (c : ClaimCard s) : List Alert :=
  -- Rule 1: proven ⇒ upstream contains no theologicallyIdentified node
  -- Rule 2: open ⇒ dispute present (type-guaranteed) AND closesWith nonempty
  -- Rule 3: proven ⇒ #print axioms ⊆ (Foundation ∪ upstream footprints)
  -- Rule 4: bridge ⇒ flagged for periodic review
  sorry -- spec'd, to be written
```

### What this replaces, box by box

| Atlas box | Lean field | Authored or computed? |
|---|---|---|
| IDENTITY / HOME / NATIVE | `identity / home / native` | Authored — honest inputs |
| BRIDGED | `bridged : Option` | Authored, but `none` unless status ≥ mapped |
| TYPE / FAMILY / FUNCTION / SOURCE | plain fields | Authored |
| COMMITMENT | `register` | Authored — Canon or Declaration, picked once |
| **STANDING** | `Standing s` | **Proof-gated — Lean won't compile a lie** |
| DISPUTE | inside `Standing .open_` | **Required, with kill condition, or no card** |
| **GRADE** | `gradeOf card deps` | **Computed. Never authored.** |
| RUNS | `runs` | Incremented by the gauntlet runner, not by hand |
| DEGREE | graph metric | Computed from `upstream/downstream` — Reach Up / Reach Down |
| ALERT | `validate card` | Computed — the red ledger becomes output, not mood |

### Structural rules enforced by the compiler

1. **`Standing` is indexed by status.** Claim `leanProven` and you must supply the theorem name and its axiom footprint — the `#print axioms` output, machine-copied, not paraphrased. Claim `open` and you must supply the dispute with its kill condition. The red ledger stops being a promise and becomes a type.
2. **Bridges are visible but unusable.** A `theologicallyIdentified` node can't appear in any proven card's `upstream` (Rule 1 of `validate`). That's the MaxwellTrinity lesson made permanent — the decoys and the identifications live in the atlas, tagged, honest, and structurally firewalled from the proof spine.
3. **One source of truth.** The `.lean` file *is* the card. The Code/Preview toggle stops being two documents that can disagree — the preview renders from the card by `#eval`, so the pretty gold boxes are always the compiler's opinion, never somebody's memory of it.

### Quick Actions, typed

- **Find Resonance** → `findResonance : ClaimCard → List ClaimCard` — structural similarity search across the whole atlas, the isomorphic-events engine.
- **Launch Φ Comparison** → the countermodel runner — every mapped card gets a decoy check, and a run increments `runs`.
