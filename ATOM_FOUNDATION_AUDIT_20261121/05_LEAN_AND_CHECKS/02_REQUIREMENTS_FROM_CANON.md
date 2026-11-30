# Exact supporting requirements — Lean and formal checks

Source: `_final_api_calls/03_THE_CLAIM_ATOM_EXPANSION_CANON_v1_1_FOUR_OBJECT_LAYERS_FULL.md`. SHA-256 `72a0697983f44fff1840276cf7c12de4a256f9b5a5f6c9503b1ac376a1949285`. These are preserved excerpts; their presence makes no admission ruling.


---

Source lines 539–590.

## 12. MATHEMATICS AND FORMAL METHODS — THE FORMAL ANATOMY

```text
DEFINITION → AXIOM USE → INFERENCE RULE → LEMMA → DERIVATION
→ THEOREM STATEMENT → BUILD RECEIPT → INTERPRETATION BOUNDARY
```

### 12.1 Definition

Every defined term is inspected for hidden conclusions. A definition may stipulate a model object; it cannot establish that the object exists in physical reality or corresponds to God.

### 12.2 Axiom use

List explicit axioms, imported library assumptions, typeclass assumptions, classical principles, nonemptiness assumptions, and domain-specific postulates. Distinguish root assumptions from derived propositions.

### 12.3 Inference rule

Name the licensed step. Dependency is not inference: `B depends on A` does not itself show that A entails B.

### 12.4 Lemma

Each lemma states a reusable intermediate proposition and its dependencies. Lemmas that merely unpack definitions are labeled accordingly.

### 12.5 Derivation

Preserve the sequence of licensed steps. For computational proofs, preserve source, toolchain versions, commands, and outputs.

### 12.6 Theorem statement

The theorem atom stores the exact formal proposition. The plain-language rendering must be tested for equivalence and must not add intended interpretation.

### 12.7 Receipt

A gold receipt records at least:

```text
source file
theorem name
repository revision
toolchain and dependency versions
build command
exit code
zero-sorry status
content hash
what was checked
what was not proved
```

### 12.8 Interpretation boundary

If the theorem is claimed to describe physics, consciousness, morality, or theology, that move becomes a separate bridge atom. A passing Bool model establishes a property of that model, not automatically of Hilbert space, the world, or God.


---

Source lines 812–911.

## 15B. THE PROOF LAYER — THE ANATOMY OF ESTABLISHMENT

A proof atom is not a confident claim and not a screenshot of successful output. It is the complete derivation object connecting named premises to one exact conclusion through licensed steps.

```text
PREMISES → INFERENCE RULES → DERIVATION STEPS → CONCLUSION
→ ASSUMPTION REGISTER → RECEIPT → INTERPRETATION BOUNDARY
```

### 15B.1 Premises

Every premise is named, versioned, and linked to a claim atom. Premises are classified as definitions, axioms, boundary conditions, imported theorems, empirical inputs, root-conditioned assumptions, or temporary hypotheses.

A proof may be deductively valid while one premise remains candidate or false. Therefore the proof’s build status and the premises’ epistemic grades remain separate.

The governing diagnostic is not only “what is the weakest premise?” but “which premise is unacknowledged?” A weak acknowledged premise makes the conclusion conditional. A hidden premise makes the reported proof scope false.

### 15B.2 Inference rules

Every transition names its license: logical rule, algebraic transformation, induction principle, statistical rule, theorem invocation, model assumption, or other valid step. No arrow appears merely because the next sentence sounds plausible.

An inference-rule source may be a formal kernel, cited theorem, declared methodological rule, or explicit abductive warrant. Deductive, inductive, abductive, statistical, and analogical steps must not be mixed without labels.

### 15B.3 Derivation steps

Steps are ordered, inspectable, and individually addressable when they can fail independently. Each step records inputs, rule, output, dependencies, and verification state.

Compression is permitted only when the omitted steps are mechanically reconstructible or linked. “Therefore” is not a receipt.

### 15B.4 Conclusion

The conclusion is a separate claim atom containing the exact statement established under the premises. The proof atom connects to it with `proves`.

The conclusion must preserve quantifiers, types, scopes, model restrictions, and conditions. A plain-language rendering may accompany it but may not add words such as “real,” “physical,” “God,” “consciousness,” or “therefore Christianity” unless those appear in the formal statement with warranted definitions and bridges.

### 15B.5 Assumption register

The assumption register includes:

- all explicit and imported axioms;
- definitions that constrain the result;
- nonemptiness and existence assumptions;
- classical or constructive logic choices;
- boundary and initial conditions;
- idealizations and simplifications;
- model-to-world assumptions;
- root-conditioned theological premises;
- sensitivity: what changes when each assumption is removed or weakened.

The register distinguishes assumptions used for formulation from assumptions used in derivation.

### 15B.6 Receipt

The canonical receipt classes are:

```text
NOT_ATTEMPTED
SPECIFICATION_ONLY
ENCODED_NOT_BUILT
BUILT_WITH_GAPS
BUILT_ZERO_SORRY
COUNTERMODEL_FOUND
FORMALLY_REFUTED_AS_STATED
```

Legacy vocabularies may map to these only through an explicit registry. Existing `proof_label` values remain untouched during proposed classification.

A build receipt records theorem and file names, repository revision, source hash, toolchain and dependency versions, exact command, exit code, warnings, `sorry`/admission count, runtime environment, date, and operator. It also prints:

```text
what_checked:
what_not_proved:
```

A successful build without these boundaries is operational evidence of compilation, not a complete proof receipt.

### 15B.7 Interpretation boundary

Every proof prints what it does not establish. This field is mandatory and travels with every projection of the proof.

Examples:

- A Lean theorem over Boolean predicates does not establish the corresponding property in Hilbert space.
- A theorem about a stipulated moral variable does not establish that morality is a physical conserved quantity.
- Consistency of a theological model does not establish the truth or uniqueness of the theology.
- A finite model witness establishes satisfiability in that model, not metaphysical actuality.
- A derived prediction is not empirical confirmation until evidence bears on it.

If an intended interpretation crosses registers, the interpretation boundary points to the required bridge atom.

### 15B.8 Countermodels as proof outputs

A countermodel is a successful result against an overstrong statement. It records the proposition refuted, construction, assumptions, execution receipt, minimal failing feature, and repair options.

`COUNTERMODEL_FOUND` and `FORMALLY_REFUTED_AS_STATED` never disappear when a weaker successor theorem is admitted. The corpse remains linked to the lesson and correction.

### 15B.9 Proof completion rule

A proof is `FULLY_OPENED` only when premises resolve, every inference license is inspectable, the exact conclusion exists as a claim atom, the assumption register is complete, the receipt matches the source, and the interpretation boundary is printed. This structural state is independent of whether the receipt says `BUILT_ZERO_SORRY` or `COUNTERMODEL_FOUND`.

