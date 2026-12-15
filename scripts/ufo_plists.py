"""Insert glyph entries into a UFO's contents.plist and lib.plist."""

CONTENTS_ENTRY = "\t\t<key>{name}</key>\n\t\t<string>{name}.glif</string>\n"
GLYPH_ORDER_KEY = "<key>public.glyphOrder</key>"
GLYPH_ORDER_ITEM = "\t\t\t<string>{name}</string>\n"
PSN_KEY = "<key>public.postscriptNames</key>"
PSN_ITEM = "      <key>{name}</key>\n      <string>{ps_name}</string>\n"


def add_to_contents(contents_path, name):
    text = contents_path.read_text(encoding="utf-8")
    if f"<key>{name}</key>" in text:
        return False
    closing = text.rindex("</dict>")
    text = text[:closing] + CONTENTS_ENTRY.format(name=name) + text[closing:]
    contents_path.write_text(text, encoding="utf-8")
    return True


def add_to_glyph_order(lib_path, name):
    text = lib_path.read_text(encoding="utf-8")
    key_start = text.index(GLYPH_ORDER_KEY)
    array_end = text.index("</array>", key_start)
    if f"<string>{name}</string>" in text[key_start:array_end]:
        return False
    line_start = text.rfind("\n", key_start, array_end) + 1
    text = text[:line_start] + GLYPH_ORDER_ITEM.format(name=name) + text[line_start:]
    lib_path.write_text(text, encoding="utf-8")
    return True


def add_postscript_name(lib_path, name, ps_name):
    text = lib_path.read_text(encoding="utf-8")
    key_start = text.index(PSN_KEY)
    dict_start = text.index("<dict>", key_start)
    dict_end = text.index("</dict>", dict_start)
    if f"<key>{name}</key>" in text[dict_start:dict_end]:
        return False
    line_start = text.rfind("\n", dict_start, dict_end) + 1
    text = (
        text[:line_start]
        + PSN_ITEM.format(name=name, ps_name=ps_name)
        + text[line_start:]
    )
    lib_path.write_text(text, encoding="utf-8")
    return True
