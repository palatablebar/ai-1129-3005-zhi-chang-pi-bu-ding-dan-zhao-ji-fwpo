import re
from unicodedata import category, normalize

from .contracts import SearchTerm

SEPARATORS = re.compile(r"[^\W_]+", re.UNICODE)


def surface(source):
    offsets = []
    tokens = []
    left = 0
    size = len(source)
    while left < size:
        right = left + 1
        for char in source[right:]:
            if not category(char).startswith("M"):
                break
            right += 1
        converted = normalize("NFKC", source[left:right]).casefold()
        tokens.append(converted)
        offsets += [(left, right)] * len(converted)
        left = right
    return "".join(tokens), offsets


def segments(source):
    text, offsets = surface(source)
    for match in SEPARATORS.finditer(text):
        yield SearchTerm(
            match.group(), offsets[match.start()][0], offsets[match.end() - 1][1]
        )


def distinct(terms):
    unique = {}
    for term in terms:
        unique.setdefault(term.key, term)
    return tuple(unique.values())


def interpret(source):
    out = []
    for segment in segments(source):
        out.append(segment)
        match = re.fullmatch(r"([a-z]+[- ]?)?(\d+)(cm|kw|号|点|mm|kg|%)?", segment.key)
        if not match:
            continue
        magnitude = str(int(match[2]))
        if match[3] or match[1] or magnitude != segment.key:
            out.append(SearchTerm(magnitude, segment.start, segment.stop, True))
        if match[1]:
            out.append(SearchTerm(match[1].strip(), segment.start, segment.stop, True))
    return distinct(out)
