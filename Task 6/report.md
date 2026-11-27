# Task 6 Report — Other Kinds of Logic
Goal: Explore two types of logic that go beyond regular true/false reasoning: fuzzy logic and linear temporal logic (LTL).


## The Two Logics
I explored two different approaches to reasoning:
|  | Fuzzy Logic | Linear Temporal Logic |
| --- | --- | --- |
| Main idea | Degrees of truth | Reasoning about time |
| Values | Numbers from 0 to 1 | True or false |
| Main question | How true is something? | Will something eventually happen? |
## 1. Fuzzy Logic
Fuzzy logic allows something to be partially true instead of forcing every answer to be either true or false. For example, a temperature of 85°F could be considered 0.62 hot and 0.30 warm.
Unlike probability, which measures how likely something is, fuzzy logic measures how strongly something belongs to a category.
I created `task6_fuzzy_demo.py` using a simple rule: `IF hot AND humid THEN fan_fast`. The program calculates membership values and uses them to determine fan speed.
| Temperature | Humidity | Fan Speed |
| --- | --- | --- |
| 85°F | 80% | 0.62 |
| 95°F | 90% | 0.88 |
| 70°F | 40% | 0.25 |
| 65°F | 20% | 0.12 |
| 100°F | 100% | 1.00 |
This showed how one rule can produce different levels of output instead of just turning something on or off. Fuzzy logic is commonly used in things like air conditioners, washing machines, and camera autofocus.

## 2. Linear Temporal Logic (LTL)
LTL adds the ability to reason about how things change over time. I learned four main operators:
- `X` — True in the next step.
- `F` — Eventually becomes true.
- `G` — Always remains true.
- `U` — Remains true until something else happens.
I used a self-driving car example to understand how these rules work. For instance, `G(speed < speed_limit)` means the car must always stay under the speed limit, while `F(reached_destination)` means it must eventually reach its destination.
I built `task6_ltl_demo.py`, a basic checker that tests these rules against sequences of events.
One test checked whether every request eventually receives a response. It passed when the response appeared two steps later. Other tests intentionally failed because their conditions weren't satisfied.
This was important because it showed that the checker wasn't just returning true for everything. It could identify when a rule was actually violated.

## Comparing Them to My Week 4 Knowledge Base
I used my Lynbrook course knowledge base and the question: "Is Alex ready for AP Calculus BC?"
- Regular logic (Prolog): Returns true or false depending on whether Alex meets the prerequisites.
- Fuzzy logic: Could represent readiness as 0.7, meaning Alex is somewhat ready rather than simply ready or not ready.
- Temporal logic: Could represent requirements such as not taking AP Calculus BC until Precalculus is completed.
These examples show three different ways of looking at the same situation. My existing knowledge base only handles the first because it doesn't represent degrees of truth or time.

## What I Learned
The biggest difference I noticed is that fuzzy logic and temporal logic solve completely different problems. Fuzzy logic is useful when categories aren't clearly defined, while temporal logic is useful when the order and timing of events matter.
I found temporal logic more interesting because it introduced questions my knowledge base couldn't answer before. For example, `G(¬crash)` means never crash, while `F(arrive)` means eventually reach the destination. A car that never moves could satisfy the first rule but fail the second, showing why both safety and liveness matter.
Both demos were written in standard Python and required no additional packages or API keys. Fuzzy logic was relatively easy to implement because most of the calculations involved basic operations like `min`, `max`, and subtraction. LTL took more work because I had to implement the operators and test them against event sequences myself.
Next step: I would like to run my LTL checker on an actual four-year Lynbrook course plan instead of the small test sequences I used. This would make the experiment more realistic and connect temporal reasoning directly to my existing knowledge base.