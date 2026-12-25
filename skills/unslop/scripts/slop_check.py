#!/usr/bin/env python3
"""Flag possible writing patterns, not authorship; interpret every hit in context."""
import argparse
import json
import re
import statistics
import sys
from pathlib import Path

PATTERNS = {
    "Stock well-wish": r"\b(?:I hope (?:(?:this (?:message|email)|this) finds you well|you(?:'re| are) doing well)|hope (?:this finds you well|you(?:'re| are) doing well|all is well))\b",
    "Stock reach-out": r"\b(?:I wanted to reach out|I'm reaching out|I wanted to let you know|I just wanted to)\b",
    "Stock check-in": r"\b(?:just checking in|just following up|I wanted to follow up|circle back|touch base)\b",
    "Stock patience thanks": r"\b(?:(?:thank you|thanks) for your (?:patience|understanding)|I appreciate your patience)\b|\bthanks so much for your\b",
    "Stock hesitation closer": r"\b(?:(?:please )?(?:don't|do not) hesitate to (?:reach out|contact me)|feel free to reach out)\b",
    "Stock questions closer": r"\blet me know if you have any questions\b",
    "Stock reply closer": r"\b(?:I look forward|looking forward) to hearing from you\b",
    "Stock message filler": r"\b(?:at your earliest convenience|I apologize for any inconvenience|sorry for the inconvenience|happy to jump on a call|hop on a quick call)\b",
    "Chatbot offer": r"\b(?:as an AI language model|here(?:'s| is) a draft you can use|certainly!\s*here is your revised message|would you like me to make it shorter|I hope this helps|I can rewrite this for you)\b",
    "Draft placeholder": r"\[(?:your|insert|name|date|company|link)\b[^\]]*\]|\{\{[^}]+\}\}",
    "Canned significance": r"\b(?:a testament to|plays a (?:pivotal|crucial) role in)\b",
    "Vague authority": r"\b(?:experts say|experts believe|studies show)\b",
    "Staged contrast": r"\b(?:(?:it(?:'s| is) not|this isn't) (?:just )?[^.!?;—\n]{1,80}(?:,|;|—)\s*it(?:'s| is)|(?:isn['’]t|is not) about [^.!?\n]{1,80}[.!?]\s*it(?:'s| is) about|not just [^.!?\n]{1,80}\bbut\b|not only [^.!?\n]{1,80}\bbut also\b)\b",
    "Empty emphasis": r"\bit(?:'s| is) important to note that\b",
    "Shallow participle": r",\s*(?:highlighting|underscoring|emphasizing|showcasing|reflecting|ensuring|fostering)\b",
    "Copula avoidance": r"\b(?:serves as|stands as|boasts)\b",
    "Signposting and filler": r"\b(?:it(?:'s| is) worth noting|here(?:'s| is) the thing|let(?:'s| us) dive in|the good news is|in today['’]s [\w -]{1,30} world|when it comes to)\b",
    "Generic closer": r"\b(?:in conclusion|ultimately|your future self will thank you|the bottom line)\b,?",
    "Whether contrast": r"\bwhether you(?:'re| are) [^.!?\n]{1,60} or [^.!?\n]{1,60}",
    "Rhetorical question": r"\b(?:the result|the takeaway|the catch|the problem)\?\s+\S",
}
COMPILED = {name: re.compile(pattern, re.IGNORECASE) for name, pattern in PATTERNS.items()}
WORD = re.compile(r"\b[\w]+(?:['’][\w]+)*\b", re.UNICODE)
# Oxford-comma lists with short elements. Context filters reduce partial matches.
TRIAD = re.compile(r"\b(?:[\w'-]+(?:[ \t]+[\w'-]+){0,2},[ \t]+[\w'-]+(?:[ \t]+[\w'-]+){0,2},[ \t]+(?:and|or)[ \t]+[\w'-]+(?:[ \t]+[\w'-]+){0,2}|[\w'-]+,[ \t]+[\w'-]+[ \t]+(?:and|or)[ \t]+[\w'-]+)\b", re.I)

