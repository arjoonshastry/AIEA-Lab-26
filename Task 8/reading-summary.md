# Task 8 — Tutorial


## What Is LangChain?
LangChain is a framework for building applications that use multiple AI steps. Instead of making one LLM call and getting a response, an application might need to search for information, ask a model to process it, run a tool, and explain the result. LangChain provides reusable components that can be connected into a pipeline.
The basic idea is to give each component one job and connect them together, like:
`Retriever → LLM → Tool/Logic → Explainer`

## Main Building Blocks
LangChain has several important components:
- **Models:** Wrappers around language models, such as `ChatOpenAI`. They make it easier to switch between different model providers.
- **Prompt templates:** Reusable prompts with placeholders that are filled in when the chain runs. This separates prompt instructions from the actual input.
- **Output parsers:** Convert a model's response into a usable format. For example, `StrOutputParser()` returns plain text.
- **Retrievers and vector stores:** Search a knowledge base for information relevant to a question.

## LangChain Expression Language (LCEL)
LangChain uses the `|` operator to connect components from left to right. This is called LangChain Expression Language (LCEL). The output of one component becomes the input of the next.
For example:
```javascript
chain = prompt | llm | StrOutputParser()
result = chain.invoke({"kb": kb, "question": "Is Socrates mortal?"})
```
Chains also support methods like `.batch()` and `.stream()`. This makes it easier to run multiple inputs or receive results as they are generated.
## Retrieval-Augmented Generation (RAG)
RAG stands for Retrieval-Augmented Generation. I think of it as giving an AI an open-book test instead of making it rely only on what it remembers from training. It searches a knowledge base first and adds only the relevant information to the prompt.
The process has four main steps:
1. **Split:** Divide documents into smaller chunks.
2. **Embed:** Convert the chunks into vectors that represent their meaning and store them in a vector database such as FAISS.
3. **Retrieve:** Find the chunks most relevant to the question.
4. **Augment:** Add the retrieved information to the prompt before generating an answer.
RAG is useful because large knowledge bases cannot fit entirely into a prompt. Retrieving only relevant information saves space and helps keep answers grounded in actual sources. This is the same general approach used by search-connected chatbots and document question-answering tools.

## Why This Matters for Interpretability
One important advantage of a LangChain pipeline is that its individual steps can be inspected. We can see what information was retrieved, what query the LLM generated, what the solver returned, and how the final explanation was produced.
If an answer is incorrect, we can identify whether the problem came from retrieval, translation, the knowledge base, or the explanation. This is more useful than treating the entire process as one black-box AI response.
Overall, LangChain makes it easier to build multi-step AI systems, while RAG helps those systems use relevant information instead of relying entirely on the model's training.
