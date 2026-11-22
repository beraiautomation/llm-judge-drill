# Changelog

## 0.1.0

- First release: one drill, **An LLM judge you can trust**.
- Fix `parse_verdict`, `judge_pair` and `measure` so a simulated judge model with position bias,
  length bias and messy output gives verdicts you can trust.
- Hidden grader with 30 pairs and 24 replies to parse, a call limit, cheat checks in CI, and a
  selftest that proves the starter fails and the solution passes.
