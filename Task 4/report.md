# Task 4 Report — Build Your Own KB
**Goal:** Build my own knowledge base (facts + rules), query it in Prolog, run it through Python, and visualize it.


## The topic I chose
- **Lynbrook High School courses and their prerequisites**, from the real *Lynbrook Course Selection & Planning Guide*
- I picked it because I actually use it — "which classes am I allowed to take next?" is a real question, and rules like "Algebra 1 before Geometry" are exactly what a logic engine is good at. Every answer is checkable against the guide.

## What I built — `my_kb.pl`
- **Facts** — prerequisites (`prereq(geometry, algebra1).`), departments (`math(geometry).`), and what a student has finished (`completed(alex, geometry).`).
- **Three rules:**
  - `ready_for(Student, Course)` — is a student eligible yet?
  - `needs(Course, Earlier)` — everything a course depends on. **Recursive**, and the interesting one.
  - `same_department(X, Y)` — are two courses in the same department?

## KB graph
```
        MATH DEPARTMENT
  algebra1 → geometry → algebra2 → precalculus → calculus_ab
     │                     │
     ▼                     ▼
  COMPUTER SCIENCE     (needed by)
  computer_programming_java → ap_cs_a ← algebra2

        SCIENCE DEPARTMENT
  biology → chemistry ← algebra1

  Arrows read: "left course must be finished before right course."
```

## Three queries
| # | Query | Answer | Meaning |
| --- | --- | --- | --- |
| 1 | `ready_for(alex, algebra2).` | `true` | Alex finished Geometry, a prereq for Algebra 2. |
| 2 | `needs(calculus_ab, algebra1).` | `true` | Depends on Algebra 1 through a hidden 4-step chain. |
| 3 | `same_department(geometry, calculus_ab).` | `true` | Both are math. |
- Also ran `math(X).` (lists every math course by backtracking) and `ready_for(alex, precalculus).` → `false`, correctly, since Alex hasn't finished Algebra 2.
- 
## Example:
- Calculus AB needs Precalculus → Precalculus needs Algebra 2 → Algebra 2 needs Geometry → Geometry needs Algebra 1
- Therefore Calculus AB needs Algebra 1
```prolog
needs(Course, Earlier) :- prereq(Course, Earlier).
needs(Course, Earlier) :- prereq(Course, Middle), needs(Middle, Earlier).
```
- The second line calls `needs` inside itself, so Prolog follows the chain as far back as it goes. 

## Running it in Python too
- Loaded the same `my_kb.pl` through `janus-swi` — Python gave the **exact same answers** as SWI-Prolog: same eligibility, same hidden chain, and the loop listed every math course.

## 



## 
