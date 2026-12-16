# Viva & Technical Interview Questions — Smart Buzz Wire Challenge — Architecture & Phase-1 Documentation Kit

*Stack: Python 3.12 (Diagram/Doc Generators: Matplotlib, Pillow, python-docx, python-pptx; planned Flask + ESP32)*

1. **Architecture:** How is `smart-buzz-wire-challenge` structured, and why did you choose `Phase 1 documentation & diagram generators only (`scripts/generate_diagrams.py`; no app server yet)` as the main interface?
   - *Guide:* Phase 1 scaffold containing empty package placeholders (`backend/`, `firmware/`, `frontend/`, `tests/`) plus working Python generators that built 14 light/dark architecture PNG diagrams (`docs/diagrams/`) and Word/PowerPoint project deliverables.
2. **Dependencies & Reproducibility:** Which packages in `requirements.txt` are essential at runtime vs optional or static assets?
   - *Guide:* Observed third-party imports: `PIL, docx, matplotlib, numpy, pptx`.
3. **Verification & Edge Cases:** How did you test this project, and what happens on invalid input or missing data?
   - *Guide:* Command `No runnable application or tests implemented yet` -> Phase 1 scaffold verified (`tests/` is empty); updated `requirements.txt` to include script dependencies (`Pillow`, `matplotlib`, `numpy`, `python-docx`, `python-pptx`).
4. **Security & Privacy:** What security risks or sensitive files exist in this project, and how do you protect them before publishing to GitHub?
   - *Audit note:* `.gitignore` properly excludes `.env`, `firmware/smart_buzz_wire/secrets.h`, and `*.db`.
   - *Audit note:* Do not present Phase 2+ runtime features as completed in interviews/GitHub — clearly state Phase 1 status.
5. **Scalability & Limitations:** What would break first if deployed from localhost to 1,000 concurrent users, and how would you refactor it?
   - *Guide:* Discuss database concurrency (e.g., SQLite -> PostgreSQL if applicable), secret management via environment variables, authentication, and server-side rate limiting.
