# Credits

Every skill, script, agent, hook and test in this repository was written for daddy-claude. No files were copied from other projects. The design learned from public work by others, listed here with thanks.

| Project | License | What it taught us |
|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) | Apache-2.0 (example skills) | The SKILL.md layout, progressive loading, and how much a good description matters. The document skills in that repo are source-available and were not used. |
| [Agent Skills format](https://agentskills.io) | Open specification | Frontmatter fields, naming rules and folder conventions that `validate.py` checks. |
| [Harness design for long-running apps](https://www.anthropic.com/research/harness-design-long-running-apps) (Anthropic) | Article | Separate planner, builder and evaluator roles; contracts agreed before building; file-based handoffs; skeptical evaluation with hard thresholds. These shaped the `marathon` and `ui-critic` skills. |
| [anthropics/defending-code-reference-harness](https://github.com/anthropics/defending-code-reference-harness) | Apache-2.0 | Threat model first, partitioned search, verification separate from discovery, severity from preconditions, variant hunting. These shaped the `security` skill. |
| [deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) | MIT | Rules with stable IDs, each tied to a check. This shaped Luffy's L1 to L14. |
| [RinDig/icm-architect](https://github.com/RinDig/icm-architect) | MIT | Treating folder structure and per-stage checks as part of the architecture. |
| [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) | CC BY-NC-ND 4.0 | A survey of what the community builds. Used only for reading; nothing from it is included. |
| [everything-claude-code](https://github.com/worldflowai/everything-claude-code) | MIT (per its README) | A broad catalog of agents, hooks and commands, useful for seeing which ideas recur. |
| [Grok agent skills docs](https://docs.grok.com/build/agents-window/skills) | Documentation | Confirmation that the same skill folder format is read by more than one agent. |

If you maintain one of these projects and think the credit is wrong or incomplete, please open an issue.
