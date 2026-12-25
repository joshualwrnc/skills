---
name: deepen
description: Make a task deeper, not bigger. Use before substantial work (a project, a multi-step build, research, design, analysis, or writing others will use), or when the user says "deepen", "go deeper", "deeper version", "what would a pro do", or asks to deepen or rewrite a prompt. Names what a top professional would do, the rawest source material, the specific methods and tools, and the outside evidence that would prove the result right, then folds that into the plan or the rewritten prompt. Not for quick fixes or single-step asks.
license: MIT
---

# Deepen

A deeper version of a task changes how the work is done, not how much of it gets done. It starts
from better material, uses sharper methods, and is proven by something other than the agent or the
user saying so.

## The four questions

Answer each one for this specific task. Generic answers ("follow best practices", "test it") don't
count.

1. **Pro move.** Name the field first (performance marketer, data engineer, documentary editor),
   then what a top professional in it would do here that the user didn't ask for.
2. **Raw material.** The rawest source they would start from instead of something already
   digested: source code over docs, logs over dashboards, ad-level exports over platform
   summaries, primary studies over articles, original footage over cuts, customers' own words
   over a persona. Say where it is and whether you can reach it.
3. **Methods and tools.** The specific techniques and tools, by name rather than category. Prefer
   ones already available here, and say when one isn't.
4. **Outside proof.** What, other than you or the user, would show the result is right: a test
   that fails before and passes after, real or holdout data, a primary source, a benchmark, a
   reviewer's checklist, how real users behave. This becomes the acceptance check.

## Before doing the work

1. Answer the four questions. Look at the raw material only as much as you need to answer them; do
   not start the work yet.
2. Show the user four short lines, so they can redirect:

   ```
   Pro move: ...
   Start from: ...
   Using: ...
   Proof: ...
   ```

3. Fold the answers into the plan and carry on. Stop and ask only if the answers change the cost or
   scope materially. If the job will run for hours or days, cross context compactions, or track
   background runs, also keep the four answers, progress and run status in a notes file that outlasts
   the conversation (reuse an existing project record first).
4. When you finish, report the outside-proof result: what was checked and what it showed.

## Deepening a prompt

When the user shares a prompt or task description and asks to deepen it, answer the four
questions, then rewrite the prompt to ask for exactly that. The rewrite keeps the original goal and
scope, names the raw material to start from and the methods to use, and states the outside proof as
the acceptance criterion. Give it in a fenced block, ready to paste.

## Guardrails

- **Deeper, not bigger.** If a pro move would add scope, offer it in one line instead of doing it,
  unless the result is wrong without it.
- **Unreachable material.** If the rawest source needs access, a sign-in, or money, say so and use
  the best source you can reach, labelled as second-best.
- **Proof must be outside.** "I reviewed it" and "the user will check" are not outside proof.
- **Small tasks.** For a quick fix or single-step ask, say no depth check is needed and just do it.
