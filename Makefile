PYTHON ?= .venv/bin/python
PATH := $(CURDIR)/.venv/bin:$(PATH)

# Fixed release timestamp: fontmake and fontTools read it, and fix_names.py
# writes it into both head timestamps, so repeated builds match.
SOURCE_DATE_EPOCH ?= 1797224400
export SOURCE_DATE_EPOCH

# Read from the designspaces by scripts/faces.py; add an instance there and
# the build picks it up.
WEB_FACES = $(shell $(PYTHON) scripts/faces.py)

.PHONY: all sources instances statics vfs gpos colr dist webfonts test specimens clean

all: dist

sources:
	$(PYTHON) scripts/gen_calt.py
	$(PYTHON) scripts/gen_glyphs.py
	$(PYTHON) scripts/gen_symbols.py
	$(PYTHON) scripts/gen_math.py
	$(PYTHON) scripts/gen_badges.py
	@test -z "$$(git status --porcelain -- sources)" || \
		{ git status --porcelain -- sources; exit 1; }

instances: sources
	scripts/makeInstances.sh

statics: instances
	scripts/build.sh

vfs: statics
	scripts/buildVFs.sh

# The per-instance mark sidecars are stale at some weights; the VF's GPOS at
# each weight has the complete coverage and the interpolated anchors.
gpos: vfs
	$(PYTHON) scripts/patch_static_gpos.py

# COLR and CPAL are added to every built face, not only the Regular: the
# badge glyphs are in all 14 statics and both variable fonts.
colr: gpos
	$(PYTHON) scripts/add_badge_colr.py \
		build/OTF/*.otf build/TTF/*.ttf build/VAR/*.ttf

webfonts: colr
	for face in $(WEB_FACES); do \
		$(PYTHON) -m fontTools.ttLib.woff2 compress \
			build/OTF/VaeliiMono-$$face.otf \
			-o build/OTF/VaeliiMono-$$face.woff2 || exit 1; \
	done

dist: webfonts

test: webfonts
	$(PYTHON) tests/test_ligatures.py
	$(PYTHON) tests/test_symbols.py
	$(PYTHON) tests/test_q_hook.py
	$(PYTHON) tests/test_alignment.py
	$(PYTHON) tests/test_badges.py
	$(PYTHON) tests/test_marks.py
	$(PYTHON) tests/test_metadata.py
	$(PYTHON) tests/test_vf_statics.py

specimens: dist
	$(PYTHON) scripts/make_specimens.py
	$(PYTHON) scripts/make_feature_specimens.py
	$(PYTHON) scripts/make_math_compare.py
	$(PYTHON) scripts/make_badge_specimen.py

clean:
	rm -rf build
