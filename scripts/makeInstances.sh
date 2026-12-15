#!/usr/bin/env bash

set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null && pwd )"
ROOT="$( cd "$DIR/.." && pwd )"
[ -d "$ROOT/.venv/bin" ] && PATH="$ROOT/.venv/bin:$PATH"

# Rebuild the instance UFOs from scratch so glyphs removed from the masters
# do not survive in the instances.
rm -rf "$ROOT/sources/Roman/Instances"/*/font.ufo
rm -rf "$ROOT/sources/Italic/Instances"/*/font.ufo

makeinstancesufo -d "$ROOT/sources/Roman/Masters/VaeliiMono.designspace"
makeinstancesufo -d "$ROOT/sources/Italic/Masters/VaeliiMono-Italic.designspace"
