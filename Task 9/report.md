# Task 9 Report — The Full Pipeline (LangGraph)


## What I Built
For Task 9, I expanded Week 8's straight-line LangChain pipeline into a graph that can check its own results and retry when something goes wrong.
I created two versions:
- `task9_langgraph_pipeline.py` uses LangGraph, `ChatOpenAI`, FAISS, and `janus-swi`. It requires an API key and additional packages.
- `archive/scripts/task9_langgraph_pipeline_offline.py` uses the same graph structure but replaces the LLM and Prolog with my Task 7 engine. It runs without external services.
The recorded results are in `task9output.txt`, and the reading summary is in `TASK9_READING_SUMMARY.md`.

## Why Use a Graph?
Week 8's pipeline could only move in one direction: retrieve, translate, solve, and explain. If the generated Prolog query was incorrect, the process stopped.
LangGraph uses nodes, edges, and shared state to create a state machine. Conditional edges allow the pipeline to make decisions, retry steps, and follow different paths depending on what went wrong.
The goal was to move from simply generating an answer to generating, checking, and repairing one.

## What Went Wrong Initially
My first version had a major problem: it captured Prolog errors but never actually used them. It sent the pipeline back to translation with identical inputs. Since the model used temperature 0, it would repeatedly generate the same incorrect query.
The offline test was also misleading because its stub was programmed to succeed on the second attempt, regardless of whether the error was actually used. I discovered this while working on the Logic-LM implementation and documented the mistake instead of hiding it.

## The Fix: Two Refinement Paths
I added two ways for the graph to recover:
- **Broken query:** The validator now returns a useful diagnostic, such as an unknown predicate and a list of valid alternatives. This error is added to `state["error"]` and passed into the next translation prompt.
- **Missing facts:** If the solver's answer is not supported by the retrieved information, the graph increases `k` by 5, retrieves more facts, and tries again.
The judge now checks whether the answer is grounded in the retrieved facts instead of simply asking whether it seems correct.

## Testing the Refinement
To test whether the repair path actually worked, I made the offline translator generate the same incorrect predicate on every fresh attempt. It could only recover by reading and using the validator's error message.
I also ran an ablation test comparing the graph with and without the error message:
| Question | Error dropped | Error carried |
| --- | --- | --- |
| Alex ready for Algebra 2? | Failed | Solved in 6 |
| Calculus AB needs Algebra 1? | Failed | Solved in 2 |
| Alex ready for Precalculus? | Failed | Solved in 4 |
| AP Physics C needs Algebra 1? | Failed | Solved in 2 |
The graph solved **0/4 questions without the error** and **4/4 with it**. This demonstrates that the repair signal was actually being used. However, it does not prove that refinement improves a real LLM, since the offline translator was specifically designed to fail without the error message.
The retrieval loop also mattered. For the Algebra 2 question, Alex was missing from the initial top three results. Increasing the retrieval limit eventually brought in the necessary facts.
I added safeguards to prevent endless retries, including stopping when retrieval makes no progress and limiting untranslatable questions to one attempt.

## Other Improvements
I also fixed two retrieval problems. First, the real version now generates its retrieval corpus directly from `KB_PROLOG` using `kb_to_sentences()`, preventing the retriever and solver from using different knowledge bases. Second, I fixed question normalization so searches like "Algebra 2" can match the token `algebra2`.

## Final Result
The nine-week project now has a complete pipeline:
1. Accepts a question in plain English.
2. Retrieves relevant facts using RAG.
3. Translates the question into formal logic.
4. Solves it using my backward-chaining engine.
5. Validates and judges the result.
6. Retries using error messages or additional facts.
7. Explains the reasoning through visible output.
My biggest takeaway is that a reliable AI system needs more than a good initial answer. It needs ways to detect errors, identify their causes, and attempt repairs. Making each stage visible also makes the entire system easier to debug and understand.
*Reuses the Week 4 knowledge base and Week 7 backward-chaining engine.*