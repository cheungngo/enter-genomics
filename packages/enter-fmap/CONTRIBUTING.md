# Contributing to ENTER-FMAP

1. Preserve all 25 standing invariants (`registries/invariants.toml`), especially `BAR_INCREMENT = 0` (`FMAP-INV-001`), `MISS != 0.0` (`FMAP-INV-002`), and `python -O` guard survival (`FMAP-INV-020`).
2. Never use `assert` as the sole enforcement mechanism for a scientific invariant; raise an explicit exception from `enter_fmap.exceptions`.
3. Never re-export experimental research programs under the stable `enter_fmap` root namespace.
4. Never represent manuscript analogies as transferred mathematical proofs (`FMAP-INV-011`, `FMAP-INV-025`).
5. Run both `pytest tests/` and `python -O -m pytest tests/`, plus `python tools/registry/generate_catalogs.py --check`, before opening a pull request.