# A lone greeting line does not use up the opening paragraph.
TITLE = r"(?:dr|mr|mrs|ms|mx|prof)\."
GREETING = re.compile(
    rf"(?:(?:hi|hello|hey|dear|good[ \t]+(?:morning|afternoon|evening))"
    rf"(?:[ \t]+(?:{TITLE}|(?-i:[A-Z])\.|[\w'&-]+)){{0,4}}[ \t]*[,!:]?"
    rf"|(?:{TITLE}[ \t]+)?[\w'&-]+(?:[ \t]+[\w'&-]+){{0,2}},)",
    re.I,
)


def opening_end(text):
    """End offset of the first body paragraph, after any subject and greeting lines."""
    end, in_body = 0, False
    for line in re.finditer(r"(?m)^.*$", text):
        content = line.group().strip()
        if not content:
            if in_body:
                break
            continue
        end = line.end()
        if not (content.lower().startswith("subject:") or GREETING.fullmatch(content)):
            in_body = True
    return end


def triad_candidates(text):
    for m in TRIAD.finditer(text):
        # A preceding comma within the same clause is often a fourth item.
        prefix = text[max(0, m.start()-80):m.start()]
        clause = re.split(r'[.!?;:\n—]', prefix)[-1]
        if ',' in clause:
            continue
        yield m

# Word selection adapted and expanded from Wikipedia contributors, Signs of AI writing:
# https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
# Adapted word list: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/
VOCAB = re.compile(r"\b(?:additionally|boasts|bolstered|crucial|delves?|emphasizing|enduring|garner|intricate|intricacies|interplay|meticulously|pivotal|underscores?|tapestry|testament|vibrant|align with|enhances?|fostering|highlighting|showcas(?:e|es|ing)|dependable|echoed|foster|leverage|multifaceted|prioritize|quietly|universally|seamless|robust|landscapes)\b", re.I)


