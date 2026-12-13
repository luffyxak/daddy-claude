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
| [cursor/plugins](https://github.com/cursor/plugins) (pstack, by Lauren Tan) | MIT | Asking before building (`grill-me`), a prose checklist for AI tells (`unslop`), proving the one safety fact of a change (`blast-radius`), several attempts graded on a rubric (`arena`), proof-only adversarial review (`challenge`), learning from a session (`reflect`), making mistakes impossible instead of documented (`correct`), deepening a request (`sharpen`), how, why and teach (`explain`), and one-line principles (`luffy/references/principles.md`). All rewritten in our own words. |
| [cursor/plugins](https://github.com/cursor/plugins) (Cursor team kits) | MIT | A stop hook that repeats a prompt until a promise (`loop`), looping on CI one failure at a time (`ci-fix`), a work recap from git (`recall`), agent and CLI readiness checks (`agent-ready`), mining sessions for lasting lessons (`reflect`), verification verdicts and a baseline (`verify`), and decision logs for long runs (`marathon`). |
| [Grok agent skills docs](https://docs.grok.com/build/agents-window/skills) | Documentation | Confirmation that the same skill folder format is read by more than one agent. |

## Artwork

The title animation (`assets/hero.webp`, `assets/hero.png`), the icon (`assets/icon.png`, `assets/icon-256.png`) and the social preview (`assets/social-preview.jpg`) come from fan art that the repository owner supplied. They are not original to this project and are not covered by the MIT license; their rights stay with their owners. The frames were upscaled four times with the Real-ESRGAN anime model ([xinntao/Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN), BSD-3-Clause). The tagline, gears and divider graphics were drawn for this project.

If you maintain one of these projects and think the credit is wrong or incomplete, please open an issue.
