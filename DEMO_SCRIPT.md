# Live Project Demonstration Script — Smart Buzz Wire Challenge — Architecture & Phase-1 Documentation Kit

**Target Runtime:** 3–5 minutes | **Entrypoint:** `Phase 1 documentation & diagram generators only (`scripts/generate_diagrams.py`; no app server yet)`

## Pre-Demo Verification Checklist
1. Open terminal in `smart-buzz-wire-challenge`.
2. Confirm environment dependencies from `requirements.txt` are installed (`python -m pip install -r requirements.txt` for Python apps).
3. Run verification tests: `No runnable application or tests implemented yet` -> Expected: Phase 1 scaffold verified (`tests/` is empty); updated `requirements.txt` to include script dependencies (`Pillow`, `matplotlib`, `numpy`, `python-docx`, `python-pptx`).

## Step-by-Step Walkthrough
1. **Problem & Architecture (45s):** Introduce the business goal and outline the modules described in `ARCHITECTURE.md`.
2. **Launch Application (30s):** Start `Phase 1 documentation & diagram generators only (`scripts/generate_diagrams.py`; no app server yet)` cleanly on localhost.
3. **Live Feature Walkthrough (2m):** Demonstrate each verified core feature:
   - Feature 1: 14 technical architecture, state-machine, wiring, zone-isolation, and UI mockup PNG diagrams.
   - Feature 2: Complete Phase-1 proposal, project brief, speaker script, and roadmap documentation.
   - Feature 3: Backend/Frontend/Firmware/Tests are explicitly marked *Pending* (Phase 2+).

## Reference Screenshots & Visuals Ready

- `docs/diagrams/dark/dashboard_mockup.png`
- `docs/diagrams/dark/game_state_machine.png`
- `docs/diagrams/dark/physical_board_design.png`
- `docs/diagrams/dark/system_architecture.png`
- `docs/diagrams/dark/timeline_gantt.png`
- `docs/diagrams/dark/wiring_block_diagram.png`

4. **Wrap-up & Limitations (45s):** Mention data scope, security/local-only assumptions, and verified test coverage.
