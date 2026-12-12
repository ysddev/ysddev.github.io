"""Фрагменты главной с data-i: точные границы элемента с учётом вложенных тегов."""
import re

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
OPEN_RE = re.compile(r'<([a-zA-Z][a-zA-Z0-9-]*)\b[^>]*?\sdata-i="([^"]+)"[^>]*>')
TAG_RE = re.compile(r'<(/?)([a-zA-Z][a-zA-Z0-9-]*)\b[^>]*?(/?)>')


def body_range(s, open_end, tag):
    """Позиции начала и конца содержимого элемента, открытого тегом tag (open_end — сразу после '>')."""
    depth = 1
    for m in TAG_RE.finditer(s, open_end):
        name = m.group(2).lower()
        if name != tag.lower() or name in VOID or m.group(3):
            continue
        if m.group(1):
            depth -= 1
            if depth == 0:
                return open_end, m.start()
        else:
            depth += 1
    raise ValueError('no close for ' + tag)


def fragments(s, start=0, end=None):
    """[(key, inner_start, inner_end)] для всех data-i в s[start:end], без скриптов."""
    end = len(s) if end is None else end
    out = []
    # не трогаем содержимое <script> (там шаблоны с data-i)
    scripts = [(m.start(), m.end()) for m in re.finditer(r'<script\b.*?</script>', s, re.S)]
    in_script = lambda p: any(a <= p < b for a, b in scripts)
    for m in OPEN_RE.finditer(s, start, end):
        if in_script(m.start()):
            continue
        a, b = body_range(s, m.end(), m.group(1))
        out.append((m.group(2), a, b))
    return out
