# Workout Factory

> ⚠️ **DEPRECATED / INACTIVE** — archived for reference. The TTS / audio-generation
> techniques live on in the `scorestrata-audio` crate and the `openscript` TTS pipeline.
> No further development is planned here.

> **AI-powered audio workout trainer with Kokoro TTS voice coaching.**

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-In%20Development-yellow.svg)
![Kokoro TTS](https://img.shields.io/badge/TTS-Kokoro-orange.svg)
![Architecture](https://img.shields.io/badge/Architecture-Domain--Driven-purple.svg)

---

## What It Does

Workout Factory is an AI-driven personal training system that generates structured workout sessions and delivers them through high-quality, locally-run text-to-speech. Instead of staring at a screen between sets, you listen to a natural-sounding voice coach guide you through warm-ups, exercises, rest periods, and cool-downs — all offline.

Built as the `bio_physio` domain of the broader **Titan LifeOS** architecture, it's designed to eventually integrate with Telegram for remote control and Notion for workout logging and progress tracking.

## Key Features

- **AI Workout Generation** — Context-aware sessions that factor in anatomy, bio-state, nutrition, and neurological readiness
- **Kokoro TTS Voice Coaching** — 54+ natural-sounding voices, fully offline, with automatic Edge TTS fallback
- **Audio-Guided Sessions** — Non-blocking speech queue with background threading, audio caching, and real-time caption callbacks
- **Domain-Driven Architecture** — Seven life domains (bio/physio, executive, financial, psycho/spiritual, socio/relational, strategy, temporal) with clean internal boundaries
- **Event-Driven Core** — Nexus pub/sub system decouples domains, gateways, and the scheduler
- **Telegram Bot Integration** *(planned)* — Remote session control, task logging, and journaling via Telegram commands
- **Notion Gateway** *(planned)* — Automatic workout logging, progress tracking, and strategy alignment

## Architecture

```
┌─────────────────────────────────────────────────┐
│                   main.py                        │
│              (Entry Point)                       │
├──────────┬──────────────┬───────────────────────┤
│  Core    │   Domains    │      Gateways         │
│          │              │                       │
│ config   │ bio_physio   │ telegram_bot (TODO)   │
│ nexus    │ executive    │ notion_gateway (TODO) │
│ scheduler│ financial    │                       │
│          │ psycho_spirit│                       │
│          │ socio_rel    │                       │
│          │ strategy     │                       │
│          │ temporal     │                       │
└──────────┴──────────────┴───────────────────────┘
         ▲                        ▲
         └──── Nexus (pub/sub) ───┘
```

The **Scheduler** drives the daily heartbeat (morning briefings, journal checks, finance/social nudges). The **Nexus** is a lightweight event bus that publishes events and dispatches to subscribed handlers. Each **Domain** encapsulates its own modules, UI, internal state, and database logic.

## Tech Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.10+ |
| TTS Engine | Kokoro TTS (local ONNX) + Edge TTS (fallback) |
| Audio Playback | pygame, pydub |
| CLI | rich, questionary |
| Scheduling | schedule |
| Bot Framework | python-telegram-bot |
| Notion API | requests |
| Audio Models | kokoro-v1.0.int8.onnx (92 MB), voices-v1.0.bin (28 MB) |

## Quick Start

### Prerequisites

- Python 3.10+
- Kokoro TTS CLI (`pip install kokoro-onnx` + model files included in repo)
- System audio (ALSA/PulseAudio on Linux)

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd Workout-Factory

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp env.example .env
# Edit .env with your Telegram token, Notion credentials, etc.
```

### Running

```bash
# Start the scheduler (blocking loop)
python main.py

# Or use the convenience script
./run_workout.sh
```

### Running the Workout Domain Directly

```bash
python -m domains.bio_physio.workout.main
```

### Testing

```bash
# Run all test files
for f in test_*.py; do echo "=== $f ===" && python "$f"; done

# Key test files:
python test_imports.py              # Verify all dependencies load
python test_kokoro_basic.py         # Kokoro TTS model + CLI check
python test_voice_cache.py          # Audio caching system
python test_complete_audio_feed.py  # End-to-end audio pipeline
```

## Project Structure

```
Workout-Factory/
├── main.py                          # Entry point — config, scheduler, gateways
├── core/                            # System core
│   ├── config.py                    # Environment configuration + validation
│   ├── nexus.py                     # Event bus (pub/sub)
│   └── scheduler.py                 # Cron-like job scheduler
├── domains/                         # Domain-driven modules
│   ├── bio_physio/                  # Health & fitness domain
│   │   ├── workout/                 # Workout engine (fully implemented)
│   │   │   ├── main.py              # Workout domain entry
│   │   │   ├── modules/             # Anatomy, bio-state, neuro, nutrition, context
│   │   │   ├── ui/                  # TUI, voice engine, hardware, keyboard input
│   │   │   └── internal/            # Config, database, calibration, engine
│   │   └── diet/                    # Diet planning engine
│   ├── executive/                   # Executive function domain
│   ├── financial/                   # Personal finance domain
│   ├── psycho_spiritual/            # Mental & spiritual wellness
│   ├── socio_relational/            # Social & relationship management
│   ├── strategy/                    # Strategic planning
│   └── temporal/                    # Time management
├── gateways/                        # External system bridges
│   ├── telegram_bot.py              # Telegram interface (implemented, not wired)
│   └── notion_gateway.py            # Notion API bridge (implemented, not wired)
├── requirements.txt                 # Python dependencies
├── env.example                      # Environment variable template
├── kokoro-v1.0.int8.onnx           # Kokoro TTS model
├── voices-v1.0.bin                  # Kokoro voice data
└── test_*.py                        # 12 test files
```

**Stats:** 70 Python files · ~9,400 lines of code · 12 test files · 7 domain modules

## Current Status

### ✅ Implemented
- Core scheduler with daily/weekly job scheduling
- Nexus event bus with pub/sub pattern
- Kokoro TTS integration with 54+ voices and Edge TTS fallback
- Audio caching and non-blocking speech queue
- Workout domain with anatomy, bio-state, neuro, and nutrition modules
- Voice engine with caption callbacks and hardware audio playback
- TUI for workout sessions
- Notion API gateway with rate limiting and schema helpers
- Telegram bot with command handlers and event subscriptions

### 🚧 In Progress / TODO
- **Telegram bot not wired** — `TelegramBot` class is complete but commented out in `main.py` pending token configuration
- **Notion gateway not wired** — `NotionGateway` is implemented but not instantiated in the entry point
- **Domain interconnects** — Domains are structurally complete but event wiring between them is minimal
- **AI workout generation** — Rule-based session generation exists; LLM-powered personalization is planned (OpenAI key reserved in config)
- **Testing framework** — Tests are standalone scripts; no pytest/unified test runner yet

### 🔮 Roadmap
1. Wire Telegram bot and Notion gateway into `main.py`
2. Add pytest-based test suite with CI
3. Implement LLM-powered workout personalization
4. Add progress tracking and analytics
5. Build workout history and pattern recognition
6. Multi-user support

---

*Original work by [ishan-parihar](https://github.com/ishan-parihar). Built as part of the Titan LifeOS architecture.*
---
Developed by [Ishan Parihar](https://github.com/ishan-parihar) — If you find this useful, [consider supporting](https://rzp.io/rzp/ishan-parihar)
