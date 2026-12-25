# skills

Agent Skills, one folder each.

| Skill | What it does | License |
|---|---|---|
| [clear-voice](skills/clear-voice/README.md) | Switches an agent to a direct, friendly, precise writing style, when you ask for it by name. | [CC BY 4.0](skills/clear-voice/LICENSE) content, [MIT](skills/clear-voice/LICENSE-CODE) code, [attribution](skills/clear-voice/NOTICE.md) |
| [deepen](skills/deepen/README.md) | Makes a task deeper, not bigger: expert move, raw material, methods, and outside proof. | [MIT](skills/deepen/LICENSE) |
| [delegate](skills/claude-delegate/README.md) (folder `claude-delegate`) | Plans a task, hands subtasks to cheaper sub-agent models, and reviews the results. Needs Claude Code or the Agent SDK. | [MIT](skills/claude-delegate/LICENSE) |
| [need-to-know](skills/need-to-know/README.md) | Keeps replies short, plain, and answer first, with labelled lines for what you must know or do. Also works as a copy-paste snippet. | [MIT](skills/need-to-know/LICENSE) |
| [unslop](skills/unslop/README.md) | Drafts, fixes, or checks messages so they read naturally, with a small phrase checker. | [MIT](skills/unslop/LICENSE) original work, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) vocabulary list |

## Install

With the [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add joshualwrnc/skills                      # pick from all skills
npx skills add joshualwrnc/skills --skill clear-voice  # just one
npx skills add joshualwrnc/skills --skill deepen
npx skills add joshualwrnc/skills --skill delegate
npx skills add joshualwrnc/skills --skill need-to-know
npx skills add joshualwrnc/skills --skill unslop
```

Or without it:

- **Copy the files** into your agent's skills directory (for Claude Code, `~/.claude/skills/`): the whole `skills/clear-voice/` folder as `clear-voice/`, `skills/need-to-know/` as `need-to-know/`, `skills/deepen/` as `deepen/`, `skills/unslop/` as `unslop/`, or `skills/claude-delegate/SKILL.md` as `delegate/SKILL.md`.
- **Upload a bundle** in claude.ai's skill settings: [clear-voice.skill](skills/clear-voice/dist/clear-voice.skill), [deepen.skill](skills/deepen/dist/deepen.skill), [delegate.skill](skills/claude-delegate/dist/delegate.skill), [need-to-know.skill](skills/need-to-know/dist/need-to-know.skill), or [unslop.skill](skills/unslop/dist/unslop.skill). `delegate` can be uploaded to claude.ai but only works where sub-agents exist.

## Tests

Python 3.10 or later, standard library only. From the repository root:

```bash
# clear-voice
python3 -m unittest discover -s skills/clear-voice/tests -v
python3 skills/clear-voice/tests/validate_repo.py

# delegate
python3 -m unittest discover -s skills/claude-delegate/tests -v
python3 skills/claude-delegate/scripts/validate_skill.py
python3 skills/claude-delegate/scripts/validate_skill.py --for-upload
python3 skills/claude-delegate/scripts/package_skill.py   # rebuilds dist/delegate.skill

# need-to-know
python3 -m unittest discover -s skills/need-to-know/tests -v
python3 skills/need-to-know/tests/validate_repo.py          # add --build to rebuild dist/need-to-know.skill

# deepen and unslop
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s skills/unslop/tests -v
python3 tests/test_packages.py --build                      # rebuilds both .skill files
```

## Licensing

There is no single repository-wide license. Each skill carries its own inside its folder:

- **clear-voice:** content under [CC BY 4.0](skills/clear-voice/LICENSE), code under [MIT](skills/clear-voice/LICENSE-CODE). It is adapted from the Google Developer Documentation Style Guide; see [NOTICE.md](skills/clear-voice/NOTICE.md). Not endorsed by Google.
- **claude-delegate:** [MIT](skills/claude-delegate/LICENSE).
- **need-to-know:** [MIT](skills/need-to-know/LICENSE).
- **deepen:** [MIT](skills/deepen/LICENSE).
- **unslop:** [MIT](skills/unslop/LICENSE) for original material. The [adapted vocabulary list](skills/unslop/references/tells.md#sources-and-refresh) uses [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
