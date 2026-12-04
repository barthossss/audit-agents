#!/usr/bin/env python3
"""WCAG 2.2 contrast ratio between two CSS colors.

    contraste.py <couleur-texte> <couleur-fond> [--focus]
"""
import re
import sys

NAMED = {"black": "#000000", "white": "#ffffff", "red": "#ff0000", "green": "#008000", "blue": "#0000ff",
         "gray": "#808080", "grey": "#808080", "silver": "#c0c0c0", "yellow": "#ffff00", "orange": "#ffa500",
         "navy": "#000080", "maroon": "#800000", "purple": "#800080", "teal": "#008080", "lime": "#00ff00",
         "aqua": "#00ffff", "fuchsia": "#ff00ff", "olive": "#808000", "darkgray": "#a9a9a9", "lightgray": "#d3d3d3",
         "lightgrey": "#d3d3d3", "darkgrey": "#a9a9a9", "whitesmoke": "#f5f5f5", "gainsboro": "#dcdcdc"}


def parse(c: str):
    """Returns (r, g, b, a) with r, g, b in 0..255 and a in 0..1."""
    c = NAMED.get(c.strip().lower(), c.strip())
    m = re.fullmatch(r"#([0-9a-fA-F]{3,8})", c)
    if m:
        h = m.group(1)
        if len(h) in (3, 4):
            h = "".join(ch * 2 for ch in h)
        if len(h) not in (6, 8):
            raise ValueError(c)
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a
    m = re.fullmatch(r"rgba?\(\s*([\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)(?:[\s,/]+([\d.]+%?))?\s*\)", c)
    if m:
        a = m.group(4)
        a = 1.0 if a is None else (float(a[:-1]) / 100 if a.endswith("%") else float(a))
        return float(m.group(1)), float(m.group(2)), float(m.group(3)), a
    raise ValueError(f"couleur non reconnue : {c}")


def over(fg, bg):
    """Alpha-composite fg over an opaque bg."""
    a = fg[3]
    return tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3)) + (1.0,)


def luminance(rgb):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(fg, bg) -> float:
    bg = over(bg, (255, 255, 255, 1.0)) if bg[3] < 1 else bg
    fg = over(fg, bg) if fg[3] < 1 else fg
    l1, l2 = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        return 2
    r = ratio(parse(args[0]), parse(args[1]))
    print(f"Contraste {args[0]} sur {args[1]} : {r:.2f}:1")
    checks = [("composant / focus (3:1)", 3.0)] if "--focus" in argv else [("texte normal (4,5:1)", 4.5), ("gros texte (3:1)", 3.0)]
    for label, seuil in checks:
        print(f"  {'✔' if r >= seuil else '✘'} {label}")
    return 0 if r >= checks[0][1] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