def analyze(text):
    text = text.lstrip("\ufeff").replace("’", "'").replace("‘", "'")
    matches = []
    words = list(WORD.finditer(text))
    n = len(words)

    def add(name, start, snippet, reason=None):
        hit = {"pattern": name, "line": text.count("\n", 0, start) + 1,
               "snippet": snippet.strip(), "offset": start}
        if reason:
            hit['reason'] = reason
        matches.append(hit)

    opening = opening_end(text)
    for name, pattern in COMPILED.items():
        for m in pattern.finditer(text):
            # Later in a message, a well-wish can be a genuine reconnect line.
            if name == "Stock well-wish" and m.start() >= opening:
                continue
            add(name, m.start(), m.group())

    # A subject line is not body punctuation. Treat each paired dash as one use.
    dash_uses = []
    for line in re.finditer(r"(?m)^.*$", text):
        body = line.group()
        if re.match(r"^\s*subject:", body, re.I):
            continue
        dashes = list(re.finditer('—', body))
        i = 0
        while i < len(dashes):
            dash_uses.append(line.start() + dashes[i].start())
            if i + 1 < len(dashes):
                between = body[dashes[i].end():dashes[i + 1].start()]
                if len(between) <= 100 and not re.search(r'[.!?]', between):
                    i += 1
            i += 1

    email = bool(re.search(r"(?im)^subject:|^(?:hi|hello|dear) [^,\n]{1,40},\s*$", text))
    bold = re.compile(r"(?m)^[ \t]*(?:[-*+][ \t]+)?\*\*(?P<label>[^*\n]{1,80})\*\*[ \t]*(?P<body>[^\n]*)")
    for m in bold.finditer(text):
        label = m.group('label').strip(' :').lower()
        body = m.group('body').strip().lower()
        if (m.group('label').rstrip().endswith(':') or not body) and (n < 120 or email or (body and body.startswith(label))):
            add('Bold lead-in', m.start(), m.group(), 'short message or email or repeated label')

    # Non-overlapping 300-word windows make allowances explicit and reproducible.
    for first in range(0, n, 300):
        start = words[first].start()
        end = words[min(first + 300, n) - 1].end()
        chunk = text[start:end]
        label = f"words {first + 1}–{min(first + 300, n)}"
        triads = list(triad_candidates(chunk))
        if len(triads) >= 3:
            add("Forced triad", start + triads[0].start(), ' | '.join(m.group() for m in triads),
                f"{len(triads)} possible lists in {label}; threshold 3; one cluster; concrete lists are fine, judge context")
        dashes = [offset for offset in dash_uses if start <= offset < end]
        for offset in dashes[2:]:
            add("Em dash overuse", offset, '—', f"{len(dashes)} uses in {label}; allowance 2; parenthetical pairs count once")
        found = list(VOCAB.finditer(chunk))
        distinct = {m.group().lower() for m in found}
        if len(distinct) >= 2:
            # One cluster, not one hit per common word.
            add("Stock vocabulary", start + found[0].start(), ', '.join(m.group() for m in found),
                f"{len(distinct)} distinct terms in {label}; threshold 2")

    if n < 120:
        formatting = list(re.finditer(r"(?m)^\s*(?:#{1,6}\s+|[-*+]\s+|\d+[.)]\s+)\S.*", text))
        if formatting:
            m = formatting[0]
            add("Short message formatting", m.start(), m.group(), f"{n} words; threshold under 120; {len(formatting)} formatted lines")
        for group, expression in (("thanks", r"\b(?:thanks|thank you)\b"), ("apologies", r"\b(?:sorry|apolog(?:y|ize|ise))\b")):
            courtesy = []
            for line in re.finditer(r"(?m)^.*$", text):
                content = line.group().strip()
                if re.fullmatch(r"(?:thanks|thank you)[,!.]?", content, re.I):
                    continue
                for m in re.finditer(expression, line.group(), re.I):
                    if group == "thanks" and re.search(r"\bno\s+$", line.group()[:m.start()], re.I):
                        continue
                    courtesy.append((line.start() + m.start(), m.group()))
            if len(courtesy) > 1:
                offset, snippet = courtesy[1]
                add("Repeated courtesy", offset, snippet, f"{len(courtesy)} {group}; threshold 2")

    parts = [s for s in re.split(r"(?<=[.!?])(?:[\"'’”)]*)\s+|\n+", text) if WORD.search(s)]
    lengths = [len(WORD.findall(s)) for s in parts]
    deviation = statistics.pstdev(lengths) if lengths else None
    if len(lengths) >= 8 and max(lengths) - min(lengths) <= 3:
        add("Uniform rhythm", 0, parts[0][:100], f"{len(lengths)} sentences, spread {max(lengths)-min(lengths)} words; threshold at least 8 sentences and spread at most 3")
    matches.sort(key=lambda m: (m['offset'], m['pattern']))
    for item in matches:
        del item['offset']
    return {"matches": matches, "total_tells": len(matches), "word_count": n,
            "tells_per_1000_words": round(len(matches) * 1000 / n, 2) if n else 0,
            "sentence_length_spread": {"min": min(lengths), "max": max(lengths), "stddev": round(deviation, 2)} if lengths else None,
            "em_dashes_per_1000_words": round(text.count("—") * 1000 / n, 2) if n else 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', help='UTF-8 file or - for stdin')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    try:
        content = sys.stdin.read() if args.file == '-' else Path(args.file).read_text(encoding='utf-8-sig')
    except (OSError, UnicodeError) as exc:
        parser.exit(2, f'Could not read input: {exc}\n')
    result = analyze(content)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print(f"Total tells: {result['total_tells']}; words: {result['word_count']}")
    print(f"Tells per 1,000 words: {result['tells_per_1000_words']:.2f}" + (' (unreliable under 150 words)' if result['word_count'] < 150 else ''))
    for name in dict.fromkeys(m['pattern'] for m in result['matches']):
        hits = [m for m in result['matches'] if m['pattern'] == name]
        print(f'{name}: {len(hits)}')
        for hit in hits:
            print(f"  line {hit['line']}: {hit['snippet']}" + (f" ({hit['reason']})" if 'reason' in hit else ''))
    spread = result['sentence_length_spread']
    print(f"Approximate sentence length spread (words): {spread['min']}–{spread['max']}; standard deviation: {spread['stddev']:.2f}" if spread else 'Approximate sentence length spread: n/a')
    print(f"Em dashes per 1,000 words: {result['em_dashes_per_1000_words']:.2f}")


if __name__ == '__main__':
    main()
