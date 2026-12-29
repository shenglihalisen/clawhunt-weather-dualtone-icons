#!/usr/bin/env python
"""Generate deterministic dual-tone filled weather icon geometry (24x24)."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "inputs", "data", "icons.json")


def num(x):
    v = float(x)
    return int(v) if v.is_integer() else v


def cloud(x, y, w, role="p"):
    """Rounded cloud silhouette; (x,y) is top-left of the base band."""
    s = w / 16.0
    d = ("M%s %s C%s %s %s %s %s %s C%s %s %s %s %s %s C%s %s %s %s %s %s "
         "C%s %s %s %s %s %s L%s %s Z") % (
        num(x + 3 * s), num(y + 9 * s),
        num(x + 1 * s), num(y + 9 * s), num(x), num(y + 6 * s), num(x + 2 * s), num(y + 4.5 * s),
        num(x + 2 * s), num(y + 1 * s), num(x + 6 * s), num(y), num(x + 8 * s), num(y + 2.5 * s),
        num(x + 10 * s), num(y + 0.5 * s), num(x + 14 * s), num(y + 2 * s), num(x + 14 * s), num(y + 5 * s),
        num(x + 16 * s), num(y + 6 * s), num(x + 16 * s), num(y + 9 * s), num(x + 13 * s), num(y + 9 * s),
        num(x + 3 * s), num(y + 9 * s))
    return ("path", d, role)


def sun(cx, cy, r, role="a"):
    return [("circle", str(cx), str(cy), str(r), role),
            ("path", "M%s %s L%s %s M%s %s L%s %s M%s %s L%s %s M%s %s L%s %s" % (
                cx, cy - r - 2.5, cx, cy - r - 0.8,
                cx, cy + r + 0.8, cx, cy + r + 2.5,
                cx - r - 2.5, cy, cx - r - 0.8, cy,
                cx + r + 0.8, cy, cx + r + 2.5, cy), "s")]


def drop(x, y, role="a"):
    return ("path", "M%s %s C%s %s %s %s %s %s C%s %s %s %s %s %s Z" % (
        num(x), num(y), num(x + 1), num(y + 2.5), num(x + 2.5), num(y + 4), num(x), num(y + 4),
        num(x - 2.5), num(y + 4), num(x - 1), num(y + 2.5), num(x), num(y)), role)


ICON_ROWS = [
    # ---------------- 晴空 Clear ----------------
    ("sunny", "晴", "晴空", [("circle", "12", "12", "5.2", "a")] + sun(12, 12, 5.2)[1:] + [("circle", "12", "12", "2", "d")]),
    ("partly", "晴间多云", "晴空", [("circle", "8.5", "8.5", "3.6", "a"), cloud(6, 11, 14, "p"), ("circle", "4", "5", "0.8", "d")]),
    ("moon", "月夜", "晴空", [
        ("path", "M15.5 4.2 A8.2 8.2 0 1 0 19.8 16.2 A6.8 6.8 0 1 1 15.5 4.2 Z", "a"),
        ("circle", "19.5", "5.5", "1", "d"), ("circle", "5", "5", "0.8", "d")]),
    ("crescent-night", "新月", "晴空", [
        ("path", "M12 4 A8 8 0 1 0 20 12 A6 6 0 1 1 12 4 Z", "p"),
        ("circle", "18.5", "6", "1.2", "a"), ("circle", "20.5", "11", "0.8", "d")]),
    ("starry-night", "星夜", "晴空", [
        ("path", "M4 19 A8 8 0 0 1 20 19 Z", "p"),
        ("path", "M12 4 L13 7.5 L16.5 8.5 L13 9.5 L12 13 L11 9.5 L7.5 8.5 L11 7.5 Z", "a"),
        ("circle", "18.5", "6", "0.9", "d")]),
    ("sunrise", "日出", "晴空", [
        ("path", "M7 17 A5 5 0 0 1 17 17 Z", "a"),
        ("path", "M3 17 L21 17", "p"), ("line", "12 4 L12 7", "s"),
        ("line", "5.5 9 L7.5 10.5 M18.5 9 L16.5 10.5", "s")]),

    # ---------------- 云层 Clouds ----------------
    ("cloud", "云", "云层", [cloud(4, 7, 16, "p"), ("line", "7 19 L17 19", "s"), ("circle", "18", "5", "1", "a")]),
    ("overcast", "阴", "云层", [cloud(4, 5, 14, "s"), cloud(7, 11, 13, "p"), ("circle", "19", "5", "0.9", "a")]),
    ("stratus", "层云", "云层", [
        ("path", "M3 9 L21 9 C21 7 17 7 15 8 C13 6 8 6 6 8 C4 8 3 8 3 9 Z", "p"),
        ("path", "M4 15 L20 15 C20 13 17 13 15 14 C13 12 8 12 6 14 C5 14 4 14 4 15 Z", "a"),
        ("line", "6 20 L18 20", "s")]),
    ("cumulus", "积云", "云层", [cloud(4, 8, 16, "p"), ("circle", "12", "4", "3", "a"), ("line", "6 20 L18 20", "s")]),
    ("cirrus", "卷云", "云层", [
        ("path", "M3 8 C7 5 12 6 16 8 C18 9 20 8 21 7", "p"),
        ("path", "M4 13 C8 10 13 11 17 13 C19 14 20 13 21 12", "a"),
        ("path", "M5 18 C9 16 14 16 18 18", "s")]),
    ("fog", "雾", "云层", [cloud(4, 5, 16, "p"),
        ("line", "4 17 L20 17 M6 20 L18 20", "a"), ("line", "8 22 L16 22", "s")]),

    # ---------------- 降水 Precipitation ----------------
    ("drizzle", "小雨", "降水", [cloud(4, 4, 16, "p"), drop(8, 15), drop(12, 17), drop(16, 15)]),
    ("rain", "中雨", "降水", [cloud(4, 4, 16, "p"), drop(8, 15), drop(12, 15), drop(16, 15), drop(10, 19), drop(14, 19)]),
    ("downpour", "暴雨", "降水", [cloud(4, 3, 16, "p"), drop(7, 14), drop(11, 14), drop(15, 14), drop(19, 14), drop(12, 18)]),
    ("showers", "阵雨", "降水", [cloud(5, 4, 13, "p"), ("circle", "18", "7", "2.5", "a"), drop(10, 15), drop(15, 17)]),
    ("thunder", "雷暴", "降水", [cloud(4, 3, 16, "p"),
        ("path", "M13 13 L9 18 L12 18 L10 22 L16 16 L13 16 Z", "a"), ("circle", "6", "19", "0.9", "d")]),
    ("hail", "冰雹", "降水", [cloud(4, 4, 16, "p"),
        ("circle", "8", "17", "1.3", "a"), ("circle", "13", "19", "1.3", "a"), ("circle", "18", "16.5", "1.3", "a")]),

    # ---------------- 风雪 Wind & Snow ----------------
    ("snow", "雪", "风雪", [cloud(4, 4, 16, "p"),
        ("path", "M8 16 L8 20 M6 18 L10 18 M7 17 L9 19 M9 17 L7 19", "a"),
        ("path", "M16 16 L16 20 M14 18 L18 18 M15 17 L17 19 M17 17 L15 19", "a")]),
    ("sleet", "雨夹雪", "风雪", [cloud(4, 4, 16, "p"), drop(8, 15),
        ("path", "M16 16 L16 20 M14 18 L18 18 M15 17 L17 19 M17 17 L15 19", "a")]),
    ("wind", "风", "风雪", [
        ("path", "M3 9 L15 9 C18 9 19 6 16 5 C14 4 12 5 12 6", "p"),
        ("path", "M3 14 L19 14 C22 14 22 11 19 11", "a"),
        ("path", "M3 19 L13 19 C15 19 16 17 14 16", "s")]),
    ("typhoon", "台风", "风雪", [
        ("circle", "12", "12", "2.2", "d"),
        ("path", "M12 4 C18 4 21 9 19 14 C17 19 11 20 6 17", "p"),
        ("path", "M12 20 C6 20 3 15 5 10 C7 5 13 4 18 7", "a")]),
    ("dust", "沙尘", "风雪", [
        ("path", "M3 8 L16 8 C18 8 19 6 17 5", "p"),
        ("path", "M3 13 L20 13", "a"),
        ("circle", "7", "18", "0.9", "d"), ("circle", "12", "19", "0.9", "d"), ("circle", "17", "18", "0.9", "d")]),
    ("rainbow", "彩虹", "风雪", [
        ("path", "M3 18 A9 9 0 0 1 21 18", "a"),
        ("path", "M6 18 A6 6 0 0 1 18 18", "p"),
        cloud(4, 14, 7, "s")]),
]

GROUPS = ["晴空", "云层", "降水", "风雪"]
PALETTE = {
    "dark": {"bg": "#0e1726", "panel": "#16233a", "primary": "#bcd8f5", "secondary": "#6f92ba", "accent": "#ffcf6b", "grid": "#29405e"},
    "light": {"bg": "#f2f7fc", "panel": "#ffffff", "primary": "#2a5b8a", "secondary": "#7ba3c7", "accent": "#e89b22", "grid": "#d7e5f2"},
}


def prim_to_obj(p):
    k = p[0]
    if k == "line":
        if any(ch.isalpha() for ch in p[1]):
            return {"t": "path", "d": "M" + p[1], "r": p[2]}
        vals = p[1].split()
        return {"t": "line", "x1": num(vals[0]), "y1": num(vals[1]), "x2": num(vals[2]), "y2": num(vals[3]), "r": p[2]}
    if k == "circle":
        return {"t": "circle", "cx": num(p[1]), "cy": num(p[2]), "rad": num(p[3]), "r": p[4]}
    if k == "ellipse":
        return {"t": "ellipse", "cx": num(p[1]), "cy": num(p[2]), "rx": num(p[3]), "ry": num(p[4]), "r": p[5]}
    if k == "rect":
        return {"t": "rect", "x": num(p[1]), "y": num(p[2]), "w": num(p[3]), "h": num(p[4]), "rx": num(p[5]), "r": p[6]}
    if k == "path":
        return {"t": "path", "d": p[1], "r": p[2]}
    raise ValueError("unknown primitive " + k)


def main():
    icons = [{"id": cid, "name": name, "group": group, "prims": [prim_to_obj(p) for p in prims]}
             for cid, name, group, prims in ICON_ROWS]
    data = {"system": "weather-dualtone-icons", "version": "1.0.0", "grid": 24, "stroke": 1.5,
            "linecap": "round", "linejoin": "round", "padding": 2, "groups": GROUPS,
            "palette": PALETTE, "icons": icons}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("generated %d icons -> %s" % (len(icons), OUT))


if __name__ == "__main__":
    main()
