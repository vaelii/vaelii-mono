"""One hb-shape invocation, shared by every test."""

import json
import subprocess

HB_SHAPE = "hb-shape"


def shape_json(font, text, features=None, size=None, variations=None):
    command = [HB_SHAPE, "--output-format=json"]
    if features:
        command.append(f"--features={features}")
    if size is not None:
        command.append(f"--font-size={size}")
    if variations:
        command.append(f"--variations={variations}")
    command += ["--", str(font), text]
    return json.loads(subprocess.check_output(command, text=True))


def shape(font, text, features=None, size=None):
    """The glyph names and advances of `text` in `font`."""
    return [
        (glyph["g"], glyph["ax"])
        for glyph in shape_json(font, text, features=features, size=size)
    ]
