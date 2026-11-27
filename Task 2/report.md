# Task 2 Report — LLM+Logic Onboarding
**Goal:** Get the LLM + logic tools running locally and build a script that turns English into proven logic.


## What I built
- **`starter_script.py`** — takes an English question, asks ChatGPT to translate it to a Prolog query, runs it in Prolog, and prints the proven answer.
- **Tiny knowledge base used this week:**
```prolog
  human(socrates). human(plato). mortal(X) :- human(X).
```
- **Idea:** LLM *translates*, Prolog *proves* — so the answer is checkable, not guessed.

## Getting the tools up and running locally (macOS + Python 3 + Homebrew)
- **OpenAI API:**
  - Got added to lab's OpenAI namespace via Discord
  - Created key at `platform.openai.com/api-keys` → saved as `OPENAI_API_KEY` in `.env` (never in code, `.env` gitignored)
  - Installed client: `pip install openai python-dotenv`
  - Verified: `load_dotenv()` must run *before* `openai.OpenAI()` or auth fails — small test call with `gpt-4o-mini` confirmed it
- **SWI-Prolog (logic engine):**
  - Installed: `brew install swi-prolog`
  - Verified: `swipl --version` and manual test `?- human(socrates).` in REPL
  - Backup: [SWISH](https://swish.swi-prolog.org) in browser — paste `my_kb.pl`, run `run_tests.`
- **Python ↔ Prolog bridge:**
  - Installed: `pip install janus-swi`
  - Order matters — Prolog must be installed first so `janus-swi` can find it on `PATH`; `import janus_swi` failed until I did it in that order
  - Verified:
```python
    import janus_swi as janus
    janus.consult("kb", "human(socrates). mortal(X) :- human(X).")
    janus.query_once("mortal(socrates)")  # -> {'truth': True}
```
  - Gotcha: every Prolog fact needs a final `.` and variables must be capitalized (`X` not `x`)
  - Fixed system prompt to `output ONLY the Prolog query, no explanation` — otherwise ChatGPT adds markdown and Prolog rejects it

## How it works
- `English question` → **ChatGPT translates** → `mortal(socrates).` → **Prolog proves** → `True + proof`
- Diagram: `Question → ChatGPT (translate) → Prolog (prove) → Answer + Proof`

## Output:
```
AI translated your question to: mortal(socrates).                                                                                        
Prolog says: {'truth': True}
```
