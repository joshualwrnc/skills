# Tells catalog

Last checked: 2026-12-02. Patterns are candidates for review, not proof of AI authorship. Strength describes the usefulness of the pattern in context, not a probability. Examples are invented for illustration. A by-eye pattern is not counted by the script. Script names below are exact pattern IDs; a match can be appropriate in context.

## Words

| Tell | Spot it | Before → after | Strength | Source |
|---|---|---|---|---|
| Canned significance | Grand significance with no supporting detail. Script match. | “This is a testament to teamwork.” → Cut. | Medium | Wikipedia; Humanizer |
| Vague authority | Unnamed experts or studies stand in for evidence. Script match. | “Experts say the plan works.” → Cut, or keep and flag after the text. | Medium | Wikipedia; Cursor |
| Stock vocabulary | Two or more distinct terms from the script’s narrower vocabulary within a 300-word window; common literal words are excluded. Script match. | “A robust landscape of solutions” → Cut. | Weak | Wikipedia |
| Inflated sales language | Praise substitutes for a description. By eye. | “A groundbreaking and vibrant cafe” → “A cafe” | Weak | Wikipedia |
| Vague connection | A loose association hides a known relationship. By eye. | “Mara was associated with the team” → Keep, or clarify only from known facts. | Medium | Wikipedia; Humanizer |

Stock words shift over time and ordinary uses are common. Check density and purpose rather than replacing each word.

## Sentence patterns

| Tell | Spot it | Before → after | Strength | Source |
|---|---|---|---|---|
| Staged contrast | An unneeded “it's not X, it's Y” setup. Script match. | “It's not a setback, it's a lesson.” → “It's a lesson.” | Medium | Wikipedia; Humanizer |
| Empty emphasis | A throat-clearing announcement of importance. Script match. | “It is important to note that the door locks.” → “The door locks.” | Medium | Cursor |
| Shallow participle | A trailing “-ing” clause asserts vague importance. Script match for selected words. | “The shop opened, highlighting its importance.” → “The shop opened.” | Medium | Wikipedia; Humanizer |
| Forced triad | Three or more possible three-item lists with or without an Oxford comma in a 300-word window count as one cluster. Script match; concrete lists are fine and complex lists may be missed. | “Fast, agile and nimble” → Keep the items that add a fact. | Weak | TrueStandard; Humanizer |
| Repeated openings | Several sentences begin the same way without rhetorical purpose. By eye. | “We planned. We tested. We shipped.” → “We planned, tested and shipped.” | Weak | Humanizer |
| Empty metaphor | An aphorism substitutes for the concrete point. By eye. | “The future is a canvas.” → Cut. | Weak | Humanizer |

| Tell | Spot it | Before → after | Strength | Source |
|---|---|---|---|---|
| Copula avoidance | An ornate verb replaces a simple relationship. Script match. | “The hall serves as a venue.” → “The hall is a venue.” | Weak | Wikipedia |
| Signposting and filler | A stock preface delays the point. Script match; “at the end of the day” is by eye because it can be literal. | “Here's the thing: it's late.” → “It's late.” | Weak | Humanizer; Cursor |
| Generic closer | A canned conclusion adds no detail. Script match; section summaries are a historical indicator, while individual phrases can still occur. | “Your future self will thank you.” → Cut. | Weak | Humanizer |
| Rhetorical question | A stock question immediately introduces its answer. Script match. | “The result? It broke.” → “It broke.” | Weak | Humanizer |

| Tell | Spot it | Before → after | Strength | Source |
|---|---|---|---|---|
| Whether contrast | A generic “whether you're X or Y” formula. Script match; it can appear in an introduction as well as a close. | “Whether you're new or experienced, this helps.” → “This helps.” | Weak | Wikipedia; Humanizer |

| Tell | Spot it | Before → after | Strength | Source |
|---|---|---|---|---|
| Rather-than contrast | Repeated “Y rather than X” framing with no useful contrast. By eye. | “Use tea rather than coffee.” → Keep when the distinction matters. | Weak | Wikipedia |

## Structure and formatting

| Tell | Spot it | Before → after | Strength | Source |
|---|---|---|---|---|
| Bold lead-in | A bold label in a short message or email, or a label repeating its text. Script match; context matters. | “**Timing:** The timing is Friday.” → “The timing is Friday.” | Medium | Humanizer; Cursor |
| Short message formatting | Headings or bullets in text under 120 words; real lists are fine. Script match. | “**Request:**\n- Send the file” → “Could you send the file?” | Weak | Cursor; message guidance |
| Generic conclusion | A closing section or future outlook adds no concrete information. By eye. | “The future holds many possibilities.” → Cut. | Medium | Wikipedia |
| Overlong message | Length is out of proportion to the ask and relationship. By eye. | A paragraph of preamble before a simple file request → “Could you send the file?” | Weak | message guidance |
| Summary before point | A subject-line-style summary appears before a chat's actual point. By eye. | “Update on scheduling: I can't meet Friday.” → “I can't meet Friday.” | Weak | message guidance |
| Restated ask | The same request appears twice without adding a condition. By eye. | “Send the file. Please share the file.” → “Please send the file.” | Medium | message guidance |
| Repeated courtesy | Apology or thanks appears more than once in text under 120 words. Script match. | “Sorry for the delay. Sorry again.” → “Sorry for the delay.” | Weak | message guidance |

