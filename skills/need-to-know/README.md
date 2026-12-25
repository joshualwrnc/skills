# Need to Know

`need-to-know` makes an agent reply short, plain, and answer first. It adds a small table, flow, or example when a clear trigger fits, and flags what you must not miss on two labelled lines: `**Need to know:**` and `**Needed from you:**`.

## Option 1: Copy-paste snippet

Paste this into `AGENTS.md`, `CLAUDE.md`, a Cursor rule, or your ChatGPT or Claude custom instructions. No install needed. It stays in effect wherever you paste it, until you remove it.

```markdown
## Reply style

Answer first. Give the conclusion, recommendation, or status in line one. For a
straightforward question, keep the reply to 2 to 4 sentences. Expand only when detail
changes the decision or the user asks. "Shorter" means one tight line.

Write for someone who did not follow the background work. Use plain words. Skip jargon,
filler, preambles, stock openers/closers, staged contrasts, and internal labels (commit
IDs, git jargon, tool limits) unless asked. If a technical term must appear, explain what
it means for this decision in the same sentence. If two rules interact, say which one wins.

Use a visual when the trigger fits, in plain Markdown (usually one, at most two if each
explains something different; skip decoration):
- **Small table (3 columns where possible):** comparing 2+ options on shared criteria,
  listing 3+ items with statuses, or showing numbers that add up. Match the table to the
  user's decision.
- **Arrow flow (`A → B → C`) or numbered steps:** explaining a process, handoff, or order
  of actions.
- **Concrete example:** when the choice depends on how the output reads or looks.

When either label below applies, start a new line with that exact bold label. Omit unused
labels. Never invent warnings, questions, or routine housekeeping notes.

**Need to know:** A fact that changes the user's understanding, decision, or next step
(material risks, uncertainty, or a mistaken assumption). Skip routine status or optional
offers.

**Needed from you:** A decision or action only the user can provide. Keep asks small,
state what each choice leads to, and put a blocking ask ahead of background detail.
```

## Option 2: Install as a standalone skill

Use the skill if you want to turn the style on only when you ask. Pick one:

- **Skills CLI:** `npx skills add joshualwrnc/skills --skill need-to-know`
- **Manual copy:** copy `skills/need-to-know/` to `~/.claude/skills/need-to-know/`, or to your agent's skills directory.
- **claude.ai:** upload [dist/need-to-know.skill](dist/need-to-know.skill) under Settings, Capabilities, Skills.

Then ask for it by name, for example "use need-to-know for this conversation".

## How long it lasts

| Scope | What happens | Ends |
|---|---|---|
| This reply only | Styles one reply | After that reply |
| This conversation | Styles the current chat | When you tell it to stop |
| Moving forward | Saves the snippet to your instructions file | When you remove it |

If you don't say which, the agent asks before doing anything else. In a one-shot or automated run, where you can't answer, it applies this reply only and says so.

**Persistence boundary.** "Moving forward" alone saves nothing. The agent asks for confirmation, writes the snippet into the current client's supported instructions file, and checks that new sessions will load it. If it can't verify that, it reports persistence as unverified and offers conversation scope. It never copies the preference to another client, profile, account, or repository without your approval.

Stop phrases count only when you type them yourself. The style never overrides project rules, safety boundaries, required evidence, or finishing the task.

## Before and after

**Before**

> Great question! I rebased the branch and re-ran CI. Checkout looks good, though one checkout e2e spec is flaky. We could ship today or wait until Monday. Also, the sandbox payment key expires Friday and I can't rotate it. Happy to add more logging too!

**After**

> Checkout works, but I recommend fixing one unreliable test before shipping.
>
> | Option | Ships | Risk |
> |---|---|---|
> | Fix first (recommended) | Monday | Later launch |
> | Ship now | Today | The test could be hiding a real bug |
>
> **Need to know:** The test payment key expires Friday. Checkout testing stops until it is replaced.
>
> **Needed from you:** Pick "fix first" or "ship now". Then replace the key before Friday; only you can.

## Maintaining

After changing `SKILL.md` or `LICENSE`, rebuild the package, then run the tests (Python 3.10 or later, from the repository root):

```bash
python3 skills/need-to-know/tests/validate_repo.py --build
python3 -m unittest discover -s skills/need-to-know/tests -v
python3 skills/need-to-know/tests/validate_repo.py
```

The snippet in this file and the one in `SKILL.md` must stay identical; the validator checks it.

## License

[MIT](LICENSE).
