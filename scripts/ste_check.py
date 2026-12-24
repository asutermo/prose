#!/usr/bin/env python3
"""ste_check: heuristic linter for AI tells and STE-style English.

Part of the prose skill (adapted from Dodaios/ste80-humanizer v4.0 to v4.2.0, MIT;
see PROVENANCE.md and THIRD_PARTY_NOTICES.md for full upstream citations).
It finds places to look at. It does not prove compliance with ASD-STE100
and it is not an AI detector. No dependencies. Python 3.8+.

Usage:
    python ste_check.py FILE [FILE ...]
    python ste_check.py --terse FILE
    python ste_check.py --strict FILE
    python ste_check.py --check-quotes FILE
    python ste_check.py --ignore passive,word FILE
    python ste_check.py --select not-x-but-y,chatbot FILE
    python ste_check.py --max-findings 5 FILE
    python ste_check.py --list-rules
    python ste_check.py --compare ORIGINAL REWRITE [--check-additions]
    cat draft.txt | python ste_check.py -
    python ste_check.py --json FILE

Inline suppression comments (ignored inside code blocks and inline code):
    <!-- ste-check-disable -->
    <!-- ste-check-disable passive word -->
    <!-- ste-check-enable -->
    <!-- ste-check-enable passive -->
    <!-- ste-check-disable-next-line passive -->

An unknown rule name in a comment produces a 'directive' finding.

--compare lists numbers, code, CLI flags, URLs, quotes, and hedges present in
ORIGINAL but missing or altered in REWRITE (fidelity-* rules). Add
--check-additions to also flag new numbers, code, URLs, and quotes in REWRITE.

Exit code: 0 if findings <= --max-findings (default 0), 1 if more, 2 on usage error.
"""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
import json
import re
import sys
import unicodedata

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
    (r"\b(?:is|are|was|were) associated with\b|\b(?:in connection with|linked to|tied to)\b", "vague-association", f"{SEC}14", "name the relation only if the source gives it"),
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

BUILTIN_RULES = frozenset({
    "bold-label",
    "bold-label-list",
    "contraction",
    "curly-quotes",
    "dash",
    "decorative-heading",
    "directive",
    "ing-form",
    "modal-passive",
    "noun-only",
    "paragraph-length",
    "passive",
    "perfect-tense",
    "phrasal-verb",
    "progressive",
    "semicolon",
    "sentence-length",
    "word",
})

FIDELITY_RULES = frozenset({
    "fidelity-certainty",
    "fidelity-code",
    "fidelity-number",
    "fidelity-quote",
    "fidelity-url",
})

ALL_RULES = frozenset(
    BUILTIN_RULES
    | FIDELITY_RULES
    | {rule for _, rule, _, _ in TELLS}
    | {rule for _, rule, _, _ in RAW_TELLS}
)

DIRECTIVE_RE = re.compile(
    r"<!--\s*ste-check-(disable-next-line|disable|enable)(?=\s|-->)([^<>]*?)-->",
    re.I,
)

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
WORD_RE = re.compile(r"[^\W\d_][^\W_]*(?:['\u2019\-][^\W_]+)*|\d[\w.,:/%\-]*")
ABBREVIATION_RE = re.compile(r"\b(?:e\.g|i\.e|etc|vs|Dr|Mr|Ms)\.$")
UNIT = r"(?:ms|s|sec|seconds?|min|minutes?|h|hours?|[kmgt]?i?b|px|kg|g|m|cm|mm|km|ml|k?hz|\u00b0[cf])\b"
SPACED_UNIT_RE = re.compile(rf"(?<=\d)\s+(?:{UNIT}|%)", re.I)

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
INLINE_CODE_RE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
MD_LINK_RE = re.compile(
    r"\[([^\[\]]*)\]\(((?:[^()\s\[\]]|\([^()\s\[\]]*\)|\[[\da-fA-F:.]+\])*)"
    r"(?:\s[^)\[]*)?\)"
)
BARE_URL_RE = re.compile(r"""https?://(?:[^\s()>\]"'\u201c\u201d]|\([^\s()]*\))+""")
NUMBER_TOKEN_RE = re.compile(
    r"(?<!\w)(?:(?:up to|at most|at least|more than|less than)\s+)?"
    r"(?:\d{4}-\d{2}-\d{2}|[+\-\u2212]?v?\d+(?:[.,x\u00d7]\d+)*"
    rf"(?:\+|%|\u00b0[cf]|[A-Za-z]+|\s+(?:{UNIT}|%))?)(?!\w)",
    re.I,
)
PROSE_CODE_RE = re.compile(r"(?<![\w-])(?:--[A-Za-z][\w-]*|[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+\b)")
QUOTE_SPAN_RE = re.compile(r"\"([^\"\n]+)\"|\u201c([^\u201c\u201d\n]+)\u201d")
HEDGE_RE = re.compile(
    r"\b(?:may(?!\s+\d)|might|could|can|probably|possibly|perhaps|likely|sometimes|usually|in most cases|tends?\s+to)\b",
    re.I,
)

