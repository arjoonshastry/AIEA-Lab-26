"""Task 9 — Full LangGraph pipeline (a self-REFINING graph, not just a retrying one).

This is the REAL LangGraph deliverable, adapted to my Week 4 Lynbrook course KB.
It needs credentials + packages, so it will NOT run in a sandbox:

    pip install langgraph langchain-openai langchain-community faiss-cpu \
                janus-swi python-dotenv
    export OPENAI_API_KEY=...

For a no-API-key version that actually runs (and shows both refinement loops
firing), see `task9_langgraph_pipeline_offline.py`.

    retrieve ──▶ translate ──▶ validate ──┬─valid──▶ run_prolog ──┬─ran──▶ judge
       ▲            ▲                     │                       │          │
       │            │                     └── error ──────────────┘          │
       │            │                              │                    ┌────┴────┐
       │            └──── state["error"] ──────────┘                grounded?  not grounded
       │                  (what broke, and what the valid                 │         │
       │                   predicates are)                            explain    widen
       │                                                                           │
       └──────────────── state["k"] += 5 (retrieve MORE facts) ────────────────────┘

WHAT CHANGED, AND WHY (this file used to be broken)
---------------------------------------------------
The first version of this graph had the retry loops but no refinement. It did:

    except Exception as e:
        result = f"Error: {e}"      # captured, printed, and never read again

...then looped back to `translate` with byte-identical inputs. At temperature=0
that regenerates the same wrong query until the attempt counter runs out. The
plumbing was real; the learning was not. I only noticed while reimplementing
Logic-LM (see `TASK9A_GRAPH_EXPLAINER.md`), and this file is the fix.

There are two ways a run can go wrong, and they need two DIFFERENT repairs:

  1. The QUERY is broken -- wrong predicate, malformed syntax. The translator
     needs to be told what broke. -> carry the diagnostic in state["error"].
     (This is Logic-LM's self-refinement, Pan et al. 2023.)

  2. The ANSWER is not grounded -- the solver returned something, but it rests
     on facts the retriever never actually surfaced, so the translator was
     guessing. The translator needs MORE KNOWLEDGE, not a scolding.
     -> widen retrieval (k += 5) and try again. This is the "Retrieve MORE
     facts" box from the Week 9 assignment diagram, which the old version of
     this file never implemented.

Both repairs travel as ordinary values in the graph state. That is the argument
for a graph over a chain: the edge that routes control backwards and the channel
that carries the repair signal are the same mechanism.

Run:  python task9_langgraph_pipeline.py
"""

from typing import Optional, TypedDict

from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from dotenv import load_dotenv
import janus_swi as janus

load_dotenv()
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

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

VALID_PREDS = ("ready_for", "needs", "prereq", "completed", "same_department",
               "math", "science", "computer_science", "english")

START_K = 3          # facts retrieved on the first pass
WIDEN_BY = 5         # how many more to pull when the answer isn't grounded
MAX_K = 18           # stop widening here; past this we are just dumping the KB
MAX_ATTEMPTS = 6     # was 3. Each widen costs a fresh draft AND its repair,
                     # so two rounds of refinement need six turns, not three.


# --- The retrieval corpus, DERIVED from the KB above --------------------------
# Task 8 hand-types a second, natural-language copy of the facts for RAG. That
# is a second place the KB can drift out of sync -- `task4a_kb_audit.py` exists
# precisely because four of five such copies had drifted without anyone noticing.
# Generating the sentences from KB_PROLOG means the retriever and the solver are
# reading the same facts by construction, and adds no new site for the audit.

