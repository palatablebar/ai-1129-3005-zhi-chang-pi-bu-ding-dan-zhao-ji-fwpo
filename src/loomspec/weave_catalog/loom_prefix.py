from collections import Counter
from math import log, log1p, sqrt
from .contracts import LoomHit, weave_catalog_make_channel
from .field_signal import context_channel
from ..weave_order.service import segments


def weave_catalog_keywords(text):
    return {term.key for term in segments(text)}


def weave_catalog_query_coverage(terms, records):
    wanted = {term.key for term in terms if not term.derived}
    return (
        {
            row.loom_id: len(
                weave_catalog_keywords(row.fabric_specification).intersection(wanted)
            )
            / len(wanted)
            for row in records
        }
        if wanted
        else {}
    )


def weave_catalog_merge_ranks(channels, offset=12):
    if type(offset) is not int or offset <= 0:
        raise ValueError("融合平滑参数必须为正整数")
    tallies = Counter()
    origins = {}
    for alias, stream in channels.items():
        ranks = {}
        known = set()
        for number, document in enumerate(stream, start=1):
            if document.id in known:
                raise ValueError(f"{alias} 存在重复项")
            known.add(document.id)
            slot = ranks.setdefault(document.score, number)
            tallies[document.id] += 1 / (offset + slot)
            origins.setdefault(document.id, []).append((alias, slot))
    return {item: (score, tuple(origins[item])) for item, score in tallies.items()}


def collect_weave_catalog(weave_order, loom_shift_rows):
    terms = weave_order.terms
    if not loom_shift_rows or not terms:
        return ()
    keys = {item.key for item in terms}
    indexed = {item.loom_id: item for item in loom_shift_rows}
    main = score_weave_catalog(keys, loom_shift_rows)
    cover = weave_catalog_query_coverage(terms, loom_shift_rows)
    field = dict(context_channel(weave_order, loom_shift_rows))
    signals = {"前缀与编号": main, "必要词覆盖": cover, "接经余量": field}
    filtered = {
        key: weave_catalog_make_channel(items) for key, items in signals.items()
    }
    fused = weave_catalog_merge_ranks(filtered)
    matches = []
    for code, (score, ranks) in sorted(
        fused.items(), key=lambda pair: (-pair[1][0], pair[0])
    ):
        row = indexed[code]
        common = keys & weave_catalog_keywords(
            row.fabric_specification + " " + row.machine_label
        )
        observed = tuple((label, signals[label][code]) for label, _ in ranks)
        matches.append(LoomHit(row, score, ranks, tuple(sorted(common)), observed))
    return tuple(matches)


def token_match(query, word):
    if query == word:
        return 2.0
    if min(len(query), len(word)) >= 2 and word.startswith(query):
        return len(query) / len(word)
    return 0.0


def score_weave_catalog(keys, records):
    scores = {}
    for record in records:
        structured = weave_catalog_keywords(record.fabric_specification)
        ids = weave_catalog_keywords(record.loom_id) | weave_catalog_keywords(
            record.machine_label
        )
        for key in sorted(keys):
            strongest = max((token_match(key, word) for word in structured), default=0)
            asset = max((token_match(key, word) for word in ids), default=0)
            scores[record.loom_id] = scores.get(record.loom_id, 0) + max(
                strongest, 1.2 * asset
            )
    return scores
