# Task 5 Report — Logic-LM
**Goal:** Reproduce a published neuro-symbolic paper using the authors' original code and test it with my own knowledge base.


## Why I Chose Logic-LM
I initially looked at Symbol-LLM, but its repository didn't include the actual research implementation. The demo also relied on outdated dependencies and hardware requirements that my Mac couldn't support. I tested the released model and found that it could generate FOL but not Prolog, which made it difficult to use for this project.
I switched to Logic-LM because it included working research code, datasets, and saved GPT-4 outputs. It also uses Pyke, which fits better with the Prolog-based work from my previous tasks.

## Reproducing the Results
I successfully reproduced the paper's execution rates and execution accuracies across all five datasets.
| Dataset | Solver | Exe_Rate | Exe_Acc |
| --- | --- | --- | --- |
| PrOntoQA | Pyke | 100.0% | 83.2 |
| ProofWriter | Pyke | 99.0% | 79.6 |
| LogicalDeduction | CSP | 100.0% | 87.6 |
| AR-LSAT | Z3 | 32.6% | 60.0 |
| FOLIO | Prover9 | 79.9% | 80.4 |
All five results matched the paper exactly. Exe_Rate measures how many generated programs successfully execute, while Exe_Acc measures accuracy on those programs.
I also ran into several environment problems, including outdated dependencies, a Linux-only Prover9 binary, and compatibility issues with newer Python versions. I fixed nine issues in total, with five requiring source-code changes. I saved those changes in `scripts/logic-lm-2026-fixes.patch` and verified them on a fresh clone.
One important issue was that AR-LSAT only had a 32.6% execution rate. Since I couldn't access the paper's paid chain-of-thought backup strategy, I used random guessing for programs that failed. This made overall accuracy inconsistent between runs, so I focused on Exe_Rate and Exe_Acc instead.

## Testing My Own Knowledge Base
I created `scripts/task5_logic_lm_lynbrook.py` to test Logic-LM with my Lynbrook course knowledge base. However, its Pyke wrapper mainly supports unary predicates, while my knowledge base uses binary relationships such as `prereq(chemistry, biology)`.
I worked around this by including course names directly in predicate names. This allowed me to test nine questions across all five students, and all nine were answered correctly.
There were still some limitations. Recursive prerequisite rules couldn't be represented, missing information returned Unknown instead of False, and department facts weren't used. Courses without prerequisites also couldn't be queried.
The 100% result only measures my encoding and the solver. I never tested GPT-4's ability to translate my actual knowledge base.

## Testing With My Own Solver
I also used the paper's saved GPT-4 translations with my Task 7 reasoning engine instead of Pyke. PrOntoQA reproduced the paper's accuracy of 0.8320 exactly.
ProofWriter initially scored 0.7704 because my backward chainer had no loop detection. After fixing this, accuracy increased to 0.7960, nearly matching the paper's 0.7963.
This was an important lesson: I initially blamed the difference on backward versus forward chaining, but the actual problem was a bug in my own code. Both datasets now reproduce using an independently implemented solver.

## Takeaways
The biggest thing I learned is that the LLM is often the bottleneck, not the logic solver. Synthetic datasets reached nearly 100% execution, while AR-LSAT only reached 32.6%. This suggests that translating real-world questions into formal logic is much harder than translating structured problems.
I also learned how difficult it can be to reproduce older research code on modern systems. Even though Logic-LM's original implementation was available, outdated dependencies and compatibility issues took considerable effort to fix.
I wasn't able to test GPT-4 on my own knowledge base, reproduce the paid chain-of-thought backup results, or run the original `self_refinement.py`. However, I was able to reproduce all five datasets, test my own knowledge base, and independently verify two of the paper's results.