def kb_to_sentences(prolog: str) -> list[str]:
    """Turn each Prolog fact into one English sentence for the retriever."""
    prereqs: dict[str, list[str]] = {}
    completed: dict[str, list[str]] = {}
    departments: dict[str, list[str]] = {}

    for line in prolog.strip().splitlines():
        line = line.strip().rstrip(".")
        if ":-" in line or not line.endswith(")"):
            continue                                   # skip rules and blanks
        head, _, rest = line.partition("(")
        args = [a.strip() for a in rest.rstrip(")").split(",")]
        if head == "prereq":
            prereqs.setdefault(args[0], []).append(args[1])
        elif head == "completed":
            completed.setdefault(args[0], []).append(args[1])
        elif head in ("math", "science", "computer_science", "english"):
            departments.setdefault(head, []).append(args[0])

    lines = [f"{course} requires {' and '.join(reqs)}"
             for course, reqs in prereqs.items()]
    lines += [f"{student} completed {', '.join(done)}"
              for student, done in completed.items()]
    lines += [f"{', '.join(courses)} are {dept.replace('_', ' ')} courses"
              for dept, courses in departments.items()]
    lines += [
        "ready_for: a student is ready for a course if they completed a prerequisite",
        "needs: a course needs an earlier course directly or through a chain",
        "same_department: two courses share a department if both are math, both "
        "science, both computer science, or both english",
    ]
    return lines


KB_SENTENCES = kb_to_sentences(KB_PROLOG)
VECTORSTORE = FAISS.from_documents(
    [Document(page_content=s) for s in KB_SENTENCES], OpenAIEmbeddings())


class PipelineState(TypedDict):
    question: str
    kb: str
    facts: str                # the retrieved context the translator gets to see
    k: int                    # how many facts to retrieve -- grows on widen
    prolog_query: str
    last_query: str           # the query that failed, shown to the repair prompt
    prolog_result: str
    explanation: str
    error: Optional[str]      # <-- repair signal #1: what broke, and what's valid
    is_valid: bool
    untranslatable: bool      # the KB simply cannot express this question
    grounded: bool
    attempts: int
    facts_before_widen: Optional[int]   # detects a widen that gained nothing


# --- Chains -------------------------------------------------------------------

draft_chain = ChatPromptTemplate.from_messages([
    ("system", "Translate the question into ONE Prolog query for this KB. "
               "Predicates: ready_for/2, needs/2, prereq/2, completed/2, "
               "same_department/2. Output ONLY the query, ending with a period. "
               "If these predicates cannot express the question at all, output "
               "exactly: cannot_translate"),
    ("user", "Relevant facts:\n{facts}\n\nQuestion: {question}\n\nProlog query:"),
]) | llm | StrOutputParser()

# The refinement prompt. The ONLY difference from the draft prompt is that it
# gets to see what went wrong last time -- which is the entire contribution of
# Logic-LM's self-refinement module.
refine_chain = ChatPromptTemplate.from_messages([
    ("system", "Your previous Prolog query was rejected. Read the error message, "
               "work out what it is telling you, and output a CORRECTED query. "
               "Predicates: ready_for/2, needs/2, prereq/2, completed/2, "
               "same_department/2. Output ONLY the query, ending with a period."),
    ("user", "Relevant facts:\n{facts}\n\nQuestion: {question}\n"
             "Previous query: {previous}\nError: {error}\n\nCorrected query:"),
]) | llm | StrOutputParser()

# The judge asks about GROUNDING, not vibes. "Is this answer supported by the
# facts we actually retrieved?" is a question with a checkable answer, and a
# 'no' points at a specific repair: retrieve more.
judge_chain = ChatPromptTemplate.from_messages([
    ("system", "You check whether a logic result is GROUNDED in the evidence. "
               "Say 'no' if answering the question needs a fact that is missing "
               "from the retrieved facts below. Reply ONLY 'yes' or 'no'."),
    ("user", "Retrieved facts:\n{facts}\n\nQuestion: {question}\n"
             "Query: {query}\nResult: {result}\n\nGrounded?"),
]) | llm | StrOutputParser()

