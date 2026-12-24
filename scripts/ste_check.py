#!/usr/bin/env python3
"""ste_check: heuristic linter for AI tells and STE-style English.

Part of the prose skill. It finds places to look at.
It does not prove compliance with ASD-STE100 and it is not an AI detector.
No dependencies. Python 3.8+.

Usage:
    python ste_check.py FILE [FILE ...]
    python ste_check.py --terse FILE
    python ste_check.py --strict FILE
    python ste_check.py --check-quotes FILE
    cat draft.txt | python ste_check.py -
    python ste_check.py --json FILE

Exit code: 0 if no findings, 1 if findings, 2 on usage error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass

SEC = "\u00a7"

SWAPS = {
    "utilize": "use", "utilise": "use", "leverage": "use", "employ": "use",
    "perform": "do", "conduct": "do", "accomplish": "do", "facilitate": "help, let",
    "ensure": "make sure", "commence": "start",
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
    "delve": "examine", "dive into": "examine, read about",
    "robust": "strong, reliable", "seamless": "(delete)",
    "seamlessly": "(delete)", "comprehensive": "full", "crucial": "important",
    "pivotal": "important", "landscape": "field, area", "realm": "field, area",
    "showcase": "show", "streamline": "simplify", "empower": "let, help",
    "foster": "help", "underscore": "show",
    "game-changer": "(delete)", "tapestry": "(delete)", "testament": "(delete) or say what it shows",
    "elevate": "improve", "unlock": "let, give", "intricate": "complex", "intricacies": "details",
    "meticulous": "careful", "meticulously": "carefully",
    "vibrant": "(delete)", "enhance": "improve", "groundbreaking": "(fact or delete)",
    "cutting-edge": "(fact or delete)", "world-class": "(fact or delete)", "best-in-class": "(fact or delete)",
    "renowned": "(fact or delete)", "stunning": "(delete)", "breathtaking": "(delete)",
    "serves as": "is", "stands as": "is", "functions as": "is", "operates as": "is",
    "boasts": "has", "refers to": "means, names",
    "align with": "match, fit", "bolstered": "strengthened, supported", "deep dive": "review, look",
    "enduring": "lasting", "garner": "get, draw", "interplay": "interaction",
    "quietly": "(delete)", "valuable": "useful", "vital": "important, necessary",
    "straightforward": "simple, clear",
    # Slop Sans (github.com/context-dot-dev/slopsans) additions
    "myriad": "many", "plethora": "many", "holistic": "full, complete",
    "supercharge": "improve, speed up", "turbocharge": "improve, speed up",
    "bespoke": "custom", "tailored": "custom", "state-of-the-art": "(fact or delete)",
    "revolutionize": "change", "unleash": "(delete)", "elevate your": "improve your",
    "nestled": "located", "bustling": "busy", "hidden gem": "(delete)",
    "must-visit": "(delete)", "gamechanging": "(delete)", "paradigm shift": "big change",
    "the fact that": "(delete)", "in terms of": "(rephrase)",
    "with respect to": "about", "with regard to": "about",
    "in the process of": "(delete)", "is able to": "can", "are able to": "can",
    "at this point in time": "now",
}

TERSE_ONLY_SWAPS = {
    "actually": "(delete)",
    "very": "(delete or give a number)",
    "really": "(delete)",
    "quite": "(delete)",
    "basically": "(delete)",
    "essentially": "(delete)",
    "significantly": "(give a number)",
}

STRICT_ONLY_SWAPS = {
    "verify": "make sure",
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
    (r"\b(?:it'?s|it is|this is|that'?s|is)\s+not\s+(?:just|only|merely|simply|about)\b", "not-x-but-y", f"{SEC}1", "'not just X, but Y' framing: state the point"),
    (r"\bnot\s+(?:just|only|merely)\b[^.]{0,80}\bbut\b", "not-x-but-y", f"{SEC}1", "'not just X but Y' framing: state the point"),
    (r"\bisn'?t\s+(?:just\s+)?about\b", "not-x-but-y", f"{SEC}1", "'this isn't about X' framing: state the point"),
    (r"\brather than (?:simply|merely|just)\b", "not-x-but-y", f"{SEC}1", "reversed 'rather than simply X' framing: state what it does"),
    (r"\bno [^.,;]{1,30},\s*no [^.,;]{1,30},\s*just\b", "not-x-but-y", f"{SEC}1", "'no X, no Y, just Z' framing: state the point"),
    (r"\blet that sink in\b|\band that changes everything\b|\bthat'?s the real (?:win|story)\b|\bread that again\b", "closer", f"{SEC}2", "dramatic closer: delete"),
    (r"^(?:that'?s|this is) (?:the real|why it|what) ", "closer", f"{SEC}2", "possible one-line closer: cut it if it repeats the point"),
    (r"\bat its core\b|\bthe real question is\b|\bfundamentally\b|\bat the end of the day\b", "fake-depth", f"{SEC}3", "fake depth: say the plain claim"),
    (r"\blet'?s (?:dive|delve|break (?:this|it) down|explore|unpack)\b|\bhere'?s the thing\b|\bwithout further ado\b", "run-up", f"{SEC}4", "run-up before the point: start with the point"),
    (r"\bdon'?t get me wrong\b|\bto be clear\b|\bone might be tempted\b", "strawman", f"{SEC}5", "arguing with nobody: remove"),
    (r"\b(?:could|may|might) (?:potentially|possibly|arguably)\b", "stacked-hedge", f"{SEC}9", "stacked hedge: keep one hedge"),
    (r"\b(?:is|are|was|were|be)(?:\s+\w+ly)?\s+(?:high-quality|well-known|well-documented|long-term|real-time|well-tested|client-facing)\b", "hyphen-pair", f"{SEC}10", "drop the hyphen after the noun ('is well documented')"),
    (r"\b(?:to|will|can|should|must)\s+harness\b|\bharness(?:es|ed|ing)\s+(?:the|your|our|its|ai|llm)\b", "word", f"{SEC}12", "'harness' (verb) -> use"),
    (r"\b(?:to|will|can|helps?)\s+navigate\b|\bnavigating\s+(?:the|your|our|complex|these)\b", "cliche", f"{SEC}12", "'navigate' (figurative): use handle or solve"),
    (r"\b(?:to|will|can)\s+unpack\b", "cliche", f"{SEC}12", "'unpack': use explain or examine"),
    (r"\bmarks? a (?:significant|major) milestone\b|\bthe future looks bright\b", "inflation", f"{SEC}13", "inflated significance: say what happened"),
    (r"\b(?:has|have) shaped (?:conversations|discussions|debates?) about\b|\bforms part of the wider\b|\bdistinction (?:matters|is important) because\b", "inflation", f"{SEC}13", "inflated significance: state the concrete effect"),
    (r"\b(?:is|are|was|were) associated with\b|\b(?:in connection with|linked to|tied to)\b", "vague-association", f"{SEC}14", "vague connection: name the relation (founded, caused, part of)"),
    (r",\s+(?:highlighting|underscoring|emphasizing|ensuring|reflecting|showcasing|fostering|cultivating|contributing to)\b", "ing-rider", f"{SEC}15", "shallow '-ing' rider: delete or make it a sentence"),
    (r"\b(?:experts|studies|many people|observers) (?:say|agree|show|believe|suggest)\b", "vague-authority", f"{SEC}17", "vague authority: name the source or delete"),
    (r"\b(?:records|databases|listings|filings|materials|docs) identify\b[^.]{0,50}\bas\b", "source-filler", f"{SEC}17", "source-existence filler: state the fact directly"),
    (r"\bmaintains an? (?:active|strong) (?:digital|online|social media) presence\b", "inflation", f"{SEC}17", "boilerplate online-presence claim: cut or name the actual channel"),
    (r"\b(?:it|this|that|the \w+|app|tool|cli|api|page|release|version|platform|dashboard)\s+(?:features|offers)\b", "word", f"{SEC}18", "avoiding is/has ('features'/'offers'): use has or gives"),
    (r"^(?:great question|certainly|of course|sure|absolutely)[!,.]", "chatbot", f"{SEC}22", "chatbot opener: delete"),
    (r"\bi hope this helps\b|\blet me know if\b|\bwould you like me to\b|\bfeel free to\b|\bhappy to help\b", "chatbot", f"{SEC}22", "chatbot closer: delete"),
    (r"\bas of my (?:last|latest) (?:update|training)\b|\bbased on (?:the )?available information\b", "knowledge-hedge", f"{SEC}23", "knowledge-limit hedge: delete"),
    (r"\bshould be (?:treated|presented|viewed) as\b[^.]{0,80}\brather than\b", "source-disclaimer", f"{SEC}23", "corrective framing: state what the source shows directly"),
    (r"\bdoes not by itself establish\b|\bin the (?:provided|available) (?:sources|search results)\b|\bshould not be confused with\b", "source-disclaimer", f"{SEC}23", "meta-disclaimer about sources: state the verified fact or omission directly"),
    (r"\bin this (?:guide|article|section|post),? (?:we|i)(?:'ll| will)\b", "meta", f"{SEC}25", "writing about the text: give the content"),
    (r"\?\s+(?:it comes down to|the answer is|simple:|the short answer is|here(?:'s| is) why)\b", "rhetorical-qa", f"{SEC}29", "rhetorical question answered immediately: state the point directly"),
    (r"(?:^|[.!?]\s+)(?:interestingly|importantly|crucially|notably|remarkably|actually|so|look),\s", "opener-tic", f"{SEC}30", "filler opener: drop it and start with the substance"),
    (r"(?:^|[.!?]\s+)honestly\?", "opener-tic", f"{SEC}30", "staged candor opener: drop it and start with the substance"),
    (r"\band that'?s okay\b|\bno shame in\b|\byou'?re not alone\b|\bit'?s completely normal\b", "reassurance", f"{SEC}31", "reassurance kicker: delete and stop on the point"),
    (r"\b(?:when it comes to|in a world where|moving forward|circle back|double down|take a step back|on the same page|make no mistake|it turns out|let me be clear|lean into)\b", "cliche", f"{SEC}31", "blog/marketing cliche: replace with the plain claim"),
    (r"\b(?:refined|enhanced|enriched|streamlined|revised|improved)\b[^.]{0,60}\b(?:clarity|flow|readability|neutral tone|encyclopedic tone|compliance)\b", "edit-assurance", f"{SEC}32", "canned edit-summary assurance: state the concrete edit"),
    (r"\bensured (?:that )?[^.]{0,40}\b(?:adheres? to|complies? with)\b", "edit-assurance", f"{SEC}32", "canned compliance assurance: state the concrete edit"),
    (r"\b(?:while (?:preserving|retaining)|retained|avoided breaking)\b[^.]{0,40}\b(?:existing|original|changes|flags|behavior|structure|formatting)\b", "unchanged-note", f"{SEC}33", "stating what was not changed: cut unless a reviewer asked"),
    (r"\b(?:carefully reviewed|apolog(?:i[sz]e|ies) for any inconvenience|please point out (?:any )?specific issues)\b", "clerk-tone", f"{SEC}34", "clerk/support comment tone: answer the technical point directly"),
    (r"(?:^|[.!?]\s+)(?:in summary|in conclusion|overall|to sum up),\s", "section-wrapup", f"{SEC}35", "section wrap-up opener: delete the opener or the redundant recap"),
    (r"\[(?:insert|add|your) [^\]]{2,40}\](?!\[)|\b20\d{2}-xx-xx\b|\[(?:todo|tbd|fixme)(?::[^\]]{0,60})?\]", "placeholder", f"{SEC}36", "unfilled template placeholder: supply the real value or delete"),
    (r"\bon the one hand\b[^.]{0,160}\bon the other hand\b|\bultimately,?\s+(?:the (?:right|best) choice|it) depends on your\b", "both-sides", f"{SEC}37", "non-committal both-sides closer: state the supported verdict or trade-off"),
    (r"^(?:you(?:'re| are) (?:spot on|absolutely right|completely right|totally right)|that(?:'s| is) a (?:great|sharp|excellent|fantastic) (?:point|observation|catch|question)|great catch|spot on|fair point)[!,.]", "sycophancy", f"{SEC}38", "sycophantic validation opener: answer the technical point directly"),
    (r"\b(?:dramatically|exponentially|massively|orders of magnitude)\s+(?:reduces?|increases?|improves?|faster|slower|better|worse|lower|higher)\b", "ungrounded-quant", f"{SEC}39", "ungrounded quantification: give a real number or cut the intensifier"),
    # --- Slop Sans cues (github.com/context-dot-dev/slopsans, source/phrases.txt + cues.txt) ---
    (r"\b(?:a|an) (?:myriad of|plethora of|multitude of|wide (?:array|range|variety) of|wealth of)\b", "word", f"{SEC}12", "inflated quantity: say the number or 'many'"),
    (r"\b(?:leverag\w+|utiliz\w+|harness\w*|embrac\w+)\s+(?:cutting-edge|state-of-the-art|next-generation|the latest)\b", "word", f"{SEC}12", "buzzword pairing: name the actual technique"),
    (r"\bunlocks?\s+(?:the (?:full|true) potential|new possibilities|a world of)\b", "word", f"{SEC}12", "unlock/unleash metaphor: say what it enables"),
    (r"\brevolutioniz\w+ the way\b|\b(?:chang|transform)\w* the way (?:we|you|businesses|teams)\b", "inflation", f"{SEC}13", "'changes the way X' inflation: state the concrete change"),
    (r"\b(?:usher\w* in|dawn of|start of) (?:a )?new era\b|\bmarks? (?:the )?beginning of (?:a )?new\b|\ba new (?:era|frontier|chapter)\b", "inflation", f"{SEC}13", "'new era' inflation: state what actually changed"),
    (r"\b(?:significant|major) (?:milestone|leap forward|step forward)\b|\bat the (?:forefront|heart) of (?:the |this )?(?:innovation|revolution|transformation)\b|\ba force to be reckoned with\b", "inflation", f"{SEC}13", "inflated significance: say what happened and to whom"),
    (r"\bcannot be overstated\b|\b(?:i|we) can'?t stress this enough\b|\bmore (?:important|than ever) than ever\b|\bmore than ever before\b", "inflation", f"{SEC}13", "'cannot be overstated': state the actual stakes"),
    (r"\bplays? an? (?:increasingly )?(?:important|integral|instrumental|essential|indispensable|vital|critical|central|key|fundamental) role\b", "inflation", f"{SEC}13", "'plays a X role': name the actor and the action"),
    (r"\bsheds? (?:new |valuable )?light on\b|\brais\w+ (?:important|critical|fundamental|significant) questions\b", "word", f"{SEC}12", "'sheds light on': state the finding directly"),
    (r"\bbest of both worlds\b|\bone-stop (?:shop|solution)\b|\bgo-to (?:solution|choice)\b|\bmission-critical\b|\bfuture-?proof\b", "sales", f"{SEC}16", "sales superlative: state the measurable property"),
    (r"\b(?:tailored|bespoke|customized|end-to-end) (?:solutions?|strategies|experiences?)\b", "sales", f"{SEC}16", "sales-speak solution: name what the thing does"),
    (r"\blevel up\b|\btake(?:s|ing)? (?:it|your \w+|this) to the next level\b", "sales", f"{SEC}16", "hype verb: say the concrete improvement"),
    (r"\bstay(?:ing)? ahead of (?:the curve|the competition)\b|\bcut(?:ting)? through the noise\b", "cliche", f"{SEC}31", "marketing cliche: state the concrete advantage"),
    (r"\b(?:it|this|that)('?s| is) no secret\b|\bthere'?s no denying\b|\bit comes as no surprise\b", "cliche", f"{SEC}31", "staged revelation: just state the fact"),
    (r"\bthe (?:beauty|magic) of\b|\bwhere the magic happens\b|\bthe secret (?:sauce|to|is)\b", "cliche", f"{SEC}27", "magic metaphor: state the mechanism"),
    (r"\bembark (?:on|upon)\b", "cliche", f"{SEC}4", "journey run-up: start with the point"),
    (r"\bwhether you'?re (?:a |an |just |new to)\b", "cliche", f"{SEC}16", "'whether you're a X or a Y' addressing: name the actual reader"),
    (r"\band (?:there you have it|that'?s it)\b|\byour turn:?\s*$|\bthanks for coming to my\b", "closer", f"{SEC}2", "blog closer: end on the point"),
    (r"\bactionable insights?\b", "word", f"{SEC}12", "'actionable insights': say what the reader can do"),
    (r"\b(?:is|are|has|have)\s+(?:a )?game.?chang\w+\b|\bgame.?chang\w+ (?:solution|opportunity|technology)\b", "sales", f"{SEC}16", "'game-changer': say what it changes"),
]

RAW_TELLS = [
    (
        r"[?&]utm_source=(?:chatgpt(?:\.com)?|openai|claude(?:[._]ai)?|perplexity|gemini|copilot|grok|deepseek)\b",
        "tracking-url",
        f"{SEC}36",
        "LLM referral tracking parameter in URL: strip utm_source",
    ),
]

PHRASAL = [
    "set up", "find out", "look into", "look at", "fill in", "fill out",
    "turn on", "turn off", "switch on", "switch off", "go through",
    "point out", "put together", "take out", "come up with", "give up",
    "carry out", "figure out", "check out", "back up", "shut down",
]

ING_PREPOSITION_OK = {
    "during", "following", "according", "including", "excluding",
    "regarding", "concerning", "using",
}

ING_NOUN_OK = ING_PREPOSITION_OK | {
    "opening", "closing", "remaining", "something", "nothing", "anything",
    "everything", "thing", "things", "string", "strings", "bring", "ring",
    "spring", "king", "wing", "sing", "single", "logging", "caching",
    "routing", "testing", "debugging", "networking", "staging", "setting",
    "settings", "mapping", "warning", "warnings", "building", "meaning",
    "morning", "evening", "ceiling", "padding", "spacing", "rendering",
    "hosting", "tooling", "training", "pricing", "billing", "encoding",
    "streaming", "scheduling", "parsing", "linting", "formatting", "being",
    "missing", "existing", "incoming", "outgoing", "pending", "blocking",
    "heading", "headings", "finding", "findings", "wording", "framing",
    "tracking", "pooling", "scaling", "quoting", "wrapping", "cycling",
    "naming", "listing", "grouping", "ranking", "scoring", "splitting",
    "sorting", "filtering", "scanning", "nesting", "stacking",
}

NOT_PARTICIPLE = {
    "different", "present", "absent", "current", "recent", "frequent", "silent",
    "independent", "efficient", "sufficient", "apparent", "consistent", "important",
    "relevant", "urgent", "evident", "excellent", "competent", "dependent", "transparent",
    "open", "even", "often", "golden", "hidden", "sudden", "wooden", "own", "down",
    "shown", "known", "unknown", "brown", "grown", "drawn", "built", "content",
    "intent", "event", "agent", "client", "point", "front", "want", "difficult",
}

SMALL_TITLE_WORDS = {
    "a", "an", "the", "and", "or", "but", "nor", "for", "of", "to", "in",
    "on", "at", "by", "with", "from", "as", "into", "vs", "via", "per",
}

AUX = r"(?:am|is|are|was|were|be|been|being)"
PASSIVE_RE = re.compile(rf"\b{AUX}\s+(?:\w+ly\s+)?(\w+(?:ed|en|wn|lt|nt|pt|ung|ade|one|ept|ought))\b", re.I)
PERFECT_RE = re.compile(r"\b(?:has|have|had)\s+(?:not\s+)?(?:been|\w+ed|\w+en|done|made|gone|seen|run|set|put)\b", re.I)
PROGRESSIVE_RE = re.compile(rf"\b{AUX}\s+(?:not\s+)?(\w+ing)\b", re.I)
MODAL_PASSIVE_RE = re.compile(r"\b(?:can|could|may|might|must|should|shall|will|would)\s+(?:not\s+)?be\s+\w+(?:ed|en)\b", re.I)
CONTRACTION_RE = re.compile(r"\b\w+(?:n't|'re|'ve|'ll|'d|'m)\b|\b(?:it|that|there|what|here)'s\b", re.I)
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'\-]*|\d[\w.,:/%-]*")
SUPPRESS_RE = re.compile(r"^\s*<!--\s*ste-check:\s*(off|on|ignore-next-line)\s*-->\s*$", re.I)
LIST_MARKER_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
BOLD_BULLET_RE = re.compile(r"^\s*[-*+]\s+\*\*([^*]{1,50}):\*\*\s*(.*)$")
DECORATIVE_HEADING_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\u2190-\u21FF]")
DASH_RE = re.compile(r"\u2014|\u2013| -- |(?<=\S) - (?=[A-Za-z])")
CURLY_QUOTES_RE = re.compile(r"[\u201c\u201d\u2018\u2019]")
STRAIGHT_QUOTE_RE = re.compile(r"\"[^\"\n]*\"")


@dataclass
class Finding:
    line: int
    rule: str
    message: str
    excerpt: str
    rule_id: str = ""


def _parse_markdown(text: str) -> tuple[list[tuple[int, str]], set[int], list[tuple[int, str]]]:
    """Parse prose lines, heading line numbers, and non-code raw lines.

    Respects front matter, fenced code blocks, indented code blocks outside lists,
    Markdown tables (excluded from prose, retained in raw lines), and
    `<!-- ste-check: off/on/ignore-next-line -->` directives.
    """
    prose: list[tuple[int, str]] = []
    headings: set[int] = set()
    raw_lines: list[tuple[int, str]] = []
    in_code = False
    in_front = False
    in_list = False
    in_quote = False
    suppressed = False
    skip_next = False

    for i, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        stripped = line.strip()

        if i == 1 and stripped == "---":
            in_front = True
            continue
        if in_front:
            if stripped == "---":
                in_front = False
            continue

        if line.lstrip().startswith(("```", "~~~")):
            in_code = not in_code
            in_list = False
            in_quote = False
            prose.append((i, ""))
            continue
        if in_code:
            prose.append((i, ""))
            continue

        directive = SUPPRESS_RE.match(line)
        if directive:
            cmd = directive.group(1).lower()
            if cmd == "off":
                suppressed = True
            elif cmd == "on":
                suppressed = False
            elif cmd == "ignore-next-line":
                skip_next = True
            prose.append((i, ""))
            continue

        if suppressed or skip_next:
            if skip_next and stripped:
                skip_next = False
            prose.append((i, ""))
            continue

        is_list_item = bool(LIST_MARKER_RE.match(line))
        if not stripped:
            in_quote = False
            prose.append((i, ""))
            continue

        if not is_list_item and not line.startswith((" ", "\t")):
            in_list = False

        if not is_list_item and not in_list and (line.startswith("    ") or line.startswith("\t")):
            prose.append((i, ""))
            continue

        raw_lines.append((i, line))

        if line.lstrip().startswith("|"):
            in_quote = False
            prose.append((i, ""))
            continue

        is_quote = bool(re.match(r"^\s*>\s?", line))
        if is_quote != in_quote:
            prose.append((i, ""))
            in_quote = is_quote

        cleaned = re.sub(r"(`+).*?\1", "CODE", line)
        cleaned = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cleaned)
        cleaned = re.sub(r"\[([^\]]*)\]\[[^\]]*\]", r"\1", cleaned)
        cleaned = re.sub(r"https?://\S+", "URL", cleaned)

        if is_quote:
            cleaned = re.sub(r"^\s*>\s?", "", cleaned)

        if is_list_item or LIST_MARKER_RE.match(cleaned):
            in_list = True
            prose.append((i, ""))
            cleaned = LIST_MARKER_RE.sub("", cleaned)

        is_heading = bool(re.match(r"^#+\s+", cleaned))
        if is_heading:
            headings.add(i)
            prose.append((i, ""))
            cleaned = re.sub(r"^#+\s+", "", cleaned)

        cleaned = re.sub(r"\*\*|__|\*|_", "", cleaned)
        is_short_label = bool(re.fullmatch(r"[A-Za-z0-9()/\- ]{1,30}:", cleaned.strip()))
        if is_short_label:
            prose.append((i, ""))

        prose.append((i, cleaned))
        if is_heading or is_short_label:
            prose.append((i, ""))

    return prose, headings, raw_lines


def strip_markdown(text: str) -> list[tuple[int, str]]:
    """Return (line_no, line) for prose lines. Drop code blocks, tables, front matter."""
    prose, _, _ = _parse_markdown(text)
    return prose


def non_code_raw_lines(text: str) -> list[tuple[int, str]]:
    """Return (line_no, raw_line) outside front matter, code blocks, and suppressed blocks."""
    _, _, raw_lines = _parse_markdown(text)
    return raw_lines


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
    protected = re.sub(r"\b(e\.g|i\.e|etc|vs|Dr|Mr|Ms|No)\.", lambda m: m.group(0).replace(".", "\x00"), paragraph)
    primary = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", protected)
    out: list[str] = []
    for chunk in primary:
        parts = re.split(r"(?<=:)\s+(?=[A-Z0-9\"'(])", chunk)
        merged: list[str] = []
        for part in parts:
            if merged and merged[-1].endswith(":") and len(WORD_RE.findall(merged[-1])) < 4:
                merged[-1] = f"{merged[-1]} {part}"
            else:
                merged.append(part)
        for item in merged:
            restored = item.replace("\x00", ".").strip()
            if restored:
                out.append(restored)
    return out


def count_words(sentence: str) -> int:
    s = re.sub(r"\([^)]*\)", " PAREN ", sentence)
    s = re.sub(r"\"[^\"]*\"|\u201c[^\u201d]*\u201d", " QUOTE ", s)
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


def mask_straight_quotes(line: str) -> str:
    return STRAIGHT_QUOTE_RE.sub("QUOTE", line)


def _is_title_case_heading(heading_text: str) -> bool:
    cleaned = re.sub(r"(`+).*?\1", "", heading_text)
    words = re.findall(r"[A-Za-z][A-Za-z'\-]*", cleaned)
    if len(words) < 4:
        return False
    title_hits = 0
    for word in words[1:]:
        if word.isupper():
            continue
        if word.lower() in SMALL_TITLE_WORDS:
            if word[0].isupper():
                title_hits += 1
            continue
        if word[0].isupper() and any(ch.islower() for ch in word[1:]):
            title_hits += 1
    return title_hits >= 3


def check(text: str, strict: bool = False, terse: bool = False, check_quotes: bool = False) -> list[Finding]:
    if strict and terse:
        raise ValueError("strict and terse cannot both be True")
    f: list[Finding] = []
    lines, headings, raw_lines = _parse_markdown(text)
    raw_by_no = dict(raw_lines)

    bold_run: list[tuple[int, str]] = []

    def flush_bold_run() -> None:
        threshold = 3 if terse else 4
        if len(bold_run) >= threshold:
            start_no, sample = bold_run[0]
            f.append(Finding(
                start_no,
                "bold-label-list",
                f"{len(bold_run)} consecutive bold-label bullets: remove decorative bold or rewrite as prose if labels add no lookup key",
                sample[:100],
                f"{SEC}19",
            ))
        bold_run.clear()

    for no, raw_line in raw_lines:
        raw_no_code = re.sub(r"(`+).*?\1", "CODE", raw_line)
        for pat, rule, rule_id, msg in RAW_TELLS:
            if re.search(pat, raw_no_code, re.I):
                f.append(Finding(no, rule, msg, raw_line.strip()[:100], rule_id))

        if no in headings:
            flush_bold_run()
            heading_body = re.sub(r"^#+\s+", "", raw_line).strip()
            if DECORATIVE_HEADING_RE.search(heading_body):
                f.append(Finding(no, "decorative-heading", "decorative emoji or arrow in heading: use plain text", heading_body[:100], f"{SEC}20"))
            elif _is_title_case_heading(heading_body):
                f.append(Finding(no, "decorative-heading", "Title Case heading: use sentence case", heading_body[:100], f"{SEC}20"))
            continue

        m_bold = BOLD_BULLET_RE.match(raw_line)
        if m_bold:
            label = m_bold.group(1).strip()
            body = m_bold.group(2).strip()
            label_words = {w.lower() for w in re.findall(r"[A-Za-z]{4,}", label)}
            lead_words = {w.lower() for w in re.findall(r"[A-Za-z]{4,}", body)[:3]}
            if label_words and (label_words & lead_words):
                f.append(Finding(no, "bold-label", f"redundant bold label '{label}': label repeats the opening text", raw_line.strip()[:100], f"{SEC}19"))
            bold_run.append((no, raw_line.strip()))
        else:
            flush_bold_run()

    flush_bold_run()

    for start, para in paragraphs(lines):
        sents = sentences(para)
        if len(sents) > 6:
            f.append(Finding(start, "paragraph-length", f"{len(sents)} sentences in one paragraph (max 6)", para[:80], "S13"))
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
                f.append(Finding(start, "sentence-length", f"{n} words ({kind} max {limit})", s[:100], "S2"))

    swaps = dict(SWAPS)
    if terse:
        swaps.update(TERSE_ONLY_SWAPS)
    if strict:
        swaps.update(STRICT_ONLY_SWAPS)

    for no, line in lines:
        if not line.strip():
            continue
        raw_line = raw_by_no.get(no, "")
        if CURLY_QUOTES_RE.search(raw_line):
            f.append(Finding(no, "curly-quotes", "curly quotes: use straight quotes in Markdown and code", line.strip()[:100], f"{SEC}21"))

        scan_line = line if check_quotes else mask_straight_quotes(line)
        low = scan_line.lower()

        if ";" in re.sub(r"\btl;drs?\b", "TLDR", scan_line, flags=re.I):
            f.append(Finding(no, "semicolon", "semicolon: write two sentences or a list", line.strip()[:100], "S15"))
        if DASH_RE.search(scan_line):
            f.append(Finding(no, "dash", "dash as sentence glue: use a period, comma, or colon", line.strip()[:100], f"{SEC}8"))
        for m in PASSIVE_RE.finditer(scan_line):
            if m.group(1).lower() in NOT_PARTICIPLE:
                continue
            f.append(Finding(no, "passive", f"possible passive voice: '{m.group(0)}'", line.strip()[:100], "S6"))
        for m in MODAL_PASSIVE_RE.finditer(scan_line):
            f.append(Finding(no, "modal-passive", f"modal + passive: '{m.group(0)}'", line.strip()[:100], "S7"))
        for m in PERFECT_RE.finditer(scan_line):
            f.append(Finding(no, "perfect-tense", f"perfect tense: '{m.group(0)}'", line.strip()[:100], "S7"))
        for m in PROGRESSIVE_RE.finditer(scan_line):
            if m.group(1).lower() not in ING_NOUN_OK:
                f.append(Finding(no, "progressive", f"progressive tense: '{m.group(0)}'", line.strip()[:100], "S7"))
        if no not in headings:
            for m in re.finditer(r"(?:^|[.,;:]\s+|\b(?:by|while|when|after|before)\s+)(\w+ing)\b", scan_line, re.I):
                w = m.group(1).lower()
                if w not in ING_NOUN_OK and len(w) > 4:
                    f.append(Finding(no, "ing-form", f"'-ing' verb form: '{m.group(1)}'", line.strip()[:100], "S8"))
        for p in PHRASAL:
            if re.search(rf"\b{re.escape(p)}\b", low):
                f.append(Finding(no, "phrasal-verb", f"phrasal verb '{p}'", line.strip()[:100], "S10"))
        for pat, rule, rule_id, msg in TELLS:
            if re.search(pat, scan_line, re.I):
                f.append(Finding(no, rule, msg, line.strip()[:100], rule_id))
        if strict:
            for word, advice in STRICT_MODAL_ADVICE.items():
                if re.search(rf"\b{word}\b", low):
                    f.append(Finding(no, "word", f"'{word}': {advice}", line.strip()[:100], "S9"))
            if CONTRACTION_RE.search(scan_line):
                f.append(Finding(no, "contraction", "contraction (not permitted in strict mode)", line.strip()[:100], "S15"))
            if re.search(r"\b(?:check|test)(?:s|ed)?\s+(?:the|a|an|that|if|your|all)\b", low):
                f.append(Finding(no, "noun-only", "'check'/'test' used as a verb (STE: noun only)", line.strip()[:100], "S8"))
        for word, alt in swaps.items():
            if re.search(rf"(?<![\w-]){re.escape(word)}(?![\w-])", low):
                rule_id = f"{SEC}12" if word in {
                    "actually", "additionally", "align with", "boasts", "bolstered",
                    "crucial", "deep dive", "delve", "enduring", "enhance", "foster",
                    "garner", "interplay", "intricate", "intricacies", "landscape",
                    "leverage", "meticulous", "meticulously", "pivotal", "quietly",
                    "robust", "seamless", "seamlessly", "showcase", "tapestry",
                    "testament", "underscore", "utilize", "utilise", "valuable",
                    "vibrant", "vital",
                } else "S10"
                f.append(Finding(no, "word", f"'{word}' -> {alt}", line.strip()[:100], rule_id))
    f.sort(key=lambda x: (x.line, x.rule_id, x.rule))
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
    ap.add_argument("--check-quotes", action="store_true", help="also run style and swap rules inside straight double quotes")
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
        findings = check(text, strict=args.strict, terse=args.terse, check_quotes=args.check_quotes)
        total += len(findings)
        stats = summary(text)
        if args.json:
            report.append({"file": path, "stats": stats, "findings": [asdict(x) for x in findings]})
            continue
        print(f"{path}: {len(findings)} finding(s) | {stats['sentences']} sentences, "
              f"avg {stats['avg_words_per_sentence']} words, max {stats['max_words_per_sentence']}")
        for x in findings:
            rid = x.rule_id or "-"
            print(f"  {x.line:>4}  {rid:<5} {x.rule:<18} {x.message}")
    if args.json:
        print(json.dumps(report, indent=2))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
