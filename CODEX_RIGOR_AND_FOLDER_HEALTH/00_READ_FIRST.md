# Codex Rigor Cards and Folder Health

Built for David, 2026-11-19. This is an additive candidate workbench inside the atoms repository. It does not assign canon, permanent claim IDs or proof standing.

## Open these

- **1_OPEN_RIGOR_CARDS.bat**: ten-category expandable HTML field catalog.
- **2_SCAN_FOLDER.bat**: enter or drag a folder path; scan locally, prepare health packets and create HTML plus an Excel-compatible CSV. No AI calls.
- **3_CHECK_PACKAGE.bat**: offline acceptance tests.
- **4_START_READ_ONLY_API.bat**: choose one root and expose local GET endpoints; close the window to stop.

Human-readable cards are in `01_RIGOR_CARDS`; ten operational question packs are in `02_FOLDER_HEALTH`. Source code is `.BACKSIDE/ENGINE`; JSON, JSON-LD, schemas, prompt packets and receipts share `.BACKSIDE/API`; generated CSVs are `.BACKSIDE/EXCEL`; HTML is OUTBOX. The package keeps its new machinery on the Backside without moving existing repository programs, API stations or workbooks.

## Two distinct jobs

**Rigor:** 10 categories,40 fields per category,400 total. Apply the relevant native burden. Every response preserves evidence, applicability, uncertainty and provenance. Unused does not mean failed; N/A requires a reason. Unknown does not mean zero. These are broad, extensible templates, not a claim that every possible question has been exhausted.

**Folder health:** scope, inventory, organization, identity, duplicates, navigation, workflow, automation, history and next action. These ask what is happening in a folder, not whether its theology, science or philosophy is true. Counts and hashes are local Python work. AI packets are optional advice and PREPARED_NOT_SENT.

## Reused systems

- Universal candidate information-object envelope in `_information_object_standard`.
- Existing evidence-coverage vocabulary: support only the claim components actually covered.
- Pinned copy of `_scripts/folder_beacon.py` for read-only `.fisnote` interpretation.
- Existing receipt systems remain separate. This package records its own code/output hashes but is not a universal signed execution recorder, blockchain service or replacement registry.

## Safety and scope

No source moves, renames, deletes, provider calls or automatic canon decisions. Scanner skips credential-like files, dependency/history folders and symlink/reparse traversal. It limits file count, depth and bytes, reports exclusions, and detects files changed during hashing. It is a bounded observation, not a transactional filesystem snapshot.

Markdown local links have a limited checker. HTML/external links, service availability and semantic duplicates are explicitly unassessed by this scanner. Only the HTML Assembly pilot receipt format has a scoped file-hash adapter. Unsupported receipts remain PRESENT_NOT_VERIFIED. Without a declared task checklist, task completion remains unknown.

Existing main repository files may be governed or owned elsewhere; this package owns only its new folder. Historical canon-looking labels are not authority. API output requires review before any filesystem or registry change.

## Verification and requirements

13 offline tests passed: catalog compatibility with the existing candidate envelope,400 unique fields,source hashes,duplicate counts,scope limits,sensitive-data exclusion,changed snapshots,unsupported receipt handling,tamper detection,HTML escaping,assessment evidence requirements and local API scope restrictions. Browser checks passed for search,method expansion,all ten embedded panels and a 390px health page.

The scanner/API use Python standard library. Assessment validation and the package tests also require `jsonschema`, already available on this machine. The browser checks used installed Playwright; that is not required to use the scanner or HTML.

The pilot at `H:/Obsidian/01_HTML_ASSEMBLY/OUTBOX/index.html` now includes the operational panels. The dedicated report is `H:/Obsidian/01_HTML_ASSEMBLY/OUTBOX/FOLDER_HEALTH.html`. These are dated snapshots. The ten rigor cards remain a separate catalog; no automated substantive paper review was run.
