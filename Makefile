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

.PHONY: all check test data-status reproduce table figure paper checksums clean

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

# Fails the build on either check.
check:
	$(PYTHON) scripts/check_coverage.py
	$(PYTHON) scripts/check_run_specs.py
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

# The paper as a PDF, from the same markdown the coverage check reads.
#
# This rebuilds the paper from source; it does not overwrite the committed
# docs/paper.pdf. That file is the copy the paper was reviewed as, and it stays
# authoritative. A local re-render goes to docs/build/ so that running make can
# never change the document a reader compares against.
paper: docs/build/paper-rebuilt.pdf

docs/build/paper-rebuilt.pdf: docs/paper.md
	@mkdir -p docs/build
	@pandoc $< -o $@ --pdf-engine=pdflatex -V geometry:margin=1in -V fontsize=10pt 2>/dev/null \
	  || { echo "pdflatex route unavailable here, rendering through HTML instead"; \
	       pandoc $< -s -t html5 -o docs/build/paper.html \
	         --metadata pagetitle="OASIS-1 slice leakage: an audit, a cancellation, and a wrong label" \
	       && wkhtmltopdf --quiet --enable-local-file-access docs/build/paper.html $@ \
	       && rm -f docs/build/paper.html; }

# Rewrite runs/checksums.sha256 after any change to a shipped file.
checksums:
	$(PYTHON) scripts/verify_checksums.py --write

clean:
	rm -rf $(OUT) docs/build
