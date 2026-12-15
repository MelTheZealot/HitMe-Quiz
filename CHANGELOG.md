# Changelog

All notable updates to HitMe-Quiz are documented in this file.

## Patch History

### v1.4.0 - 2026-12-14
- Added a non-blocking **Check for Updates** button (`src/engine/UpdateChecker.py`) that queries the public GitHub Releases API (with `/tags` fallback) in a background thread and links directly to the download page when a newer version is available.

### v1.3.0 - 2026-12-14
- Redesigned Exam Scenario Mode into a scrollable multi-section exam paper (`Section A`, `Section B`, `Section C`) with mark weights, per-question multi-line answer boxes, individual **Reveal Rubric & Solution** toggles, a **Grade Exam** button (auto-expanding all rubrics, pre-suggesting hits via local keyword matching, and computing total/section scores), and a **New Exam** button.
- Added Package 11 (`data/packs/11_lab_concepts.json`) covering practical lab station concepts (part sorting, dual-Z gantry plotters, 2-DOF coplanar plotters, guarded-control platforms, and 6-DOF articulated arms), set **unchecked by default** (`default_enabled: false`) so lab material never leaks into the default lecture exam pool.
- Enforced strict topic-pack filtering across Hit Me, Rapid-Fire MCQ, and Exam Scenario modes, plus added smooth mousewheel scrolling.

### v1.2.1 - 2026-12-14
- Added a mid-game mode-switch guard (`is_session_active`) with a centered, semi-transparent click-anywhere-or-Esc-to-close pop-up when trying to change game modes mid-round.
- Verified and hardened the End Game (Good Game) -> Switch Mode -> Play Again flow so scores, retry queue, and active view reset cleanly across all mode combinations.

### v1.2.0 - 2026-12-14
- Fixed Rapid-Fire MCQ answer shuffling so options are randomized every time a question loads and the correct index is tracked dynamically.
- Added a searchable Dictionary button next to Good Game (and on the Welcome screen) backed by `data/dictionary.json`, with live search across terms, abbreviations, and keywords.
- Added 10 programmatic, offline high-contrast visual diagrams in `src/ui/DiagramRenderer.py` (PWM duty cycles, quadrature channels, binary vs. Gray code, I2C vs. SPI, H-bridge & flyback diodes, P vs. PD oscillation, potential fields, C-Space inflation, regular grid vs. quadtree, and Inverse Square Law / mesh hops), shown in both the Dictionary and quiz feedback.
- Updated explanations and Dictionary entries to plain-English, dyslexia-friendly layouts (short answer, how it works with analogies, and memory hooks) using soft off-white dark mode and clean sans-serif typography.
- Updated `build.py` to bundle the entire `data/` directory (including `data/dictionary.json`) for Linux, Windows, and macOS releases.

### v1.1.0 - 2026-12-14
- Audited all 10 JSON topic packs and removed or rewrote formula-memorization and numeric calculation questions to match practical, conceptual exam reasoning.
- Replaced equation-heavy prompts (diverging beam area math, ultrasonic distance formula, gear ratio arithmetic, linear regulator wattage math, stall current arithmetic, Inverse Square Law math, and 2-DOF trigonometry/pulse-width calculations) with applied design trade-offs and troubleshooting scenarios.
- Added centralized version constant (`APP_VERSION` in `src/version.py`) displayed in the application window title and header bar.
- Added `CHANGELOG.md` and linked Patch History in `README.md`.

### v1.0.1 - 2026-12-14
- Added high-yield conceptual questions across packs 03, 04, 07, 08, and 10 (PWM vs. supply voltage, gantry wiring strain relief, MCU vs. SBC selection, 4-bit binary vs. Gray code skew, CDOF vs. total DOF, C-Space obstacle inflation, moving-platform background subtraction, vision shortcuts, and LoRa vs. Mesh).
- Added 5 applied troubleshooting and multi-part system design scenarios (Power-Loss Linear Gantry, Divergent Wall-Follower, 90-Degree Corner Trap, Glitching 4-Bit Arm Joint, and Automated Greenhouse Watering Gantry).

### v1.0.0 - 2026-12-14
- Initial cross-platform release with Hit Me (active recall), Rapid-Fire (MCQ), and Exam Scenario modes, Smart Retry Queue, local `user_progress.json` persistence, 10 modular JSON topic packs, PyInstaller build script, and GitHub Actions release workflow for Linux, Windows, and macOS.
