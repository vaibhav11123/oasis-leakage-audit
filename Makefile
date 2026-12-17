# oasis-leakage-audit
#
# The one place the data root is set for make. Every script in this repository
# reads the same variable, so overriding it here, or in the environment, moves
# every input and output at once.
DATA_ROOT ?= $(if $(OASIS_AUDIT_DATA_ROOT),$(OASIS_AUDIT_DATA_ROOT),$(HOME)/oasis-audit-data)
export OASIS_AUDIT_DATA_ROOT := $(DATA_ROOT)

# Probes whose inputs are per-subject or per-slice arrays keep them in the private data root, so a
# fresh checkout cannot verify them. Where those arrays are present the gate stays hard; where they
# are absent check_probes names each probe it could not check instead of failing the build.
ARTEFACT_STRICT := $(shell test -f research/cnn_arm_rerun_20261214/results/run1_slice_predictions.csv.gz && echo 1 || echo 0)

PYTHON ?= python3

.PHONY: ledger
ledger:
	$(PYTHON) scripts/build_ledger.py

SEED   ?= 20261212
DRAWS  ?= 2000
OUT    ?= $(DATA_ROOT)/results
CLINICAL := $(DATA_ROOT)/oasis_release/oasis_cross-sectional.csv
CLINICAL_SHA256 := 2091ee6b8edc0fe2b6d507794cc0e90f0a0b318da497f58a1d357f54a8a9720d
CLINICAL_URL := https://raw.githubusercontent.com/jddunn/dementia-progression-analysis/master/oasis_cross-sectional.csv

PRED_SUBJECT ?= $(DATA_ROOT)/predictions/subject_predictions.csv
PRED_SLICES  ?= $(DATA_ROOT)/predictions/subject_from_slices.csv
SLICES       ?= $(DATA_ROOT)/predictions/slice_predictions.csv

.PHONY: manifest splits position slices all check test data-status clinical-mirror metadata-check reproduce table figure paper checksums clean probe-new probe-verify verify claims-page

# Run the guide's public-only checks, and report what still needs local inputs.
all: check test paper metadata-check
	@$(MAKE) --no-print-directory data-status
	@printf '%s\n' 'Completed: checks, metric tests, regenerated PDFs, public-mirror metadata arithmetic.' \
	  'Not run automatically: manifest/splits (Kaggle archive), tables/positions (prediction exports),' \
	  'feature-based reconstructions (derived arrays), and training (image/clinical inputs and optional dependencies).' \
	  'See REPRODUCE.md for input routes, hashes and runnable commands.'

clinical-mirror:
	@mkdir -p "$(dir $(CLINICAL))"
	@if [ ! -f "$(CLINICAL)" ]; then \
	  tmp=$$(mktemp "$(CLINICAL).XXXXXX") && trap 'rm -f "$$tmp"' EXIT && \
	  curl --fail --silent --show-error --location -o "$$tmp" "$(CLINICAL_URL)" && \
	  printf '%s  %s\n' "$(CLINICAL_SHA256)" "$$tmp" | sha256sum -c - && \
	  mv "$$tmp" "$(CLINICAL)"; \
	fi
	@printf '%s  %s\n' "$(CLINICAL_SHA256)" "$(CLINICAL)" | sha256sum -c -

metadata-check: clinical-mirror
	$(PYTHON) experiments/21_reconstructions/recon_metadata_channel.py --clinical "$(CLINICAL)"

# Fails the build on any check. Both write-ups are coverage-checked, and the
# census row the paper and the short paper both quote is checked by name, because
# two of its four numbers also sit in unrelated rows and a stale census would pass
# coverage on those.
check:
	$(PYTHON) scripts/check_coverage.py
	$(PYTHON) scripts/check_coverage.py --writeup docs/writeup-short.md
	$(PYTHON) scripts/check_coverage.py --writeup docs/submission/main.tex
	$(PYTHON) scripts/check_coverage.py --writeup docs/submission.md
	$(PYTHON) scripts/check_figure_coverage.py
	$(PYTHON) scripts/check_provenance.py
	$(PYTHON) scripts/check_provenance_values.py
	$(PYTHON) scripts/check_numerators.py
	$(PYTHON) scripts/check_source_identity.py
	$(PYTHON) research/exposure_curve_20261215/test_inputs.py
	$(PYTHON) scripts/check_census.py
	$(PYTHON) scripts/check_stated_counts.py
	$(PYTHON) scripts/check_benchmark_rows.py
	$(PYTHON) scripts/check_run_specs.py
	$(PYTHON) scripts/check_results_to_code.py --allow-pending-map
	$(PYTHON) scripts/verify_checksums.py
	$(PYTHON) scripts/build_ledger.py --check
	$(PYTHON) scripts/render_claims.py --check
	$(PYTHON) scripts/anchors.py --check
	# check_links also requires every cited commit hash to be reachable from main
	# (scripts/check_commit_citations.py), not merely present in the object store.
	$(PYTHON) scripts/check_links.py
	$(PYTHON) scripts/check_aiuse_count.py
	INTEG_STRICT_ARTEFACTS=$(ARTEFACT_STRICT) $(PYTHON) research/check_probes.py
	INTEG_STRICT_ARTEFACTS=$(ARTEFACT_STRICT) $(PYTHON) scripts/check_runs.py
	$(PYTHON) scripts/check_w10.py

# The claim table as one anchored page, so every row has a stable link. The target is
# `claims-page`, not `claims`: a target named `claims` collides with the claims/ directory
# and make reports "up to date" without running anything.
claims-page:
	$(PYTHON) scripts/render_claims.py

