# Task 7 — Forward and Backward Chaining


## The Core Idea
Forward and backward chaining are two ways a logic engine can reach conclusions using known facts and rules. Both are deductive, meaning they only derive conclusions supported by the knowledge base. The main difference is where they start and how they search.

## Forward Chaining
Forward chaining starts with everything already known and repeatedly applies rules to generate new facts until no more conclusions can be made. This final state is called a *fixpoint*.
I think of it like a detective connecting every available clue until conclusions start appearing. This approach works well when you want to find all possible conclusions from a large set of facts. However, it can waste time deriving information that nobody asked for. Datalog commonly uses this bottom-up approach.

## Backward Chaining
Backward chaining starts with a specific goal and works backwards to figure out what must be true to prove it. It breaks the goal into smaller requirements until each branch reaches a known fact.
Unlike forward chaining, it focuses only on information relevant to the question. Prolog uses backward chaining. For example, the query `ready_for(alex, algebra2)` asks Prolog to search for a proof that Alex is ready for Algebra 2.

## How Backward Chaining Works
A backward-chaining engine needs two important features to handle rules with variables:
- **Unification:** Matches a goal against a rule and assigns variables consistently. For example, matching `ready_for(alex, C)` could produce `C = algebra2`.
- **Renaming rules apart:** Gives variables fresh names each time a rule is used, preventing variables from different levels of recursion from interfering with each other.
The engine also uses backtracking. If one rule fails, it goes back and tries another possible rule. A printed trace can show this through `[FAIL]` messages followed by attempts using different rules.

## Recursion and Base Cases
The Week 4 knowledge base contains a recursive `needs/2` rule:
`needs(C,E) :- prereq(C,M), needs(M,E).`
This allows the engine to follow prerequisite chains. For example, it can work backwards from Calculus AB through Precalculus, Algebra 2, and Geometry until it reaches the fact that Geometry requires Algebra 1.
The final conclusion does not need to be directly stored in the knowledge base. It can be proven by connecting several rules and facts together.

## Why This Matters for Interpretability
One advantage of symbolic reasoning is that it provides an explanation for its conclusions. A backward-chaining engine produces a proof showing which rules and facts support an answer. If a query fails, its trace can also reveal where the proof stopped.
For example, `ready_for(alex, precalculus)` fails because the knowledge base does not contain the fact that Alex completed Algebra 2. This missing fact explains why the engine cannot prove the goal.
Compared with an answer from a neural network, a proof tree provides a more direct and
