#!/usr/bin/env python3
"""ste_check: a small heuristic linter for AI tells and STE-style (ASD-STE100-inspired) English.

Part of the prose skill. It finds places to look at.
It does not prove compliance with ASD-STE100 and it is not an AI detector.
No dependencies. Python 3.8+.

Usage:
    python ste_check.py FILE [FILE ...]
    python ste_check.py --terse FILE
    python ste_check.py --strict FILE
    cat draft.txt | python ste_check.py -
    python ste_check.py --json FILE

Exit code: 0 if no findings, 1 if findings, 2 on usage error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict

# --- Word lists (short, paraphrased working lists; not the ASD dictionary) ---

SWAPS = {
    "utilize": "use", "utilise": "use", "leverage": "use", "employ": "use",
    "perform": "do", "conduct": "do", "accomplish": "do", "facilitate": "help, let",
    "ensure": "make sure", "verify": "make sure", "commence": "start",
    "initiate": "start", "terminate": "stop", "eliminate": "remove",
    "modify": "change", "indicate": "show", "demonstrate": "show",
    "obtain": "get", "acquire": "get", "provide": "give", "assist": "help",
    "attempt": "try", "retain": "keep", "observe": "monitor, see",
    "locate": "find", "determine": "find", "subsequently": "then",
    "however": "but", "therefore": "thus, as a result", "hence": "thus",
    "furthermore": "also", "moreover": "also", "additionally": "also",
    "whereas": "but", "via": "through", "whether": "if",
    "numerous": "many", "adequate": "sufficient", "identical": "same",
    "simultaneously": "at the same time", "prior to": "before",
    "due to": "because of", "in order to": "to", "in the event that": "if",
    "it is important to note": "(delete)", "it's important to note": "(delete)",
    "it should be noted": "(delete)",
    "delve": "examine", "robust": "strong, reliable", "seamless": "(delete)",
    "seamlessly": "(delete)", "comprehensive": "full", "crucial": "important",
    "pivotal": "important", "landscape": "field, area", "realm": "field, area",
    "showcase": "show", "streamline": "simplify", "empower": "let, help",
    "harness": "use", "foster": "help", "underscore": "show",
    "game-changer": "(delete)", "tapestry": "(delete)", "testament": "(delete) or say what it shows",
    "elevate": "improve", "unlock": "let, give", "intricate": "complex", "intricacies": "details",
    "meticulous": "careful", "meticulously": "carefully",
    "vibrant": "(delete)", "enhance": "improve", "groundbreaking": "(fact or delete)",
    "cutting-edge": "(fact or delete)", "world-class": "(fact or delete)", "best-in-class": "(fact or delete)",
    "renowned": "(fact or delete)", "stunning": "(delete)", "breathtaking": "(delete)",
    "serves as": "is", "stands as": "is", "functions as": "is", "operates as": "is",
    "boasts": "has", "refers to": "means, names",
    "actually": "(delete)",
    "align with": "match, fit", "bolstered": "strengthened, supported", "deep dive": "review, look",
    "enduring": "lasting", "garner": "get, draw", "interplay": "interaction",
    "quietly": "(delete)", "valuable": "useful", "vital": "important, necessary",
    "the fact that": "(delete)", "in terms of": "(rephrase)",
    "with respect to": "about", "with regard to": "about",
    "in the process of": "(delete)", "is able to": "can", "are able to": "can",
    "at this point in time": "now",
}

TERSE_ONLY_SWAPS = {
    "very": "(delete or give a number)",
    "really": "(delete)",
    "quite": "(delete)",
    "basically": "(delete)",
    "essentially": "(delete)",
    "significantly": "(give a number)",
}

STRICT_ONLY_SWAPS = {
    "need": "necessary (adj)", "since": "because",
    "both": "the two", "further": "more", "additional": "more",
    "acceptable": "permitted", "main": "primary", "portion": "part",
    "required": "necessary", "insert": "put", "rotate": "turn",
    "avoid": "prevent", "follow": "obey", "inspect": "examine",
    "e.g.": "for example", "i.e.": "that is", "etc.": "and other",
}

STRICT_MODAL_ADVICE = {
    "may": "preserve permission or uncertainty; do not replace with ability or certainty",
    "might": "preserve uncertainty; do not turn a possibility into a fact",
    "could": "preserve ability, permission, uncertainty, and conditions as intended",
    "should": "preserve advice or expectation; do not turn it into an obligation",
    "shall": "preserve the intended obligation or future meaning; review context before changing",
    "would": "preserve conditions, uncertainty, and past or hypothetical meaning; do not promise an outcome",
}

TELLS = [
    (r"\b(?:it'?s|it is|this is|that'?s|is)\s+not\s+(?:just|only|merely|simply|about)\b", "not-x-but-y", "'not just X, but Y' framing: state the point"),
    (r"\bnot\s+(?:just|only|merely)\b[^.]{0,80}\bbut\b", "not-x-but-y", "'not just X but Y' framing: state the point"),
    (r"\bisn'?t\s+(?:just\s+)?about\b", "not-x-but-y", "'this isn't about X' framing: state the point"),
    (r"^(?:great question|certainly|of course|sure|absolutely)[!,.]", "chatbot", "chatbot opener: delete"),
    (r"\bi hope this helps\b|\blet me know if\b|\bwould you like me to\b|\bfeel free to\b|\bhappy to help\b", "chatbot", "chatbot closer: delete"),
    (r"\blet'?s (?:dive|delve|break (?:this|it) down|explore|unpack)\b|\bhere'?s the thing\b|\bwithout further ado\b", "run-up", "run-up before the point: start with the point"),
    (r"\bat its core\b|\bthe real question is\b|\bfundamentally\b|\bat the end of the day\b", "fake-depth", "fake depth: say the plain claim"),
    (r"\blet that sink in\b|\band that changes everything\b|\bthat'?s the real (?:win|story)\b|\bread that again\b", "closer", "dramatic closer: delete"),
    (r"\bdon'?t get me wrong\b|\bto be clear\b|\bone might be tempted\b", "strawman", "arguing with nobody: remove"),
    (r"\bas of my (?:last|latest) (?:update|training)\b|\bbased on (?:the )?available information\b", "knowledge-hedge", "knowledge-limit hedge: delete"),
    (r"\bin this (?:guide|article|section|post),? (?:we|i)(?:'ll| will)\b", "meta", "writing about the text: give the content"),
    (r"\b(?:could|may|might) (?:potentially|possibly|arguably)\b", "stacked-hedge", "stacked hedge: keep one hedge"),
    (r"\b(?:experts|studies|many people|observers) (?:say|agree|show|believe|suggest)\b", "vague-authority", "vague authority: name the source or delete"),
    (r",\s+(?:highlighting|underscoring|emphasizing|ensuring|reflecting|showcasing|fostering|cultivating|contributing to)\b", "ing-rider", "shallow '-ing' rider: delete or make it a sentence"),
    (r"\b(?:plays|play|played) a (?:pivotal|crucial|key|vital) role\b|\bmarks? a (?:significant|major) milestone\b|\bthe future looks bright\b", "inflation", "inflated significance: say what happened"),
    (r"\b(?:is|are|was|were) associated with\b|\b(?:in connection with|linked to|tied to)\b", "vague-association", "vague connection: name the relation (founded, caused, part of)"),
    (r"\b(?:is|are|was|were|be)(?:\s+\w+ly)?\s+(?:high-quality|well-known|well-documented|long-term|real-time|well-tested|client-facing)\b", "hyphen-pair", "drop the hyphen after the noun ('is well documented')"),
    (r"^(?:that'?s|this is) (?:the real|why it|what) ", "closer", "possible one-line closer: cut it if it repeats the point"),
    (r"\brather than (?:simply|merely|just)\b", "not-x-but-y", "reversed 'rather than simply X' framing: state what it does"),
    (r"\bno [^.,;]{1,30},\s*no [^.,;]{1,30},\s*just\b", "not-x-but-y", "'no X, no Y, just Z' framing: state the point"),
    (r"\bshould be (?:treated|presented|viewed) as\b[^.]{0,80}\brather than\b", "source-disclaimer", "corrective framing: state what the source shows directly"),
    (r"\bdoes not by itself establish\b|\bin the (?:provided|available) (?:sources|search results)\b|\bshould not be confused with\b", "source-disclaimer", "meta-disclaimer about sources: state the verified fact or omission directly"),
    (r"\b(?:records|databases|listings|filings|materials|docs) identify\b[^.]{0,50}\bas\b", "source-filler", "source-existence filler: state the fact directly"),
    (r"\b(?:has|have) shaped (?:conversations|discussions|debates?) about\b|\bforms part of the wider\b|\bdistinction (?:matters|is important) because\b", "inflation", "inflated significance: state the concrete effect"),
    (r"\bmaintains an? (?:active|strong) (?:digital|online|social media) presence\b", "inflation", "boilerplate online-presence claim: cut or name the actual channel"),
    (r"\band that'?s okay\b|\bno shame in\b|\byou'?re not alone\b|\bit'?s completely normal\b", "reassurance", "reassurance kicker: delete and stop on the point"),
    (r"(?:^|[.!?]\s+)(?:interestingly|importantly|crucially|notably|remarkably),\s", "opener-tic", "adverb opener: drop it and start with the substance"),
    (r"\b(?:when it comes to|in a world where|moving forward|circle back|double down|take a step back|on the same page|make no mistake|it turns out|let me be clear|lean into)\b", "cliche", "blog/marketing cliche: replace with the plain claim"),
    (r"\b(?:refined|enhanced|enriched|streamlined|revised|improved)\b[^.]{0,60}\b(?:clarity|flow|readability|neutral tone|encyclopedic tone|compliance)\b", "edit-assurance", "canned edit-summary assurance: state the concrete edit"),
    (r"\bensured (?:that )?[^.]{0,40}\b(?:adheres? to|complies? with)\b", "edit-assurance", "canned compliance assurance: state the concrete edit"),
    (r"\b(?:while (?:preserving|retaining)|retained|avoided breaking)\b[^.]{0,40}\b(?:existing|original|changes|flags|behavior|structure|formatting)\b", "unchanged-note", "stating what was not changed: cut unless a reviewer asked"),
    (r"\b(?:carefully reviewed|apolog(?:i[sz]e|ies) for any inconvenience|please point out (?:any )?specific issues)\b", "clerk-tone", "clerk/support comment tone: answer the technical point directly"),
    (r"(?:^|[.!?]\s+)(?:in summary|in conclusion|overall|to sum up),\s", "section-wrapup", "section wrap-up opener: delete the opener or the redundant recap"),
    (r"\[(?:insert|add|your) [^\]]{2,40}\](?!\[)|\b20\d{2}-xx-xx\b", "placeholder", "unfilled template placeholder: supply the real value or delete"),
]

RAW_TELLS = [
    (r"[?&]utm_source=(?:chatgpt(?:\.com)?|openai|claude(?:[._]ai)?|perplexity)\b", "tracking-url", "LLM referral tracking parameter in URL: strip utm_source"),
]

PHRASAL = [
    "set up", "find out", "look into", "look at", "fill in", "fill out",
    "turn on", "turn off", "switch on", "switch off", "go through",
    "point out", "put together", "take out", "come up with", "give up",
    "carry out", "figure out", "check out", "back up", "shut down",
]

ING_NOUN_OK = {
    "during", "following", "opening", "remaining", "according", "something",
    "nothing", "anything", "everything", "thing", "things", "string", "strings",
    "bring", "ring", "spring", "king", "wing", "sing", "single", "logging",
    "caching", "routing", "testing", "debugging", "networking", "staging",
    "setting", "settings", "mapping", "warning", "warnings", "building",
    "meaning", "morning", "evening", "ceiling", "padding", "spacing",
    "rendering", "hosting", "tooling", "training", "pricing", "billing",
    "encoding", "streaming", "scheduling", "parsing", "linting", "formatting",
    "being", "missing", "existing", "incoming", "outgoing", "pending", "blocking",
}

NOT_PARTICIPLE = {
    "different", "present", "absent", "current", "recent", "frequent", "silent",
    "independent", "efficient", "sufficient", "apparent", "consistent", "important",
    "relevant", "urgent", "evident", "excellent", "competent", "dependent", "transparent",
    "open", "even", "often", "golden", "hidden", "sudden", "wooden", "own", "down",
    "shown", "known", "unknown", "brown", "grown", "drawn", "built", "content",
    "intent", "event", "agent", "client", "point", "front", "want", "difficult",
}

AUX = r"(?:am|is|are|was|were|be|been|being)"
PASSIVE_RE = re.compile(rf"\b{AUX}\s+(?:\w+ly\s+)?(\w+(?:ed|en|wn|lt|nt|pt|ung|ade|one|ept|ought))\b", re.I)
PERFECT_RE = re.compile(r"\b(?:has|have|had)\s+(?:not\s+)?(?:been|\w+ed|\w+en|done|made|gone|seen|run|set|put)\b", re.I)
PROGRESSIVE_RE = re.compile(rf"\b{AUX}\s+(?:not\s+)?(\w+ing)\b", re.I)
MODAL_PASSIVE_RE = re.compile(r"\b(?:can|could|may|might|must|should|shall|will|would)\s+(?:not\s+)?be\s+\w+(?:ed|en)\b", re.I)
CONTRACTION_RE = re.compile(r"\b\w+(?:n't|'re|'ve|'ll|'d|'m)\b|\b(?:it|that|there|what|here)'s\b", re.I)
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'\-]*|\d[\w.,:/%-]*")


@dataclass
class Finding:
    line: int
    rule: str
    message: str
    excerpt: str


def strip_markdown(text: str) -> list[tuple[int, str]]:
    """Return (line_no, line) for prose lines. Drop code blocks, tables, front matter."""
    out = []
    in_code = False
    in_front = False
    for i, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        if i == 1 and line.strip() == "---":
            in_front = True
            continue
        if in_front:
            if line.strip() == "---":
                in_front = False
            continue
        if line.lstrip().startswith(("```", "~~~")):
            in_code = not in_code
            continue
        if in_code or line.lstrip().startswith("|") or line.startswith("    "):
            out.append((i, ""))
            continue
        line = re.sub(r"(`+).*?\1", "CODE", line)            # inline code = 1 word
        line = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", line)  # inline links
        line = re.sub(r"\[([^\]]*)\]\[[^\]]*\]", r"\1", line)  # reference links
        line = re.sub(r"https?://\S+", "URL", line)
        if re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", line):
            out.append((i, ""))                               # each list item = own paragraph
            line = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", line)
        line = re.sub(r"^\s*>\s?", "", line)                   # quotes
        line = re.sub(r"^#+\s+", "", line)                     # headings
        line = re.sub(r"\*\*|__|\*|_", "", line)
        out.append((i, line))
    return out


def paragraphs(lines: list[tuple[int, str]]) -> list[tuple[int, str]]:
    paras, buf, start = [], [], None
    for no, line in lines:
        if line.strip():
            if start is None:
                start = no
            buf.append(line.strip())
        elif buf:
            paras.append((start, " ".join(buf)))
            buf, start = [], None
    if buf:
        paras.append((start, " ".join(buf)))
    return paras


def sentences(paragraph: str) -> list[str]:
    protected = re.sub(r"\b(e\.g|i\.e|etc|vs|Dr|Mr|Ms|No)\.", lambda m: m.group(0).replace(".", "§"), paragraph)
    parts = re.split(r"(?<=[.!?:])\s+(?=[A-Z0-9\"'(])", protected)
    return [p.replace("§", ".").strip() for p in parts if p.strip()]


def count_words(sentence: str) -> int:
    s = re.sub(r"\([^)]*\)", " PAREN ", sentence)         # parentheses = 1 word
    s = re.sub(r"\"[^\"]*\"|“[^”]*”", " QUOTE ", s)        # quoted text = 1 word
    s = re.sub(r"\b(\d[\d.,]*)\s*(%|ms|s|kb|mb|gb|tb|px|kg|g|m|cm|mm|km|h|min)\b", r"\1", s, flags=re.I)
    return len(WORD_RE.findall(s))


def is_imperative(sentence: str) -> bool:
    first = (WORD_RE.findall(sentence) or [""])[0].lower()
    return first in {
        "add", "apply", "attach", "click", "close", "configure", "connect", "copy",
        "create", "delete", "disconnect", "do", "download", "edit", "enter", "examine",
        "find", "get", "give", "install", "keep", "let", "make", "measure", "monitor",
        "move", "open", "push", "pull", "put", "read", "remove", "replace", "restart",
        "run", "select", "send", "set", "start", "stop", "turn", "type", "update",
        "upload", "use", "write", "if", "when", "before", "after", "to",
    }


def non_code_raw_lines(text: str) -> list[tuple[int, str]]:
    """Return (line_no, raw_line) outside front matter and code blocks, keeping tables and links."""
    out = []
    in_code = False
    in_front = False
    for i, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        if i == 1 and line.strip() == "---":
            in_front = True
            continue
        if in_front:
            if line.strip() == "---":
                in_front = False
            continue
        if line.lstrip().startswith(("```", "~~~")):
            in_code = not in_code
            continue
        if in_code or line.startswith("    "):
            continue
        out.append((i, line))
    return out


def check(text: str, strict: bool = False, terse: bool = False) -> list[Finding]:
    if strict and terse:
        raise ValueError("strict and terse cannot both be True")
    f: list[Finding] = []
    lines = strip_markdown(text)
    raw_by_no = dict(enumerate(text.splitlines(), 1))

    for no, raw_line in non_code_raw_lines(text):
        raw_no_code = re.sub(r"(`+).*?\1", "CODE", raw_line)
        for pat, rule, msg in RAW_TELLS:
            if re.search(pat, raw_no_code, re.I):
                f.append(Finding(no, rule, msg, raw_line.strip()[:100]))

    for start, para in paragraphs(lines):
        sents = sentences(para)
        if len(sents) > 6:
            f.append(Finding(start, "paragraph-length", f"{len(sents)} sentences in one paragraph (max 6)", para[:80]))
        for s in sents:
            n = count_words(s)
            if terse:
                limit = 18
                slack = 0
                kind = "terse"
            else:
                limit = 20 if is_imperative(s) else 25
                slack = 0 if strict else 3
                kind = "instruction" if limit == 20 else "description"
            if n > limit + slack:
                f.append(Finding(start, "sentence-length", f"{n} words ({kind} max {limit})", s[:100]))

    for no, line in lines:
        if not line.strip():
            continue
        low = line.lower()
        raw_line = raw_by_no.get(no, "")
        if ";" in re.sub(r"\btl;drs?\b", "TLDR", line, flags=re.I):
            f.append(Finding(no, "semicolon", "semicolon: write two sentences or a list", line.strip()[:100]))
        if "—" in line or " -- " in line:
            f.append(Finding(no, "dash", "em dash as sentence glue: use a period or colon", line.strip()[:100]))
        for m in PASSIVE_RE.finditer(line):
            if m.group(1).lower() in NOT_PARTICIPLE:
                continue
            f.append(Finding(no, "passive", f"possible passive voice: '{m.group(0)}'", line.strip()[:100]))
        for m in MODAL_PASSIVE_RE.finditer(line):
            f.append(Finding(no, "modal-passive", f"modal + passive: '{m.group(0)}'", line.strip()[:100]))
        for m in PERFECT_RE.finditer(line):
            f.append(Finding(no, "perfect-tense", f"perfect tense: '{m.group(0)}'", line.strip()[:100]))
        for m in PROGRESSIVE_RE.finditer(line):
            if m.group(1).lower() not in ING_NOUN_OK:
                f.append(Finding(no, "progressive", f"progressive tense: '{m.group(0)}'", line.strip()[:100]))
        for m in re.finditer(r"(?:^|[.,;:]\s+|\b(?:by|while|when|after|before)\s+)(\w+ing)\b", line, re.I):
            w = m.group(1).lower()
            if w not in ING_NOUN_OK and len(w) > 4:
                f.append(Finding(no, "ing-form", f"'-ing' verb form: '{m.group(1)}'", line.strip()[:100]))
        for p in PHRASAL:
            if re.search(rf"\b{re.escape(p)}\b", low):
                f.append(Finding(no, "phrasal-verb", f"phrasal verb '{p}'", line.strip()[:100]))
        for pat, rule, msg in TELLS:
            if re.search(pat, line, re.I):
                f.append(Finding(no, rule, msg, line.strip()[:100]))
        if re.search(r"[“”‘’]", raw_line):
            f.append(Finding(no, "curly-quotes", "curly quotes: use straight quotes in Markdown and code", line.strip()[:100]))
        swaps = dict(SWAPS)
        if terse:
            swaps.update(TERSE_ONLY_SWAPS)
        if strict:
            swaps.update(STRICT_ONLY_SWAPS)
            for word, advice in STRICT_MODAL_ADVICE.items():
                if re.search(rf"\b{word}\b", low):
                    f.append(Finding(no, "word", f"'{word}': {advice}", line.strip()[:100]))
            if CONTRACTION_RE.search(line):
                f.append(Finding(no, "contraction", "contraction (not permitted in strict mode)", line.strip()[:100]))
            if re.search(r"\b(?:check|test)(?:s|ed)?\s+(?:the|a|an|that|if|your|all)\b", low):
                f.append(Finding(no, "noun-only", "'check'/'test' used as a verb (STE: noun only)", line.strip()[:100]))
        for word, alt in swaps.items():
            if re.search(rf"(?<![\w-]){re.escape(word)}(?![\w-])", low):
                f.append(Finding(no, "word", f"'{word}' -> {alt}", line.strip()[:100]))
    f.sort(key=lambda x: (x.line, x.rule))
    return f


def summary(text: str) -> dict:
    paras = paragraphs(strip_markdown(text))
    sents = [s for _, p in paras for s in sentences(p)]
    counts = [count_words(s) for s in sents] or [0]
    return {
        "sentences": len(sents),
        "avg_words_per_sentence": round(sum(counts) / max(len(sents), 1), 1),
        "max_words_per_sentence": max(counts),
        "paragraphs": len(paras),
    }


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Heuristic linter for AI tells and STE-style English (not a compliance checker, not an AI detector).")
    ap.add_argument("files", nargs="+", help="files to check, or - for stdin")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--strict", action="store_true", help="strict mode: exact limits, more word rules")
    mode.add_argument("--terse", action="store_true", help="terse mode: 18-word sentence cap and weak-intensifier checks")
    ap.add_argument("--json", action="store_true", help="output JSON")
    args = ap.parse_args(argv)

    total = 0
    report = []
    for path in args.files:
        if path == "-":
            text = sys.stdin.read()
        else:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        findings = check(text, strict=args.strict, terse=args.terse)
        total += len(findings)
        stats = summary(text)
        if args.json:
            report.append({"file": path, "stats": stats, "findings": [asdict(x) for x in findings]})
            continue
        print(f"{path}: {len(findings)} finding(s) | {stats['sentences']} sentences, "
              f"avg {stats['avg_words_per_sentence']} words, max {stats['max_words_per_sentence']}")
        for x in findings:
            print(f"  {x.line:>4}  {x.rule:<16} {x.message}")
    if args.json:
        print(json.dumps(report, indent=2))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
