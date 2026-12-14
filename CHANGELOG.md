# Changelog

All notable updates to HitMe-Quiz are documented in this file.

## Patch History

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
