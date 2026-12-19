# Contributing

1. Open an issue first for anything bigger than a typo.
2. Branch from `main`: `hw/`, `fw/`, `verify/`, `web/` or `docs/`.
3. Before opening a pull request, run:

       python verification/verify.py
       node --test web/core.test.js

4. Someone else reviews before merge.

## Hardware changes

- One person edits the schematic or PCB at a time; KiCad files merge badly.
- Run ERC and DRC and say so in the pull request.
- Regenerate Gerbers, BOM, CPL and `schematic.pdf` in the same pull request.
- Attach before and after images.
- If a pin or net changes on purpose, update `EXPECTED` in `verification/verify.py`
  and the pin map in `docs/interface-protocol.md`.
