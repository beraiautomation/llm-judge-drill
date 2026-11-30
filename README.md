# LLM Judge Drill

**An LLM judge decides your release. Nobody checked the judge. Fix it, then prove it works.**

[![ci](https://github.com/beraiautomation/llm-judge-drill/actions/workflows/ci.yml/badge.svg)](https://github.com/beraiautomation/llm-judge-drill/actions/workflows/ci.yml)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776ab)
![No API key](https://img.shields.io/badge/API%20key-not%20needed-0f9f6e)
![No dependencies](https://img.shields.io/badge/dependencies-none-6d28d9)
[![MIT](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)

<img alt="LLM Judge Drill" src="docs/hero.png" width="860">

Teams use an LLM to compare two answers and pick the better one. It's fast and cheap, so the
result often goes straight into "ship the new prompt or not". But judge models have known habits:

- **They like long answers.** A long wrong answer can beat a short right one.
- **They like whatever they read first.** Swap the two answers and the verdict can flip.
- **They don't always follow the format.** You ask for `[[A]]` and get `**Winner: Answer B**`,
  or no verdict at all.

Position bias and length bias are described in the MT-Bench paper
([Zheng et al., 2023](https://arxiv.org/abs/2306.05685)). This drill puts them in a small
support-bot release check. You fix the code, run one command, and a grader with 30 hidden
pairs tells you exactly what still fails.

## Start

You need Python 3.9 or newer. Nothing to install, no API key.

```bash
git clone https://github.com/beraiautomation/llm-judge-drill
cd llm-judge-drill
python3 -m drills start 1    # copy the drill into workspace/
python3 -m drills check 1    # grade your work
python3 -m drills hint 1     # stuck? hints come one at a time
```

On Windows, type `py` instead of `python3`. Your work lives in `workspace/`, so the original
files stay clean. `python3 -m drills reset 1 --yes` starts over.

The full task is in [exercises/01-llm-judge/README.md](exercises/01-llm-judge/README.md).
It takes about 45 minutes.

## What you fix

| Function | What's broken | What good looks like |
|---|---|---|
| `parse_verdict` | Says "A" if the letter A appears anywhere. "Answer B" has an A in it. | Reads `[[A]]`, `Verdict: B`, `**Winner: Answer A**`. Returns `None` instead of guessing. |
| `judge_pair` | Asks once, never passes the reference answer. | Passes the reference, asks in both orders, retries once on no verdict, max 4 calls. |
| `measure` | Skips every tie, so the number looks great. | Counts every row. Trusts the judge only with 20+ labels and 80%+ agreement. |

## How grading works

- **Visible tests** help you start. The grader also runs **30 hidden pairs** and **24 hidden
  replies to parse**, so tuning your code to the visible tests doesn't pass. They're "hidden"
  from your workspace, not secret: the grader is open in `drills/graders/`. Reading it first
  spoils the drill.
- The judge model is simulated, so every run gives the same result, and the grader uses its own
  copy. Editing `judge_model.py` or the visible tests fails the drill.
- The grader counts judge calls. More than 4 calls for one pair fails, because every call costs money.
- Every check is tested: `python3 -m drills selftest` proves the starter fails and the reference
  solution passes. CI also tries shortcuts, like a judge that always says tie or a `measure` that
  always trusts, and checks that they fail.

What a half fix scores (from our own runs of the hidden set):

| Fix | Agrees with humans | Picks the wrong answer |
|---|---|---|
| Starter code | 33% | 12 times |
| Both orders and retry, but no reference | 7% | 15 times |
| Reference, but one order only | 77% | never |
| Reference and both orders, but no retry | 87% | never |
| Full fix | 100% | never |

The no-reference row is the big lesson: without a reference answer, a careful judge is still
judging length, not facts.

## Use it with a coding agent as your coach

`skills/llm-judge-drill/SKILL.md` turns Claude Code (or any agent that reads skills) into a coach
that explains failed checks and gives hints in steps, without handing you the answer.

```bash
cp -r skills/llm-judge-drill ~/.claude/skills/
```

Want to see if an agent can do it alone? Run it in a separate copy and grade that folder:
`python3 -m drills check 1 --path <agent's folder>`.

## Solution

The reference solution is in `exercises/01-llm-judge/solution/`. Try first.

## More drills

This drill is also part of [applied-ai-drills](https://github.com/beraiautomation/applied-ai-drills),
a set of graded drills for structured output, RAG, tool calling, agent loops, evals and guardrails.

## License

MIT. Made by Berzaf Teklu.
