"""Lectura y escritura mínima de expresiones S de KiCad."""
import re


class Q(str):
    """Cadena que va entre comillas."""


def parse(text):
    root = []
    stack = [root]
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)', text):
        if m.group(2) == "(":
            node = []
            stack[-1].append(node)
            stack.append(node)
        elif m.group(2) == ")":
            stack.pop()
        elif m.group(1) is not None:
            stack[-1].append(Q(m.group(1)))
        else:
            stack[-1].append(m.group(3))
    return root[0]


def dump(node, level=0):
    if isinstance(node, Q):
        return f'"{node}"'
    if not isinstance(node, list):
        return str(node)
    out = "("
    simple = True
    for i, c in enumerate(node):
        if isinstance(c, list):
            simple = False
            out += "\n" + "\t" * (level + 1) + dump(c, level + 1)
        else:
            out += (" " if i else "") + dump(c)
    return out + ("" if simple else "\n" + "\t" * level) + ")"