explain_chain = ChatPromptTemplate.from_messages([
    ("system", "Explain this logic result in plain English for a 9th grader, "
               "including the reasoning chain."),
    ("user", "Q: {question}\nQuery: {query}\nResult: {result}"),
]) | llm | StrOutputParser()


# --- Nodes --------------------------------------------------------------------

def retrieve(state: PipelineState) -> dict:
    """Pull the k most relevant facts. k grows every time `widen` fires."""
    k = state.get("k") or START_K
    hits = VECTORSTORE.as_retriever(search_kwargs={"k": k}).invoke(state["question"])
    facts = "\n".join(d.page_content for d in hits)
    print(f"  retrieve  (k={k}) -> {len(hits)} facts")
    return {"facts": facts, "k": k}


def translate(state: PipelineState) -> dict:
    """Draft a query -- or repair the last one, if state carries an error.

    This node cannot tell whether it is being retried or refined. It just reads
    state["error"]. Everything that makes refinement work is in what the EDGE
    chose to leave there.
    """
    attempts = state.get("attempts", 0) + 1
    error = state.get("error")
    if error is None:
        query = draft_chain.invoke(
            {"facts": state["facts"], "question": state["question"]})
    else:
        query = refine_chain.invoke(
            {"facts": state["facts"], "question": state["question"],
             "previous": state.get("last_query", ""), "error": error})
    query = query.strip().strip("`").strip()
    print(f"  translate #{attempts} -> {query}"
          + ("   (repairing)" if error else ""))
    return {"prolog_query": query, "attempts": attempts, "last_query": query}


def validate(state: PipelineState) -> dict:
    """Check the query is well-formed, and say exactly what is wrong if not.

    The old version returned a bare True/False. A boolean is useless as a repair
    signal -- you cannot fix a query from the word "INVALID". The diagnostic
    below names the culprit AND lists the alternatives, which is the shape of
    error message a translator can actually act on (and the shape SWI-Prolog
    itself produces: "Unknown procedure: eligible_for/2").
    """
    q = state["prolog_query"].strip().rstrip(".")
    head = q.split("(")[0].strip() if "(" in q else q

    if head == "cannot_translate":
        # Refusal, not failure. No amount of refinement turns a question about
        # Pokemon into a course-prerequisite goal, so looping on it would just
        # burn the attempt budget -- and here that means real API calls.
        print("  validate  -> UNTRANSLATABLE, the KB cannot express this question")
        return {"is_valid": False, "untranslatable": True, "error": None}

    if not q.endswith(")") or "(" not in q:
        error = (f"malformed query {q!r}: it must look like "
                 f"predicate(Arg1, Arg2) and end with a period.")
    elif head not in VALID_PREDS:
        error = (f"unknown predicate {head!r}. "
                 f"Known predicates are: {', '.join(VALID_PREDS)}.")
    else:
        error = None

    print(f"  validate  -> {'valid' if error is None else 'INVALID: ' + error}")
    return {"is_valid": error is None, "untranslatable": False, "error": error}


def run_prolog(state: PipelineState) -> dict:
    """Run the query, surfacing the solver's error instead of swallowing it.

    The line that used to read `result = f"Error: {e}"` and go nowhere is now
    `"error": str(exc)`, which the conditional edge below routes back into
    `translate`. That one-value change is the whole difference between a retry
    loop and a refinement loop.
    """
    janus.consult("kb", state["kb"])
    goal = state["prolog_query"].strip().rstrip(".")
    try:
        result = str(janus.query_once(goal))
    except Exception as exc:
        print(f"  run_prolog-> SOLVER ERROR: {exc}")
        return {"prolog_result": "", "error": str(exc)}
    print(f"  run_prolog-> {result}")
    return {"prolog_result": result, "error": None}


def judge(state: PipelineState) -> dict:
    verdict = judge_chain.invoke({
        "facts": state["facts"], "question": state["question"],
        "query": state["prolog_query"], "result": state["prolog_result"]})
    ok = "yes" in verdict.lower()
    print(f"  judge     -> {'grounded' if ok else 'NOT grounded in retrieved facts'}")
    return {"grounded": ok}


