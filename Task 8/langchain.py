"""Task 8 — Full LangChain pipeline (RAG -> translate -> Prolog -> explain).

This is the REAL LangChain deliverable, adapted to my Week 4 Lynbrook course KB.
It needs credentials + packages, so it will NOT run in a sandbox:

    pip install langchain langchain-openai langchain-community faiss-cpu \
                langchain-text-splitters janus-swi python-dotenv
    export OPENAI_API_KEY=...        (or a .env file)

If you just want to SEE the architecture run end-to-end with no API key, use
`task8_langchain_pipeline_offline.py`, which stubs the LLM and reuses my Task 7 engine.

Pipeline:
  1. RAG      - retrieve the relevant KB facts for the question
  2. LLM      - translate question + facts into a Prolog query
  3. Prolog   - run the query (janus-swi bridge)
  4. LLM      - explain the result in plain English
"""

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import CharacterTextSplitter
from dotenv import load_dotenv
from pathlib import Path
import janus_swi as janus

# Load .env from the script's own directory so it works
# regardless of where you run the command from.
# .env is gitignored; .env.example is the commitable template (cp .env.example .env).
load_dotenv(dotenv_path=Path(__file__).parent / ".env")
load_dotenv()  # also check cwd / parent dirs as fallback

# --- The Week 4 KB, as (a) natural-language facts for RAG and (b) Prolog ------

KB_FACTS_TEXT = """
To take geometry you must first finish algebra1.
To take algebra2 you must first finish geometry.
To take precalculus you must first finish algebra2.
To take calculus_ab you must first finish precalculus.
To take chemistry you must first finish biology and algebra1.
Alex has completed algebra1, geometry, and biology.
A student is ready_for a course if they completed one of its prerequisites.
needs(Course, Earlier) is true if Earlier is a prerequisite, directly or via a chain.
"""

KB_PROLOG = """
prereq(geometry, algebra1).
prereq(algebra2, geometry).
prereq(precalculus, algebra2).
prereq(calculus_ab, precalculus).
prereq(ap_calculus_bc, calculus_ab).
prereq(ap_statistics, algebra2).
prereq(chemistry, biology).
prereq(chemistry, algebra1).
prereq(physics, algebra2).
prereq(ap_biology, chemistry).
prereq(ap_chemistry, chemistry).
prereq(ap_chemistry, algebra2).
prereq(ap_physics_c, physics).
prereq(ap_physics_c, calculus_ab).
prereq(computer_programming_java, algebra1).
prereq(ap_cs_a, computer_programming_java).
prereq(ap_cs_a, algebra2).
prereq(ap_cs_principles, algebra1).
prereq(data_structures, ap_cs_a).
prereq(english10, english9).
prereq(american_literature, english10).
prereq(ap_english_literature, american_literature).
completed(alex, algebra1).
completed(alex, geometry).
completed(alex, biology).
completed(bella, algebra1).
completed(bella, geometry).
completed(bella, algebra2).
completed(bella, biology).
completed(bella, chemistry).
completed(bella, english9).
completed(bella, english10).
completed(carlos, algebra1).
completed(carlos, computer_programming_java).
completed(carlos, english9).
completed(dana, algebra1).
completed(dana, geometry).
completed(dana, algebra2).
completed(dana, precalculus).
completed(dana, biology).
completed(dana, chemistry).
completed(dana, physics).
completed(dana, english9).
completed(dana, english10).
completed(dana, american_literature).
completed(evan, english9).
math(algebra1).
math(geometry).
math(algebra2).
math(precalculus).
math(calculus_ab).
math(ap_calculus_bc).
math(ap_statistics).
science(biology).
science(chemistry).
science(physics).
science(ap_biology).
science(ap_chemistry).
science(ap_physics_c).
computer_science(computer_programming_java).
computer_science(ap_cs_a).
computer_science(ap_cs_principles).
computer_science(data_structures).
english(english9).
english(english10).
english(american_literature).
english(ap_english_literature).
ready_for(S, C) :- prereq(C, R), completed(S, R).
needs(C, E) :- prereq(C, E).
needs(C, E) :- prereq(C, M), needs(M, E).
same_department(X, Y) :- math(X), math(Y).
same_department(X, Y) :- science(X), science(Y).
same_department(X, Y) :- computer_science(X), computer_science(Y).
same_department(X, Y) :- english(X), english(Y).
"""

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# --- Step 1: RAG index -------------------------------------------------------
splitter = CharacterTextSplitter(chunk_size=120, chunk_overlap=20, separator="\n")
docs = splitter.create_documents([KB_FACTS_TEXT])
retriever = FAISS.from_documents(docs, OpenAIEmbeddings()).as_retriever()

# --- Step 2: translation chain (facts + question -> Prolog query) ------------
translate_prompt = ChatPromptTemplate.from_messages([
    ("system", "You translate questions about course prerequisites into a single "
               "Prolog query for this KB. Predicates: prereq/2, completed/2, "
               "ready_for/2, needs/2. Output ONLY the query, ending with a period."),
    ("user", "Relevant facts:\n{context}\n\nQuestion: {question}\n\nProlog query:"),
])
translate = translate_prompt | llm | StrOutputParser()

# --- Step 4: explanation chain ----------------------------------------------
explain_prompt = ChatPromptTemplate.from_messages([
    ("system", "Explain this logic result in plain English for a 9th grader, "
               "including the reasoning chain."),
    ("user", "Question: {question}\nProlog query: {query}\nResult: {result}\nExplain:"),
])
explain = explain_prompt | llm | StrOutputParser()


def run_prolog(query: str) -> str:
    janus.consult("kb", KB_PROLOG)
    try:
        return str(janus.query_once(query.strip().rstrip(".")))
    except Exception as e:
        return f"Error: {e}"


def ask(question: str):
    print(f"\n=== Question: {question} ===")
    facts = retriever.invoke(question)
    context = "\n".join(d.page_content for d in facts)
    print(f"[1] RAG retrieved:\n{context}")
    query = translate.invoke({"context": context, "question": question}).strip()
    print(f"[2] LLM -> Prolog: {query}")
    result = run_prolog(query)
    print(f"[3] Prolog result: {result}")
    answer = explain.invoke({"question": question, "query": query, "result": result})
    print(f"[4] Explanation: {answer}")


if __name__ == "__main__":
    ask("Is Alex ready for Algebra 2?")
    ask("Does Calculus AB need Algebra 1?")
    ask("Is Alex ready for Precalculus?")