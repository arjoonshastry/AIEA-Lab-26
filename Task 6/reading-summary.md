# Task 6 — Reading Summary

## Fuzzy Logic
Fuzzy logic allows truth values between 0 and 1 instead of only true or false. This is useful for describing vague ideas such as "hot" or "tall." For example, a temperature of 85°F could have a membership value of 0.62 for "hot." Something can also be partly warm and partly hot at the same time.
Fuzzy logic uses membership functions and rules to produce results. Its basic operations are `AND = min`, `OR = max`, and `NOT = 1 − a`. A fuzzy inference system first converts inputs into fuzzy values, applies IF–THEN rules, and then converts the result back into a regular number.
One important distinction is the difference between fuzziness and probability. Fuzziness describes how much something belongs to a category, while probability describes how likely something is to happen. For example, a glass can be 0.5 full even if we are completely certain about its water level.
Fuzzy logic is commonly used in control systems such as washing machines, air conditioners, and autofocus systems. It allows devices to respond gradually instead of switching between only two states.

## Linear Temporal Logic
Linear Temporal Logic (LTL) adds time to traditional logic. It represents time as a sequence of states called a trace. LTL uses four main operators: **X** means next, **F** means eventually, **G** means always, and **U** means until.
These operators help describe two important types of properties. Safety properties state that something bad must never happen, such as `G(¬crash)`. Liveness properties state that something good must eventually happen, such as `G(request → F response)`. A system could satisfy safety while failing liveness. For example, a car that never moves will never crash, but it also will never reach its destination.
LTL is used in formal verification. A model checker can examine whether a property holds across possible system traces instead of relying on a few tests. This is especially useful for checking the reliability and safety of complex systems.

## Why These Logics Matter
Both logics make reasoning more understandable. Fuzzy logic provides graded answers, such as saying something is 0.85 likely to belong to a category, rather than simply labeling it true or false. LTL allows us to describe rules about a system over time and check whether those rules are satisfied.
They also connect to the idea of using an LLM to translate English into formal rules while a separate engine performs the actual reasoning. This makes the results easier to inspect and verify.

## The Three Logics I Set Aside
- **Datalog:** Similar to Prolog, but designed for databases. It uses facts and recursive rules without function symbols, which allows evaluation to terminate. It is also used with graph databases.
- **Deontic Logic:** Deals with duties and permissions. It uses operators for obligatory (O), permitted (P), and forbidden (F) actions. Being obligated to do something does not mean it will actually happen.
- **Probabilistic Soft Logic:** Combines logical rules with weighted, soft truth values between 0 and 1. It uses optimization to make reasoning more scalable and can combine uncertain evidence with logical constraints.
