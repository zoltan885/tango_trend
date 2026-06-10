import math

ENG_PREFIXES = {
    -12: "p",
    -9:  "n",
    -6:  "µ",
    -3:  "m",
     0:  "",
     3:  "k",
     6:  "M",
     9:  "G",
    12:  "T",
}

def format_value(value, unit=None):
    if value == 0:
        text = "0"
    abs_value = abs(value)
    if 1e-3 <= abs_value < 1e4:
        text = f"{value:.5g}"
    exponent = int(math.floor(math.log10(abs_value)) / 3) * 3
    exponent = max(min(exponent, 12),-12,)
    scaled = value / (10 ** exponent)
    prefix = ENG_PREFIXES.get(exponent, f"e{exponent}",)
    text = f"{scaled:.5g} {prefix}"
    if unit:
        text += unit
    return text