LIST_MARKER_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
BOLD_BULLET_RE = re.compile(r"^\s*[-*+]\s+\*\*([^*]{1,50}):\*\*\s*(.*)$")
DECORATIVE_HEADING_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\u2190-\u21FF]")
DASH_RE = re.compile(r"\u2014| \u2013 | -- |(?<=\S) - (?=[A-Za-z])")
CURLY_QUOTES_RE = re.compile(r"[\u201c\u201d\u2018\u2019]")
STRAIGHT_QUOTE_RE = re.compile(r"\"[^\"\n]*\"")


@dataclass
class Finding:
    line: int
    rule: str
    message: str
    excerpt: str
    rule_id: str = ""


@dataclass
class ComparisonFinding(Finding):
    side: str = ""


def _scan_blocks(text: str) -> tuple[list[tuple[int, str]], list[tuple[int, str]]]:
    """Keep blank lines for front matter and fenced blocks (supporting nested fences)."""
    prose: list[tuple[int, str]] = []
    fenced: list[tuple[int, str]] = []
    lines = text.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        start = next((i + 1 for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), 0)

    marker = ""
    fence_start = 0
    for i, raw in enumerate(lines[start:], start + 1):
        fence = FENCE_RE.match(raw)
        if marker:
            if fence and fence[1].startswith(marker) and not fence[2].strip():
                fenced.append((fence_start, "\n".join(lines[fence_start:i - 1])))
                marker = ""
        elif fence and not (fence[1][0] == "`" and "`" in fence[2]):
            marker = fence[1]
            fence_start = i
        else:
            prose.append((i, raw.rstrip()))
            continue
        prose.append((i, ""))
    if marker:
        fenced.append((fence_start, "\n".join(lines[fence_start:])))
    return prose, fenced


def _parse_directive_rules(raw: str | None) -> set[str]:
    if not raw or not raw.strip():
        return set()
    return {tok.strip().lower() for tok in re.split(r"[\s,]+", raw.strip()) if tok.strip()}


def parse_suppressions(text: str) -> tuple[dict[int, set[str] | None], list[tuple[int, str]]]:
    """Return ({line_no: None (all rules) or set[str] (named rules)}, [(line_no, unknown_rule)]).

    Directives inside YAML front matter, fenced code blocks, top-level indented code blocks,
    or inline backtick spans are ignored. Adapted from Dodaios/ste80-humanizer v4.1/v4.2 (MIT).
    """
    suppressed: dict[int, set[str] | None] = {}
    unknown: list[tuple[int, str]] = []
    block_all = False
    block_rules: set[str] = set()
    next_line_all = False
    next_line_rules: set[str] = set()
    in_list = False

    for i, line in _scan_blocks(text)[0]:
        stripped = line.strip()
        is_list_item = bool(LIST_MARKER_RE.match(line))
        if not stripped:
            next_line_all = False
            next_line_rules.clear()
            continue
        if not is_list_item and not line.startswith((" ", "\t")):
            in_list = False
        if not is_list_item and not in_list and line.startswith(("    ", "\t")):
            next_line_all = False
            next_line_rules.clear()
            continue
        if is_list_item:
            in_list = True

        cur_next_all = next_line_all
        cur_next_rules = set(next_line_rules)
        next_line_all = False
        next_line_rules.clear()

        scannable = INLINE_CODE_RE.sub(" ", line)
        matches = list(DIRECTIVE_RE.finditer(scannable))
        for m in matches:
            action = m.group(1).lower()
            rules = _parse_directive_rules(m.group(2))
            unknown.extend((i, name) for name in sorted(rules - ALL_RULES))
            if action == "disable":
                if not rules:
                    block_all = True
                else:
                    block_rules.update(rules)
            elif action == "enable":
                if not rules:
                    block_all = False
                    block_rules.clear()
                else:
                    if block_all:
                        block_all = False
                        block_rules = set(ALL_RULES) - rules
                    else:
                        block_rules.difference_update(rules)
            elif action == "disable-next-line":
                if not rules:
                    next_line_all = True
                else:
                    next_line_rules.update(rules)

        if block_all or cur_next_all:
            suppressed[i] = None
        else:
            combined = block_rules | cur_next_rules
            if combined:
                suppressed[i] = set(combined)

    return suppressed, unknown


