# Unslop

`unslop` helps an agent draft, fix or check messages so they read clearly and naturally, without stock AI phrasing. It keeps your facts as they are. It is for readability, not for beating AI detectors, and it cannot tell who wrote a text.

## Use it

```text
Unslop this: "I hope this message finds you well. I wanted to reach out to ask if you could send the file."
```

A likely result:

```text
Could you send the file?
```

| You say | It does |
|---|---|
| "Draft a Slack reply saying I can send the draft Tuesday" | Writes one message, ready to paste |
| "Unslop this: …" | Rewrites only if the text needs it |
| "Does this sound like AI? …" | Lists the patterns it sees and changes nothing |

## Install

- **Skills CLI:** `npx skills add joshualwrnc/skills --skill unslop`
- **Manual copy:** copy `skills/unslop/` to `~/.claude/skills/unslop/`, or to your agent's skills directory.
- **claude.ai:** upload [dist/unslop.skill](dist/unslop.skill) in skill settings.

## Checker script

The skill includes a small phrase matcher that needs Python 3.10 or later and no packages. Without a shell, the agent checks by eye. From the repository root:

```bash
echo "Just checking in." | python3 skills/unslop/scripts/slop_check.py -
python3 skills/unslop/scripts/slop_check.py draft.txt --json
```

A match is a prompt to look again, not a verdict. The [tells catalog](references/tells.md) explains each pattern.

## Maintaining

After changing a packaged file, rebuild and test from the repository root:

```bash
python3 tests/test_packages.py --build
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s skills/unslop/tests -v
```

## License and credits

[MIT](LICENSE) covers the original code and instructions. The checker’s stock vocabulary list adapts the word lists in [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) by Wikipedia contributors. We selected terms, added words and included spelling variants. The adapted list is available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The [catalog](references/tells.md#sources-and-refresh) lists the other sources.
