# Pilot order — God Is first

David selected God Is on November 22, 2026 as the first reader-facing pilot. Start with God as Root, the first chapter. Math Is Moral is the later reuse case. This supersedes earlier MIM-first prototype instructions; it does not choose a canonical manuscript or rename an existing paper.

Existing series workspace:

`\\192.168.2.50\h_hp\Obsidian\Axiom\GOD IS\00_GOD_IS_SERIES`

Existing manuscript and source-version handoff:

`WRT_Writing/SERIES_COMPLETION/HANDOFF_MANIFEST.json`

Its first chapter is `AX_GI_01`, God as Root. Follow its source/candidate/review records and verify hashes before extraction. The website pages' `GOD.01.ROOT` label and older `AX_GI_01` / `AX_GI_01_FL_01` labels are not silently equated or globally renamed by this selection. Record aliases and unresolved edition choices.

One editor retains ownership of the source HTML and engine integration. Populate the shared YAML assessment from the chosen version, source-linked research and actual receipts. The included Python renderer generates an HTML projection of that YAML:

```powershell
python render_record.py GOD_IS_RECORD.yaml GOD_IS_CHAPEL_PREVIEW.html --audience review
```

Later, use the same renderer for MIM:

```powershell
python render_record.py MIM_RECORD.yaml MIM_CHAPEL_PREVIEW.html --audience review
```

These command filenames are examples, not existing completed paper assessments. No research needs to be discarded or repeated merely to change which paper is presented first. Actual changes to claims or source versions still require freshness checks. The renderer is a reusable projection utility; final website-shell integration remains with the editor.
