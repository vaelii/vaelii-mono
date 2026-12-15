#!/usr/bin/env bash

set -e

ps_family=VaeliiMono
PYTHON=${PYTHON:-python3}

# get absolute path to bash script
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null && pwd )"
ROOT="$( cd "$DIR/.." && pwd )"
[ -d "$ROOT/.venv/bin" ] && PATH="$ROOT/.venv/bin:$PATH"

# The face list comes from the designspace instances (scripts/faces.py).
roman_weights=($("$PYTHON" "$DIR/faces.py" --roman))
italic_weights=($("$PYTHON" "$DIR/faces.py" --italic))

# clean existing build artifacts
rm -rf "$ROOT/build/"
otf_dir="$ROOT/build/OTF"
ttf_dir="$ROOT/build/TTF"
mkdir -p "$otf_dir" "$ttf_dir"


function build_font {
    # $1 is Roman or Italic
    # $2 is weight name
    family_dir=$1
    weight=$2
    font_dir="$ROOT/sources/$family_dir/Instances/$weight"
    font_ufo=$font_dir/font.ufo
    ps_name=$ps_family-$weight
    # makeInstancesUFO copies the master features, which target the variable
    # build. The static instances use the static feature file.
    printf 'include (../../../../features/features.fea);\n' >| "$font_ufo/features.fea"
    tmp_dir=$(mktemp -d "$ROOT/build/.fontmake.XXXXXX")
    echo "$ps_name"
    echo "Building OTF and TTF ..."
    fontmake -u "$font_ufo" -o otf ttf --output-dir "$tmp_dir" \
        --fea-include-dir "$font_ufo" -a
    otfautohint -o "$tmp_dir/font.hinted.otf" "$tmp_dir/font.otf"
    mv "$tmp_dir/font.hinted.otf" "$tmp_dir/font.otf"
    mv "$tmp_dir/font.otf" "$otf_dir/$ps_name.otf"
    mv "$tmp_dir/font.ttf" "$ttf_dir/$ps_name.ttf"
    rmdir "$tmp_dir"
    echo "Done with $ps_name"
    echo ""
    echo ""
}


for w in "${roman_weights[@]}"
do
	build_font Roman "$w"
done


for w in "${italic_weights[@]}"
do
	build_font Italic "$w"
done

"$PYTHON" "$DIR/fix_names.py" "$otf_dir"/*.otf "$ttf_dir"/*.ttf
