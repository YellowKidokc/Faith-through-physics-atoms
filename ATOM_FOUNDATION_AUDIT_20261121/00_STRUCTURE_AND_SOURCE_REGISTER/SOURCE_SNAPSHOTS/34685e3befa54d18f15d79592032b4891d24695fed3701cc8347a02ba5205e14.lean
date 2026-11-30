namespace Theophysics

/-! # A1.1 — Existence

Formalization of the first axiom node: at least one thing exists.

The node gives two forms:
1. The minimal claim: the domain of discourse is nonempty.
2. The self-refutation form: the assertion "nothing exists" must itself
   be a proposition/assertion/state, so its very utterance presupposes
   the existence of something.

This file formalizes both. It does not prove that God exists, only that
absolute nothingness is not coherently assertible within a framework that
has propositions.
-/

namespace A1Existence

universe u

/-- The domain of discourse. The axiom node leaves what exists unspecified;
    we model it as an arbitrary type. -/
axiom Domain : Type u

/-- A1.1 (minimal form): the domain is inhabited, i.e. at least one thing
    exists. In the node this is written `∃ x` or `Domain ≠ ∅`. -/
axiom inhabited_domain : Nonempty Domain

/-- A1.1 (self-refutation form).

    Define "nothing exists" as the claim that every proposition is false.
    Then the proposition "nothing exists" is itself one of the propositions
    claimed to be false, yielding an immediate contradiction.

    This mirrors the node's argument:
      `¬E ⇒ ∃p`  (the denial itself is a proposition)
      `¬E ⇒ E`   (therefore the denial presupposes existence)
-/
def NothingExists : Prop :=
  ∀ (_ : Prop), False

theorem nothing_exists_is_incoherent :
    ¬ NothingExists := by
  intro h
  -- Apply the universal claim to the proposition "nothing exists" itself.
  exact h NothingExists

/-- Corollary: the type of propositions is inhabited, i.e. something
    (at least a proposition) exists. -/
theorem something_exists :
    ∃ (P : Prop), P := by
  refine ⟨True, trivial⟩

end A1Existence

end Theophysics