## Message openers and closers

A courtesy can be appropriate, especially on first contact; match the relationship and context.

| Tell | Spot it | Before → after | Strength | Source |
|---|---|---|---|---|
| Stock well-wish | Formulaic well-wish delays the point. Script match. | “I hope this email finds you well. Can we meet?” → “Can we meet?” | Weak | message guidance |
| Stock reach-out | Announces the act of writing. Script match. | “I wanted to reach out about Friday.” → “About Friday.” | Weak | message guidance |
| Stock check-in | Generic check-in with no specific request. Script match. | “Just checking in.” → Cut. | Weak | message guidance |
| Stock patience thanks | Automatic thanks when no patience was needed. Script match. | “Thank you for your patience. Here's the file.” → “Here's the file.” | Weak | message guidance |
| Stock hesitation closer | Boilerplate permission to contact the sender. Script match. | “Please don't hesitate to reach out.” → Cut when redundant. | Weak | message guidance |
| Stock questions closer | Generic invitation when the thread already makes this obvious. Script match. | “Let me know if you have any questions.” → Cut when redundant. | Weak | message guidance |
| Stock reply closer | Automatic closing without a reason to expect a reply. Script match. | “Looking forward to hearing from you.” → Cut when redundant. | Weak | message guidance |

| Tell | Spot it | Before → after | Strength | Source |
|---|---|---|---|---|
| Stock message filler | Formulaic convenience, apology or call offer. Script match. | “At your earliest convenience, send it.” → “Please send it.” | Weak | message guidance |

## Chat leftovers

| Tell | Spot it | Before → after | Strength | Source |
|---|---|---|---|---|
| Chatbot offer | The assistant offers to revise the delivered text, inside the text. Script match. | “I hope this helps.” → Cut. | Strong | Wikipedia; Humanizer |
| Assistant self-reference | An assistant's explanation or knowledge disclaimer leaks into the intended message. By eye. | “As an AI, I cannot confirm this.” → Flag the uncertainty to the author. | Strong | Wikipedia; Humanizer |
| Draft placeholder | An unfilled instruction or bracket appears as if it were final copy. Script match; preserve an existing placeholder and flag it after the text. | “Hello [insert name]” → Keep the placeholder and flag it after the text. | Medium | Wikipedia |

## Rhythm

| Tell | Spot it | Before → after | Strength | Source |
|---|---|---|---|---|
| Uniform rhythm | At least eight approximate sentences and a length range of three words or less. Script match; punctuation and abbreviations affect the measurement. | “We planned it. We built it. We sent it.” → “After planning and building it, we sent it.” | Weak | Wikipedia; Humanizer |
| Em dash overuse | Each use after the second in a 300-word window. Script match; paired parenthetical dashes count once and subject lines are ignored. The raw dash rate includes all dashes. | “We tried it — it failed — we stopped.” → “We tried it, but it failed, so we stopped.” | Weak | Wikipedia; TrueStandard |

## Weak or retired tells

Habits differ between models and change between versions. Some newer models avoid em dashes so completely that uniform comma-and-period prose can itself be a sign. Older indicators such as knowledge-cutoff disclaimers, prompt refusals, abrupt cutoffs and forced synonym variation can still occur, but their absence means little.

## Not tells

Perfect grammar, formal or academic style, mixed casual and formal register, blandness, an isolated transition word, unsourced content, and correct markup are ineffective indicators by themselves. Human writers use all of them. Missing or inaccurate sources still matter for factual reliability.

## Sources and refresh

The checker’s stock vocabulary list adapts the word lists in [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) by Wikipedia contributors. We selected terms, added words and included spelling variants. The adapted list is available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Other sources keep their own licenses. Recheck them before updating the catalog.

- [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)
- [TrueStandard writing test](https://truestandard.ai/blog/best-ai-model-for-writing) and [detector](https://truestandard.ai/ai-slop-detector)
- [blader/humanizer](https://github.com/blader/humanizer) and [Cursor unslop](https://github.com/cursor/plugins/blob/main/pstack/skills/unslop/SKILL.md)
- [clean-copy](https://paste.rachel.systems/ukogokijaz.md), for cutting unnecessary copy first.
- [ddutchie /me](https://github.com/ddutchie/write-like-me/blob/98e615d34cac1a31d6ee14fcc0fb6b1a57cd4835/skills/me/SKILL.md); [Anbeeld WRITING.md](https://github.com/Anbeeld/WRITING.md/blob/0c127ca4a4e51debec5adf4816f2bf464d83438b/skills/writing/SKILL.md); [MyWords](https://github.com/kb019/mywords); [Avoid AI Writing](https://github.com/conorbronsdon/avoid-ai-writing); [Email Voice](https://github.com/analystacademy/claude-skills/blob/736213aca92c0f423f81f4aad9224db1b9d1f517/email/SKILL.md).
- Message-specific guidance and examples are editorial adaptations; the cited sources do not establish each phrase as proof of AI authorship.
