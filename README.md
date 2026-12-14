# HitMe Quiz (v1.2.0)

A lightweight, offline, cross-platform desktop study quiz engine built with Python and Tkinter. Designed for active recall, rapid-fire multiple-choice drills, and multi-part applied scenarios using modular JSON topic packs.

See [CHANGELOG.md](CHANGELOG.md) for the full **Patch History** (`v1.2.0`: randomized MCQ shuffling, searchable Dictionary, 10 visual Canvas diagrams, and plain-English dyslexia-friendly breakdowns).

## Features

- **Hit Me Mode (Active Recall):** Type free-response answers and run a local offline concept matcher (`Suggested: Correct / Close / Wrong`), then self-grade honestly against the model answer and key bullet points.
- **Rapid-Fire Mode (MCQ):** Fast 4-option drills with instant explanations for why the correct option wins and why distractors fall short.
- **Exam Scenario Mode:** Multi-part design and troubleshooting prompts with interactive self-check rubrics and model solutions.
- **Smart Retry Queue:** Questions marked `Wrong` return after a couple of turns; `Close` items return after a few turns.
- **Topic Filters & Local Progress:** Toggle individual JSON packs on or off and persist mastery stats locally in `user_progress.json` (gitignored).
- **100% Offline & Open Source:** Zero external API keys, zero telemetry, zero third-party runtime dependencies.

## Download Pre-Built Executables

Pre-built standalone binaries for **Ubuntu Linux**, **Windows 10/11**, and **macOS** are published automatically on the **Releases** page of this repository:

1. Open the **Releases** tab on GitHub.
2. Download the archive/executable for your OS:
   - **Linux:** `HitMe-Quiz` (run `chmod +x HitMe-Quiz && ./HitMe-Quiz`)
   - **Windows:** `HitMe-Quiz.exe` (double-click to run)
   - **macOS:** `HitMe-Quiz-macOS.zip` (unzip and open `HitMe-Quiz.app`)

## Run from Python Source

Requires **Python 3.10+** with Tkinter (included by default on Windows and macOS; on Ubuntu/Debian run `sudo apt install python3-tk` if needed).

```bash
git clone <your-repo-url>
cd HitMe-Quiz
python3 main.py
```

## Build Standalone Executable Locally

```bash
pip install -r requirements.txt
python build.py
```

The compiled executable will appear in `dist/`.

## Project Structure

```text
HitMe-Quiz/
  main.py                  # Application entry point
  build.py                 # Cross-platform PyInstaller build script
  requirements.txt         # Build dependencies
  data/packs/              # Modular JSON topic packs
  src/
    models/                # Question, TopicPack, and SessionState models
    engine/                # PackLoader, LocalAnswerEvaluator, RetryQueue, ProgressStore
    ui/                    # Dark-mode Tkinter views and AppWindow
```

## Adding Custom JSON Packs

Drop a new `.json` file into `data/packs/` following this schema:

```json
{
  "pack_id": "11_custom_topic",
  "title": "11. Custom Topic",
  "description": "Short summary of this pack.",
  "order": 11,
  "questions": [
    {
      "id": "custom_01",
      "type": "hit_me",
      "difficulty": "medium",
      "tags": ["concept"],
      "prompt": "Explain X in your own words.",
      "model_answer": "Concise model answer...",
      "key_concepts": ["keyword1|synonym1", "keyword2"],
      "bullet_points": ["Key takeaway 1", "Key takeaway 2"]
    }
  ]
}
```

Supported question `type` values: `"hit_me"`, `"mcq"`, and `"scenario"`.
