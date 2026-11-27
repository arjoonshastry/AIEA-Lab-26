# Task 8 Report — LangChain


## What RAG Is
RAG is like an open-book test. Instead of relying only on what an AI remembers from training, it searches a knowledge base and adds relevant facts to the prompt. This keeps the prompt smaller and helps ground the answer in information I control. It is commonly used in chatbots that search websites or answer questions about documents.

## The Pipeline
I built a four-stage pipeline:
1. **Retrieve:** Find relevant facts from the knowledge base.
2. **Translate:** Convert the English question into a Prolog query.
3. **Solve:** Use Prolog to determine whether the query is true or false.
4. **Explain:** Convert the solver's result into plain English.
Each stage is connected using LangChain's `|` pipe syntax, such as `prompt | llm | StrOutputParser()`.

## What I Built
I made two versions because the full version requires an API key:
- `task8_langchain_pipeline.py` uses FAISS, OpenAI embeddings, `ChatOpenAI`, and `janus-swi`. It is the intended real implementation, but cannot run in the sandbox without an API key.
- `archive/scripts/task8_langchain_pipeline_offline.py` uses a keyword-based retriever, a rule-based translator, and my Task 7 backward-chaining engine. It keeps the same four-stage structure and runs without external services.
I used the offline version to generate the output in `task8output.txt`. The reading summary is in `TASK8_READING_SUMMARY.md`.

## Results
After expanding the Week 4 knowledge base from 8 facts to 30, I reran all seven questions so the retrieval results would reflect the updated database.
Three example questions worked as expected:
- **"Is Alex ready for Algebra 2?"** returned TRUE. The engine found that Alex completed Algebra 1, which is the prerequisite.
- **"Does Calculus AB need Algebra 1?"** returned TRUE by following the prerequisite chain through Precalculus and Algebra 2.
- **"Is Alex ready for Precalculus?"** returned FALSE because the knowledge base does not show that Alex completed Algebra 2.

## Failure Case
I also tested an unrelated question: "Is Pikachu strong against Squirtle?" The pipeline retrieved an irrelevant rule, but the translator could not find a matching predicate or course in the knowledge base. It stopped before reaching the solver.
This was useful because each stage prints its output, making it clear where the pipeline failed. Instead of producing an unsupported answer, it identified the translation problem.
Errors can occur at every stage. Retrieval might miss an important fact, translation might generate an invalid query, the knowledge base might be incomplete, or the explanation model might misinterpret the solver's result.

## What I Learned
The biggest takeaway was that connecting multiple AI tools does not automatically make a system reliable. Each stage depends on the previous one, so an error early in the pipeline can affect the final answer. Printing each stage makes these problems easier to identify.
Week 9 later added a validator and retry loop, but it did not initially fix translation errors because it reused the same inputs. Task 8a explored feeding the solver's error message back into the translation prompt, and Task 9 was later repaired using a similar approach.
This project reused my Week 4 knowledge base and Week 7 backward-chaining engine.