def _is_suppressed(suppressions: dict[int, set[str] | None], line_no: int, rule: str) -> bool:
    if line_no not in suppressions:
        return False
    entry = suppressions[line_no]
    return entry is None or rule in entry


def _parse_markdown(text: str) -> tuple[list[tuple[int, str]], set[int], list[tuple[int, str]]]:
    """Parse prose lines, heading line numbers, and non-code raw lines."""
    prose: list[tuple[int, str]] = []
    headings: set[int] = set()
    raw_lines: list[tuple[int, str]] = []
    in_list = False
    in_quote = False

    for i, line in _scan_blocks(text)[0]:
        stripped = line.strip()
        is_list_item = bool(LIST_MARKER_RE.match(line))
        if not stripped:
            in_quote = False
            prose.append((i, ""))
            continue

        if not is_list_item and not line.startswith((" ", "\t")):
            in_list = False

        if not is_list_item and not in_list and line.startswith(("    ", "\t")):
            prose.append((i, ""))
            continue

        if DIRECTIVE_RE.fullmatch(stripped):
            in_quote = False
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

        cleaned = INLINE_CODE_RE.sub("CODE", line)
        cleaned = DIRECTIVE_RE.sub("", cleaned)
        cleaned = MD_LINK_RE.sub(r"\1", cleaned)
        cleaned = re.sub(r"\[([^\]]*)\]\[[^\]]*\]", r"\1", cleaned)
        cleaned = BARE_URL_RE.sub("URL", cleaned)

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
    """Return (line_no, raw_line) outside front matter and code blocks."""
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
    """Split at likely sentence boundaries without altering section signs or short labels."""
    result: list[str] = []
    start = 0
    for gap in re.finditer(r"(?<=[.!?:])\s+(?=\S)", paragraph):
        following = paragraph[gap.end()]
        if not (following.isupper() or following.isdigit() or following in "\"'(\u201c"):
            continue
        tail = paragraph[max(0, gap.start() - 6):gap.start()]
        if ABBREVIATION_RE.search(tail) or (following.isdigit() and re.search(r"\bNo\.$", tail)):
            continue
        segment = paragraph[start:gap.start()].strip()
        if segment.endswith(":") and len(WORD_RE.findall(segment)) < 4:
            continue
        result.append(segment)
        start = gap.end()
    if paragraph[start:].strip():
        result.append(paragraph[start:].strip())
    return result


def count_words(sentence: str) -> int:
    s = unicodedata.normalize("NFC", sentence)
    s = re.sub(r"\([^()]*\)", " PAREN ", s)
    s = QUOTE_SPAN_RE.sub(" QUOTE ", s)
    s = SPACED_UNIT_RE.sub("", s)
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
    cleaned = INLINE_CODE_RE.sub("", heading_text)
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


def _extract_fidelity_items(text: str) -> dict[str, list[tuple[int, str, str]]]:
    """Collect (line, value, excerpt) by type for --compare.

    Adapted from Dodaios/ste80-humanizer v4.1/v4.2 (MIT).
    """
    items: dict[str, list[tuple[int, str, str]]] = {
        name: [] for name in ("fenced", "code", "url", "number", "quote", "hedge")
    }
    prose, fenced = _scan_blocks(text)
    for no, block in fenced:
        if block:
            items["fenced"].append((no, block, block.splitlines()[0][:80]))

    for no, line in prose:
        if not line:
            continue
        excerpt = line.strip()[:100]
        for m in INLINE_CODE_RE.finditer(line):
            items["code"].append((no, m[2], excerpt))
        line = INLINE_CODE_RE.sub(" ", line)
        for m in MD_LINK_RE.finditer(line):
            if m[2]:
                items["url"].append((no, m[2], excerpt))
        line = MD_LINK_RE.sub(r"\1", line)
        for m in BARE_URL_RE.finditer(line):
            items["url"].append((no, m[0].rstrip(".,;:!?"), excerpt))
        line = BARE_URL_RE.sub(" ", line)
        for m in PROSE_CODE_RE.finditer(line):
            items["code"].append((no, m[0], excerpt))
        line = PROSE_CODE_RE.sub(" ", line)
        for m in QUOTE_SPAN_RE.finditer(line):
            quote = (m[1] or m[2]).strip()
            if quote:
                items["quote"].append((no, quote, excerpt))

        numbers = re.sub(r"^\s*(?:>\s*)*\d+[.)]\s+", "", line)
        for m in NUMBER_TOKEN_RE.finditer(numbers):
            items["number"].append((no, m[0], excerpt))

        end = None
        for m in HEDGE_RE.finditer(line):
            if m[0] == "May" and re.search(
                r"\b(?:in|by|since|until|during|\d{1,2})\s+$",
                line[max(0, m.start() - 10):m.start()],
                re.I,
            ):
                continue
            if end is None or line[end:m.start()].strip():
                items["hedge"].append((no, m[0].lower(), excerpt))
            end = m.end()
    return items


