"""Shared glyph data for the generators, specimen cards and tests."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MASTER_PATHS = [
    ROOT / "sources/Roman/Masters/master_0/VaeliiMono_ExtraLight.ufo",
    ROOT / "sources/Roman/Masters/master_2/VaeliiMono_Black.ufo",
    ROOT / "sources/Italic/Masters/master_0/VaeliiMono_ExtraLight-Italic.ufo",
    ROOT / "sources/Italic/Masters/master_2/VaeliiMono_Black-Italic.ufo",
]

# The seven user-space weights and their STAT policy:
# (nominal value, range minimum, range maximum, STAT flags, weight name).
WEIGHTS = [
    (200, 200, 299, 0, "ExtraLight"),
    (300, 300, 399, 0, "Light"),
    (400, 400, 499, 0x2, "Regular"),
    (500, 500, 599, 0, "Medium"),
    (600, 600, 699, 0, "Semibold"),
    (700, 700, 799, 0, "Bold"),
    (900, 800, 900, 0, "Black"),
]

# PANOSE bWeight per weight name; Medium shares Regular's 5.
PANOSE = {
    "ExtraLight": 3,
    "Light": 4,
    "Regular": 5,
    "Medium": 5,
    "Semibold": 6,
    "Bold": 7,
    "Black": 8,
}

BADGES = [
    ("badge_circle", 0xE100),
    ("badge_circle_open", 0xE101),
    ("badge_square", 0xE102),
    ("badge_square_open", 0xE103),
    ("badge_diamond", 0xE104),
    ("badge_diamond_open", 0xE105),
    ("badge_circle_bar", 0xE106),
    ("badge_circle_bar_open", 0xE107),
    ("badge_diamond_bar", 0xE108),
    ("badge_diamond_bar_open", 0xE109),
    ("badge_square_dot", 0xE10A),
    ("badge_square_dot_open", 0xE10B),
    ("badge_square_split", 0xE10C),
    ("badge_square_split_open", 0xE10D),
    ("badge_square_split_dot", 0xE10E),
    ("badge_square_split_dot_open", 0xE10F),
]

SPLITS = {
    "badge_square_split": ("badge_square_split_left", "badge_square_split_right"),
    "badge_square_split_open": (
        "badge_square_split_open_left",
        "badge_square_split_open_right",
    ),
    "badge_square_split_dot": (
        "badge_square_split_dot_left",
        "badge_square_split_dot_right",
    ),
    "badge_square_split_dot_open": (
        "badge_square_split_dot_open_left",
        "badge_square_split_dot_open_right",
    ),
}
