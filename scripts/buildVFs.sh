#!/usr/bin/env bash

set -e

# get absolute path to bash script
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null && pwd )"
ROOT="$( cd "$DIR/.." && pwd )"
[ -d "$ROOT/.venv/bin" ] && PATH="$ROOT/.venv/bin:$PATH"
PYTHON=${PYTHON:-python3}

# clean existing build artifacts
var_dir="$ROOT/build/VAR"
rm -rf "$var_dir"
mkdir -p "$var_dir"


function build_vf {
    # The Regular master is sparse and has no anchors, so the compatibility
    # check cannot pass even though the static instances interpolate.
    designspace=$1
    include=$2
    fontmake -m "$designspace" -o variable --output-dir "$var_dir" \
        --fea-include-dir "$include" --no-check-compatibility \
        --filter "ufo2ft.filters.flattenComponents::FlattenComponentsFilter"
}


build_vf "$ROOT/sources/Roman/Masters/VaeliiMonoVariable-Roman.designspace" \
    "$ROOT/sources/Roman/Masters/master_0/VaeliiMono_ExtraLight.ufo"
build_vf "$ROOT/sources/Italic/Masters/VaeliiMonoVariable-Italic.designspace" \
    "$ROOT/sources/Italic/Masters/master_0/VaeliiMono_ExtraLight-Italic.ufo"

"$PYTHON" "$DIR/fix_names.py" --variable Roman "$var_dir/VaeliiMonoVariable-Roman-VF.ttf"
"$PYTHON" "$DIR/fix_names.py" --variable Italic "$var_dir/VaeliiMonoVariable-Italic-VF.ttf"

# Move the weight default to 400. fontmake uses ExtraLight as the default
# because the sparse Regular master cannot be a default source.
"$PYTHON" "$DIR/rebase_vf.py"
