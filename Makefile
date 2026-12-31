TAMARIN_RELEASE ?= tamarin-prover
N_THREADS ?= 10
# Extra GHC runtime options for Tamarin, e.g. "-M240G" to cap the heap below a
# 256 GB job limit (slower, but garbage-collects instead of being OOM-killed).
RTS_OPTS ?=
PORT ?= 3001
THEORY = securedrop.spthy
PROOF_DIR = proof/

.PHONY: well-formed
well-formed:
	@$(TAMARIN_RELEASE) --quit-on-warning --derivcheck-timeout=-1 "$(THEORY)"

# Check that proofs are up-to-date with the model.
.PHONY: check-proofs-current
check-proofs-current:
	@theory=$$(git rev-list -1 HEAD -- $(THEORY) parts); status=0; \
		for f in $(PROOF_DIR)*.spthy; do \
			git merge-base --is-ancestor $$theory "$$(git rev-list -1 HEAD -- $$f)" 2>/dev/null \
			|| { echo "$$f: out of date"; status=1; }; \
		done; exit $$status

# Check that all lemmas are proven.
.PHONY: check-proofs-complete
check-proofs-complete:
	@THEORY=$(THEORY) PROOF_DIR=$(PROOF_DIR) scripts/check_proofs_complete.py

.PHONY: interactive
interactive:
	@$(TAMARIN_RELEASE) +RTS -N$(N_THREADS) $(RTS_OPTS) -RTS interactive --image-format=SVG --derivcheck-timeout=0 --port=$(PORT) "./"

# Keep make from deleting a freshly constructed proof as an intermediate file.
.SECONDARY:

$(PROOF_DIR)%.spthy: $(THEORY) oracle.py parts/*.spthy
	mkdir -p $(PROOF_DIR)
	@$(TAMARIN_RELEASE) +RTS -N$(N_THREADS) $(RTS_OPTS) -RTS --derivcheck-timeout=0 --prove="$**" --output="$@" "$(THEORY)"

$(PROOF_DIR)%.log: $(PROOF_DIR)%.spthy
	@$(TAMARIN_RELEASE) +RTS -N$(N_THREADS) $(RTS_OPTS) -RTS --derivcheck-timeout=0 "$<" > "$@" 2>&1

debug/%.spthy: $(THEORY) oracle.py parts/*.spthy
	mkdir -p debug
	@$(TAMARIN_RELEASE) +RTS -N$(N_THREADS) $(RTS_OPTS) -RTS --derivcheck-timeout=0 --oracle-only --stop-on-trace=sorry --prove="$**" --output="$@" "$(THEORY)"