def widen(state: PipelineState) -> dict:
    """Repair signal #2: the query was fine, the CONTEXT was too thin.

    Note that this clears state["error"]. A grounding failure is not the
    translator's mistake, so sending it a scolding would be the wrong repair --
    it gets a bigger pile of facts and a clean first draft instead.
    """
    new_k = min(state["k"] + WIDEN_BY, MAX_K)
    print(f"  widen     -> retrieving {new_k} facts instead of {state['k']}")
    # Remember how much evidence we had, so the edge below can tell whether
    # asking for more actually produced more.
    return {"k": new_k, "error": None,
            "facts_before_widen": len(state["facts"].splitlines())}


def explain(state: PipelineState) -> dict:
    text = explain_chain.invoke({
        "question": state["question"], "query": state["prolog_query"],
        "result": state["prolog_result"] or "(no result -- gave up)"})
    print(f"  explain   -> {text}")
    return {"explanation": text}


# --- Conditional edges (the decision diamonds) --------------------------------

def after_validate(state: PipelineState) -> str:
    if state.get("untranslatable"):
        return "explain"
    if state["is_valid"]:
        return "run_prolog"
    return "explain" if state["attempts"] >= MAX_ATTEMPTS else "translate"


def after_run(state: PipelineState) -> str:
    """A solver error is a repair signal, not a dead end."""
    if state["error"] is None:
        return "judge"
    return "explain" if state["attempts"] >= MAX_ATTEMPTS else "translate"


def after_judge(state: PipelineState) -> str:
    if state["grounded"] or state["attempts"] >= MAX_ATTEMPTS or state["k"] >= MAX_K:
        return "explain"
    # Don't loop on a retriever that has nothing left to give. Raising k only
    # helps while the corpus still has matching lines to hand over; once a widen
    # comes back with no new evidence, widening again is pure wheel-spinning.
    before = state.get("facts_before_widen")
    if before is not None and len(state["facts"].splitlines()) <= before:
        print("  after_judge-> widening added no new facts, accepting as-is")
        return "explain"
    return "widen"


graph = StateGraph(PipelineState)
for name, fn in [("retrieve", retrieve), ("translate", translate),
                 ("validate", validate), ("run_prolog", run_prolog),
                 ("judge", judge), ("widen", widen), ("explain", explain)]:
    graph.add_node(name, fn)

graph.set_entry_point("retrieve")
graph.add_edge("retrieve", "translate")
graph.add_edge("translate", "validate")
graph.add_conditional_edges("validate", after_validate)
graph.add_conditional_edges("run_prolog", after_run)
graph.add_conditional_edges("judge", after_judge)
graph.add_edge("widen", "retrieve")          # the "retrieve MORE facts" loop
graph.add_edge("explain", END)
pipeline = graph.compile()


def ask(question: str) -> dict:
    print(f"\n=== {question} ===")
    return pipeline.invoke({
        "question": question, "kb": KB_PROLOG, "facts": "", "k": START_K,
        "prolog_query": "", "last_query": "", "prolog_result": "",
        "explanation": "", "error": None, "is_valid": False,
        "untranslatable": False,
        "grounded": False, "attempts": 0, "facts_before_widen": None})


if __name__ == "__main__":
    print(pipeline.get_graph().draw_ascii())   # LangGraph draws itself
    for q in ["Is Alex ready for Algebra 2?",
              "Does Calculus AB need Algebra 1?",
              "Is Alex ready for Precalculus?",
              "Does AP Physics C need Algebra 1?",   # long chain -> exercises widen
              "Is Pikachu strong against Squirtle?"]:  # refused, not retried
        out = ask(q)
        print(f"FINAL: {out['explanation']}  "
              f"(attempts={out['attempts']}, k={out['k']})")