# No data needed: arithmetic on hand-computed rows.
test:
	$(PYTHON) experiments/01_four_cells/selftest.py
	$(PYTHON) experiments/03_wrong_label_adoption/test_signed.py
	$(PYTHON) research/n69_resample_20261215/selftest.py
	$(PYTHON) research/window_removal_20261215/test_routing.py
	$(PYTHON) research/cnn_fresh_20261215/score.py --self-test
	$(PYTHON) scripts/test_verify_claim.py

# Research probes. A probe is a folder under research/ that carries a spec written before
# its run, its parameters, a regeneration entry point and a verifier that fails on drift.
# `make check` verifies every probe that has outputs and refuses a probe folder that
# research/REGISTRY.md does not account for. A probe with a spec and no outputs is skipped
# with a warning: it has not run yet.
probe-new:
	@test -n "$(NAME)" || { printf '%s\n' 'usage: make probe-new NAME=<name>'; exit 2; }
	$(PYTHON) research/check_probes.py --new "$(NAME)"

probe-verify:
	@test -n "$(NAME)" || { printf '%s\n' 'usage: make probe-verify NAME=<name>'; exit 2; }
	$(PYTHON) research/check_probes.py --only "$(NAME)"

# From a claim id (or 1-based claim_table row) to that claim's probe verifier.
verify:
	@test -n "$(CLAIM)" || { printf '%s\n' 'usage: make verify CLAIM=<claim_id|row>'; exit 2; }
	$(PYTHON) scripts/verify_claim.py "$(CLAIM)"

data-status:
	$(PYTHON) scripts/data_status.py

# The whole 01 pipeline, with the claim check against claims/claim_table.csv.
reproduce:
	$(PYTHON) experiments/01_four_cells/reproduce.py \
	  --predictions "$(PRED_SUBJECT),$(PRED_SLICES)" \
	  --slices "$(SLICES)" --out "$(OUT)" --seed $(SEED) --draws $(DRAWS) --check-claims

table:
	@mkdir -p "$(OUT)"
	$(PYTHON) experiments/01_four_cells/make_main_table.py \
	  --predictions "$(PRED_SUBJECT)" --predictions "$(PRED_SLICES)" \
	  --slices "$(SLICES)" --out "$(OUT)" --seed $(SEED) --draws $(DRAWS)

figure:
	@mkdir -p "$(OUT)"
	$(PYTHON) experiments/01_four_cells/make_main_figure.py \
	  --predictions "$(PRED_SUBJECT)" --predictions "$(PRED_SLICES)" \
	  --out "$(OUT)" --seed $(SEED) --draws $(DRAWS)

# The papers as PDFs. Long/short write-ups stay on markdown→wkhtml.
# The 3-pager is Tectonic LaTeX from docs/submission/main.tex (print B&W).
paper: docs/build/writeup-rebuilt.pdf docs/build/writeup-short-rebuilt.pdf docs/build/submission-rebuilt.pdf

docs/build/writeup-rebuilt.pdf: docs/writeup.md docs/build.py docs/style.css docs/evidence-anchors.json
	@mkdir -p docs/build
	cp docs/style.css docs/build/style.css
	$(PYTHON) docs/build.py docs/writeup.md docs/build/writeup.html
	wkhtmltopdf --enable-local-file-access -q -s A4 -T 16 -B 16 -L 20 -R 20 \
	    docs/build/writeup.html "$@"
	$(PYTHON) scripts/pdf_links.py "$@"

docs/build/writeup-short-rebuilt.pdf: docs/writeup-short.md docs/build.py docs/style.css docs/evidence-anchors.json
	@mkdir -p docs/build
	cp docs/style.css docs/build/style.css
	$(PYTHON) docs/build.py docs/writeup-short.md docs/build/writeup-short.html
	wkhtmltopdf --enable-local-file-access -q -s A4 -T 16 -B 16 -L 20 -R 20 \
	    docs/build/writeup-short.html "$@"
	$(PYTHON) scripts/pdf_links.py "$@"

docs/build/submission-rebuilt.pdf: docs/submission/main.tex docs/submission/fig_print.py \
		docs/submission/figures/fig1.pdf docs/submission/figures/fig2.pdf \
		docs/submission/figures/fig3.pdf
	@mkdir -p docs/build
	cd docs/submission && tectonic main.tex
	cp docs/submission/main.pdf "$@"
	cp docs/submission/main.pdf docs/submission.pdf

docs/submission/figures/fig1.pdf docs/submission/figures/fig2.pdf docs/submission/figures/fig3.pdf: \
		docs/submission/fig_print.py results/slice_position.csv \
		research/window_removal_20261215/outputs/routed.json
	$(PYTHON) docs/submission/fig_print.py

manifest:
	OASIS_ZIP="$(DATA_ROOT)/imagesoasis.zip" $(PYTHON) scripts/manifest_from_zip.py

splits:
	$(PYTHON) scripts/make_splits.py --manifest "$(DATA_ROOT)/images.csv" --out "$(DATA_ROOT)/splits" --seed $(SEED)

slices:
	$(PYTHON) scripts/aggregate_slices.py --slices "$(SLICES)" --model linear-16x16 \
	  --out-subject "$(DATA_ROOT)/derived/predictions/subject_from_slices.csv" \
	  --out-slices "$(DATA_ROOT)/derived/predictions/slice_predictions.csv" \
	  --provenance-out "$(DATA_ROOT)/derived/slice_aggregation.json"

position:
	$(PYTHON) scripts/slice_position.py --predictions "$(SLICES)" --out-dir "$(DATA_ROOT)"

# Rewrite runs/checksums.sha256 after any change to a shipped file.
checksums:
	$(PYTHON) scripts/verify_checksums.py --write

clean:
	rm -rf docs/build