def _number_key(value: str) -> str:
    """Ignore unit spacing while preserving unit case, signs, and bounds."""
    value = value.replace("\u2212", "-")
    value = re.sub(r"^([a-z]+ [a-z]+)\s+", lambda m: m[1].lower() + " ", value, flags=re.I)
    if value.startswith("at most "):
        value = "up to " + value[len("at most "):]
    return SPACED_UNIT_RE.sub(lambda m: m[0].lstrip(), value)


def _unmatched(items, other, key=str):
    """Match each occurrence once, in any order. Report exact source text."""
    remaining = Counter(key(value) for _, value, _ in other)
    for no, value, excerpt in items:
        token = key(value)
        if remaining[token]:
            remaining[token] -= 1
        else:
            yield no, value, excerpt


def _differences(source: dict, other: dict, *, added: bool) -> list[Finding]:
    messages = {
        "fenced": "fenced code block",
        "code": "code `{}`",
        "url": "URL or link target '{}'",
        "number": "number '{}'",
        "quote": 'quoted text "{}"',
    }
    findings: list[Finding] = []
    for kind, label in messages.items():
        rule = "fidelity-code" if kind == "fenced" else f"fidelity-{kind}"
        key = _number_key if kind == "number" else str
        for no, value, excerpt in _unmatched(source[kind], other[kind], key):
            item = label.format(value[:100])
            change = "added in rewrite" if added else "from original missing or altered in rewrite"
            findings.append(Finding(no, rule, f"{item} {change}", excerpt, "Fidelity"))

    if not added:
        lost = [x for x in _unmatched(source["hedge"], other["hedge"]) if x[1] != "can"]
        replacements = sum(1 for _ in _unmatched(other["hedge"], source["hedge"]))
        for no, hedge, excerpt in lost[replacements:]:
            msg = f"possible loss of uncertainty ('{hedge}'). Check the strength of the claim"
            findings.append(Finding(no, "fidelity-certainty", msg, excerpt, "Fidelity"))

    return sorted(findings, key=lambda x: (x.line, x.rule))


def compare_texts(original: str, rewrite: str, *, check_additions: bool = False) -> list[Finding]:
    """Compare ORIGINAL and REWRITE for dropped (and optionally added) facts and literals."""
    orig = _extract_fidelity_items(original)
    rew = _extract_fidelity_items(rewrite)
    missing = _differences(orig, rew, added=False)
    if not check_additions:
        return missing
    added = _differences(rew, orig, added=True)
    return [
        ComparisonFinding(f.line, f.rule, f.message, f.excerpt, f.rule_id, side)
        for side, group in (("original", missing), ("rewrite", added))
        for f in group
    ]


def check(
    text: str,
    strict: bool = False,
    terse: bool = False,
    check_quotes: bool = False,
    select: set[str] | None = None,
    ignore: set[str] | None = None,
) -> list[Finding]:
    if strict and terse:
        raise ValueError("strict and terse cannot both be True")
    f: list[Finding] = []
    suppressions, unknown_directive_rules = parse_suppressions(text)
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
        raw_no_code = INLINE_CODE_RE.sub("CODE", raw_line)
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
        raw_no_code = INLINE_CODE_RE.sub("CODE", raw_line)
        if CURLY_QUOTES_RE.search(raw_no_code):
            f.append(Finding(no, "curly-quotes", "curly quotes: use straight quotes in Markdown and code", line.strip()[:100], f"{SEC}21"))

        normalized = line.replace("\u2019", "'").replace("\u2018", "'")
        scan_line = normalized if check_quotes else mask_straight_quotes(normalized)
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

    filtered: list[Finding] = []
    for item in f:
        if select is not None and item.rule not in select:
            continue
        if ignore is not None and item.rule in ignore:
            continue
        if _is_suppressed(suppressions, item.line, item.rule):
            continue
        filtered.append(item)

    if (select is None or "directive" in select) and (ignore is None or "directive" not in ignore):
        for no, name in unknown_directive_rules:
            filtered.append(Finding(no, "directive", f"unknown rule '{name}' in ste-check comment (see --list-rules)", name, "directive"))

    filtered.sort(key=lambda x: (x.line, x.rule_id, x.rule))
    return filtered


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


