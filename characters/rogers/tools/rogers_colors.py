"""Rogers color mappings.

yaru_remap: Yaru original -> Rogers, keeping each hue's MEANING. The accent greens and teals become the main color, orange and
yellow (warnings, Ubuntu orange) the warm one, blues and purples (links, info) the cool one, reds stay red, greys turn into the background family.
"""
import colorsys, re

# hue, lowest and highest lightness, lowest and highest saturation / hue, added lightness, lowest and highest saturation / hue, (lightness factor,) saturation
ACCENT, WARM, COOL, RED, DARK, LIGHT = (355, 0.3, 0.6, 0.48, 0.64), (37, 0.03, 0.48, 0.72), (214, 0.06, 0.46, 0.7), (5, 0.04, 0.6, 0.78), (220, 0.84, 0.38), (42, 0.2)


def _hls(h, l, s): return tuple(round(v * 255) for v in colorsys.hls_to_rgb(h / 360, max(0, min(1, l)), max(0, min(1, s))))


def yaru_remap(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255); d = h * 360
    if s < 0.12 or l < 0.04 or l > 0.97:                       # neutral
        return _hls(DARK[0], l * DARK[1], DARK[2]) if l < 0.5 else _hls(LIGHT[0], 0.66 + (l - 0.5) * 0.6, LIGHT[1])   # never pure white
    if 80 <= d < 200: return _hls(ACCENT[0], min(max(l, ACCENT[1]), ACCENT[2]), min(max(s, ACCENT[3]), ACCENT[4]))
    hue, up, lo, hi = WARM if 10 <= d < 80 else COOL if 200 <= d < 330 else RED
    return _hls(hue, min(l + up, 0.82 if hue != RED[0] else 0.66), min(max(s, lo), hi))


HEX = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
RGBFN = re.compile(r"(rgba?)\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*((?:,[^)]*)?)\)")
ESC = re.compile(r"\b([34]8);2;(\d+);(\d+);(\d+)")


def map_text(text, fn):
    def hx(m):
        v = m.group(1); v = "".join(c * 2 for c in v) if len(v) == 3 else v
        r, g, b = (int(v[i:i + 2], 16) for i in (0, 2, 4)); out = "#%02x%02x%02x" % fn(r, g, b)
        return out.upper() if m.group(1).isupper() and any(c.isalpha() for c in m.group(1)) else out
    text = HEX.sub(hx, text)
    text = RGBFN.sub(lambda m: "%s(%d, %d, %d%s)" % ((m.group(1),) + fn(int(m.group(2)), int(m.group(3)), int(m.group(4))) + (m.group(5),)), text)
    return ESC.sub(lambda m: "%s;2;%d;%d;%d" % ((m.group(1),) + fn(int(m.group(2)), int(m.group(3)), int(m.group(4)))), text)


if __name__ == "__main__":   # self-check: three Yaru colors that mean different things stay apart
    assert len({yaru_remap(0x30, 0x8e, 0x63), yaru_remap(0xe9, 0x54, 0x20), yaru_remap(0x35, 0x84, 0xe4)}) == 3
    print("ok")
