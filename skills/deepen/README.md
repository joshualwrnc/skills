# Deepen

`deepen` makes a task deeper, not bigger. Before substantial work, the agent says what a top professional would do, which raw material to start from, which methods to use, and what outside evidence would prove the result right.

## Use it

```text
Deepen this: "Find out why our signup page converts badly."
```

The agent answers in four lines before doing the work, along these lines:

```text
Pro move: split the drop-off by device and traffic source before judging the design.
Start from: the raw signup events and server error logs, not the dashboard summary.
Using: a step-by-step funnel query, session recordings of failed signups.
Proof: the leak shows up in the event data, and an A/B test of the fix moves it.
```

It also rewrites a prompt when you ask it to. Quick fixes and single-step asks are left alone.

## Install

- **Skills CLI:** `npx skills add joshualwrnc/skills --skill deepen`
- **Manual copy:** copy `skills/deepen/` to `~/.claude/skills/deepen/`, or to your agent's skills directory.
- **claude.ai:** upload [dist/deepen.skill](dist/deepen.skill) in skill settings.

## Maintaining

After changing `SKILL.md` or `LICENSE`, rebuild and test from the repository root (Python 3.10 or later):

```bash
python3 tests/test_packages.py --build
python3 -m unittest discover -s tests -v
```

## License

[MIT](LICENSE).
