# oasis-leakage-audit
#
# The one place the data root is set for make. Every script in this repository
# reads the same variable, so overriding it here, or in the environment, moves
# every input and output at once.
DATA_ROOT ?= $(HOME)/oasis-audit-data
export OASIS_AUDIT_DATA_ROOT := $(DATA_ROOT)

PYTHON ?= python3
SEED   ?= 20261212
DRAWS  ?= 2000
OUT    ?= results

PRED_SUBJECT ?= $(DATA_ROOT)/predictions/subject_predictions.csv
PRED_SLICES  ?= $(DATA_ROOT)/predictions/subject_from_slices.csv
SLICES       ?= $(DATA_ROOT)/predictions/slice_predictions.csv

.PHONY: manifest splits position slices all check test data-status reproduce table figure paper checksums clean

# Honest about what it can regenerate without the data. The checks always run;
# the table and the figure are built if and only if the prediction exports are
# there, and the build says which of the two happened.
all: check test data-status
	@if [ -f "$(PRED_SUBJECT)" ] && [ -f "$(PRED_SLICES)" ] && [ -f "$(SLICES)" ]; then \
	  echo "== prediction exports found under $(DATA_ROOT): building Table 1 and Figure 1"; \
	  $(MAKE) table figure; \
	else \
	  echo "== no prediction exports under $(DATA_ROOT): Table 1 and Figure 1 are not built."; \
	  echo "   Everything that does not need them has run. See docs/data-availability.md."; \
	fi

# Fails the build on any check. Both write-ups are coverage-checked, and the
# census row the paper and the short paper both quote is checked by name, because
# two of its four numbers also sit in unrelated rows and a stale census would pass
# coverage on those.
check:
	$(PYTHON) scripts/check_coverage.py
	$(PYTHON) scripts/check_coverage.py --writeup docs/writeup-short.md
	$(PYTHON) scripts/check_provenance.py
	$(PYTHON) scripts/check_census.py
	$(PYTHON) scripts/check_run_specs.py
	$(PYTHON) scripts/check_results_to_code.py --allow-pending-map
	$(PYTHON) scripts/verify_checksums.py

# No data needed: arithmetic on hand-computed rows.
test:
	$(PYTHON) experiments/01_four_cells/selftest.py

data-status:
	$(PYTHON) scripts/data_status.py

# The whole 01 pipeline, with the claim check against claim_table.csv.
reproduce:
	$(PYTHON) experiments/01_four_cells/reproduce.py \
	  --predictions $(PRED_SUBJECT),$(PRED_SLICES) \
	  --slices $(SLICES) --out $(OUT) --seed $(SEED) --draws $(DRAWS) --check-claims

table:
	@mkdir -p $(OUT)
	$(PYTHON) experiments/01_four_cells/make_main_table.py \
	  --predictions $(PRED_SUBJECT) --predictions $(PRED_SLICES) \
	  --slices $(SLICES) --out $(OUT) --seed $(SEED) --draws $(DRAWS)

figure:
	@mkdir -p $(OUT)
	$(PYTHON) experiments/01_four_cells/make_main_figure.py \
	  --predictions $(PRED_SUBJECT) --predictions $(PRED_SLICES) \
	  --out $(OUT) --seed $(SEED) --draws $(DRAWS)

# The papers as PDFs, from the same markdown the coverage check reads.
#
# docs/build.py takes the markdown's name as its argument and writes the matching HTML;
# wkhtmltopdf prints it, which is the route the committed docs/writeup.pdf and
# docs/writeup-short.pdf were made by. A local re-render goes to docs/build/ so that
# running make can never change the document a reader compares against.
paper: docs/build/writeup-rebuilt.pdf docs/build/writeup-short-rebuilt.pdf

docs/build/writeup-rebuilt.pdf: docs/writeup.md docs/build.py docs/style.css
	@mkdir -p docs/build
	cd docs && python3 build.py writeup.md && \
	  wkhtmltopdf --enable-local-file-access -q -s A4 -T 16 -B 16 -L 20 -R 20 \
	    writeup.html ../docs/build/writeup-rebuilt.pdf
	@rm -f docs/writeup.html

docs/build/writeup-short-rebuilt.pdf: docs/writeup-short.md docs/build.py docs/style.css
	@mkdir -p docs/build
	cd docs && python3 build.py writeup-short.md && \
	  wkhtmltopdf --enable-local-file-access -q -s A4 -T 16 -B 16 -L 20 -R 20 \
	    writeup-short.html ../docs/build/writeup-short-rebuilt.pdf
	@rm -f docs/writeup-short.html

manifest:
	OASIS_ZIP="$(DATA_ROOT)/imagesoasis.zip" $(PYTHON) scripts/manifest_from_zip.py

splits:
	$(PYTHON) scripts/make_splits.py --manifest "$(DATA_ROOT)/images.csv" --out "$(DATA_ROOT)/splits" --seed $(SEED)

slices:
	$(PYTHON) scripts/aggregate_slices.py --slices "$(SLICES)" --model linear-16x16 --provenance-out runs/provenance/slice_aggregation.json

position:
	$(PYTHON) scripts/slice_position.py --predictions "$(SLICES)"

# Rewrite runs/checksums.sha256 after any change to a shipped file.
checksums:
	$(PYTHON) scripts/verify_checksums.py --write

clean:
	rm -rf $(OUT) docs/build