def _parse_cli_rules(values: list[str], flag_name: str, ap: argparse.ArgumentParser) -> set[str]:
    rules: set[str] = set()
    for chunk in values:
        for item in chunk.split(","):
            name = item.strip().lower()
            if name:
                rules.add(name)
    unknown = sorted(rules - ALL_RULES)
    if unknown:
        ap.error(f"unknown rule(s) in {flag_name}: {', '.join(unknown)} (run --list-rules to see valid names)")
    return rules


def _read_input(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Heuristic linter for AI tells and STE-style English (not a compliance checker, not an AI detector).")
    ap.add_argument("files", nargs="*", help="files to check, or - for stdin")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--strict", action="store_true", help="strict mode: exact limits, more word rules")
    mode.add_argument("--terse", action="store_true", help="terse mode: 18-word sentence cap and weak-intensifier checks")
    ap.add_argument("--check-quotes", action="store_true", help="also run style and swap rules inside straight double quotes")
    ap.add_argument("--select", action="append", default=[], metavar="RULES", help="comma-separated rule names to run (repeatable)")
    ap.add_argument("--ignore", action="append", default=[], metavar="RULES", help="comma-separated rule names to skip (repeatable)")
    ap.add_argument("--max-findings", type=int, default=0, metavar="N", help="exit 0 unless total findings exceed N (default 0)")
    ap.add_argument("--list-rules", action="store_true", help="print all supported rule names and exit")
    ap.add_argument(
        "--compare",
        nargs=2,
        metavar=("ORIGINAL", "REWRITE"),
        help="compare original and rewritten files for dropped numbers, code, URLs, quotes, or uncertainty",
    )
    ap.add_argument(
        "--check-additions",
        action="store_true",
        help="with --compare, also flag new numbers, code, URLs, and quotes in the rewrite",
    )
    ap.add_argument("--json", action="store_true", help="output JSON")
    args = ap.parse_args(argv)

    if args.list_rules:
        names = sorted(ALL_RULES)
        if args.json:
            print(json.dumps(names, indent=2))
        else:
            for name in names:
                print(name)
        return 0

    if args.max_findings < 0:
        ap.error("--max-findings must be a non-negative integer")

    if args.check_additions and not args.compare:
        ap.error("--check-additions requires --compare")
    if args.compare and args.files:
        ap.error("--compare cannot be combined with positional files")
    if not args.compare and not args.files:
        ap.error("the following arguments are required: files")

    select = _parse_cli_rules(args.select, "--select", ap) if args.select else None
    ignore = _parse_cli_rules(args.ignore, "--ignore", ap) if args.ignore else None

    def read(path: str) -> str:
        try:
            return _read_input(path)
        except (OSError, UnicodeDecodeError) as exc:
            ap.error(f"cannot read {path}: {exc}")

    if args.compare:
        orig_path, rew_path = args.compare
        if orig_path == "-" and rew_path == "-":
            ap.error("cannot read both ORIGINAL and REWRITE from stdin")
        orig_text = read(orig_path)
        rew_text = read(rew_path)
        findings = [
            x for x in compare_texts(orig_text, rew_text, check_additions=args.check_additions)
            if (select is None or x.rule in select) and (ignore is None or x.rule not in ignore)
        ]
        orig_stats = summary(orig_text)
        rew_stats = summary(rew_text)
        if args.json:
            payload = {
                "original": orig_path,
                "rewrite": rew_path,
                "original_stats": orig_stats,
                "rewrite_stats": rew_stats,
                "findings": [asdict(x) for x in findings],
            }
            print(json.dumps(payload, indent=2))
        else:
            print(
                f"compare {orig_path} -> {rew_path}: {len(findings)} finding(s) | "
                f"original {orig_stats['sentences']} sentences, rewrite {rew_stats['sentences']} sentences"
            )
            for x in findings:
                location = f"{x.side}:{x.line}" if isinstance(x, ComparisonFinding) else f"{x.line:>4}"
                print(f"  {location}  {x.rule:<18} {x.message}")
        return 1 if len(findings) > args.max_findings else 0

    total = 0
    report = []
    for path in args.files:
        text = read(path)
        findings = check(
            text,
            strict=args.strict,
            terse=args.terse,
            check_quotes=args.check_quotes,
            select=select,
            ignore=ignore,
        )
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
    return 1 if total > args.max_findings else 0


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout):
        reconfigure = getattr(stream, "reconfigure", None)
        if stream is not None and not stream.isatty() and callable(reconfigure):
            reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
