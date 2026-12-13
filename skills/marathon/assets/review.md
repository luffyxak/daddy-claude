# Review <NN>: <step outcome>

Verdict: PASS | FAIL
Round: <n>

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 1 | <criterion text> | PASS | <command, output or screenshot path> |
| 2 | <criterion text> | FAIL | `path/to/file.ts:123` does X; expected Y. Repro: <steps> |

## Beyond the contract

Problems found while probing that no criterion covers. These do not fail the chunk; the builder decides with the planner whether they become new criteria.

## For the builder

The failures in the order to fix them, each with the smallest repro.
