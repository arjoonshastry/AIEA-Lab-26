# Task 7 Report — Logical Inference
**Goal:** Build my own reasoning engine using unification and backward chaining, with a trace that shows how it reaches each answer.


## Forward vs. Backward Chaining
Forward chaining starts with known facts and applies rules to find everything that can be concluded. Backward chaining does the opposite: it starts with a question and works backward to figure out what facts are needed to prove it.
Prolog uses backward chaining, which makes it useful for answering specific queries instead of generating every possible conclusion. I wanted my engine to show each step so that the answers could be checked rather than just trusted.

## Building the Engine
I first worked through two examples by hand using my Week 4 Lynbrook knowledge base:
- `ready_for(alex, algebra2)` → TRUE because Alex completed Geometry, which is the prerequisite for Algebra 2.
- `needs(calculus_ab, algebra1)` → TRUE because the recursive prerequisite rules connect Calculus AB to Precalculus, Algebra 2, Geometry, and finally Algebra 1.
I then created `task7_backward_chain.py`. The sample engine from Week 7 only supported ground strings, so I added unification and variable renaming to make it work with my actual knowledge base.
The engine now prints every goal it tries, which rules and facts it uses, and whether each step succeeds or fails. One important part was making sure variables get renamed every time a rule is used. For example, `M#11` is a fresh variable that prevents recursive calls from interfering with each other. I also tested a failing query, `ready_for(alex, precalculus)`. The trace showed that the prerequisite was found, but Alex hadn't completed Algebra 2, so the engine couldn't prove the final goal. Another issue was infinite recursion when a knowledge base contained circular rules. I added a cycle check that stops the engine from repeatedly proving the same goal. Instead of crashing with a `RecursionError`, it prints `[STOP]` and tries other possibilities.

## Proof Trees
I also added proof trees to make the reasoning easier to follow. For example, proving that Calculus AB requires Algebra 1 involves several prerequisite facts connected through the recursive `needs` rule. This makes the result much easier to verify because every part of the proof can be traced back to an actual fact in my knowledge base.

## Testing and Results
I tested the engine using the 20 assertions in my `my_kb.pl` test harness. I also checked all 54 `needs` conclusions after adding cycle detection to make sure the fix didn't change any valid results.
I couldn't test directly with SWI-Prolog because `swipl` wasn't installed on my machine, but the results were checked against my knowledge base's test harness. The recorded output is available in `task7output.txt`, which includes all three queries and an additional test of the cycle detection feature.

## What I Learned
The most important thing I learned was how unification and backward chaining work together. Unification allows variables to match actual facts, while backward chaining uses those matches to build a proof from the original question.
I also realized how useful a visible reasoning trace is. Instead of just getting TRUE or FALSE, I can see exactly which facts were used, which rules were applied, and where a proof failed. This makes the engine easier to debug and its answers easier to trust.