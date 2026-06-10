# 🔥 FocusForge

**A production-quality desktop productivity coach for software engineers.**

FocusForge is not just a timer — it's a personal productivity coach, health assistant, habit tracker, and performance analytics system designed for developers who spend long hours coding.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![CustomTkinter](https://img.shields.io/badge/UI-CustomTkinter-purple.svg)
![SQLite](https://img.shields.io/badge/DB-SQLite-green.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-blue.svg)

---

## ✨ Features

### ⏱ Smart Timer System
- **90-minute deep work sessions** (configurable 15–180 min)
- **Automatic short/long break scheduling** (Pomodoro-inspired)
- **Pause/Resume** with state preservation
- **Crash recovery** — resume sessions after unexpected closes

### 🏋️ Health & Wellness
- **Break checklists** — squats, water, stretches, eye rest, walking
- **Random fitness challenges** — difficulty scales with session count
- **Hardcore Mode** — full-screen break that forces all wellness items
- **20-20-20 eye rest** reminders

### 🎮 Gamification
- **XP & Level system** — earn XP for sessions, breaks, goals
- **20+ achievements** — from "First Focus" to "Deep Work 500h"
- **Streak tracking** — daily consistency rewards
- **Focus Score** — 0–100 daily performance metric

### 📊 Analytics & Insights
- **Weekly bar charts** — visualize daily focus hours
- **Monthly trend lines** — with 7-day rolling average
- **Category donut chart** — where does your time go?
- **Focus score trends** — track performance over time

### 📤 Data Export
- **CSV, Excel, JSON** export formats
- **Session history**, category reports, full productivity reports
- **Custom date ranges** — 7d, 30d, 90d, 6mo, 1yr, all time

### ⚙️ Customization
- **17 work categories** — Python, Django, FastAPI, DSA, Interview Prep, etc.
- **Configurable durations** — focus, short break, long break
- **Daily/weekly goals** — hours and session targets
- **Desktop notifications** and sound effects (toggleable)

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.10+**
- **Windows 10/11** (uses `winsound` for sound effects)

### Installation

```bash
# Clone the repository
cd D:\Job_prep\FocusForge

# Install dependencies
pip install -r requirements.txt

# Run FocusForge
python main.py
```

### Dependencies
| Package | Purpose |
|---------|---------|
| `customtkinter` | Modern dark-themed UI framework |
| `matplotlib` | Charts and analytics visualization |
| `plyer` | Desktop toast notifications |
| `Pillow` | Image processing |
| `openpyxl` | Excel export support |

---

## 🏗 Architecture

```
FocusForge/
├── main.py                    # Entry point
├── requirements.txt           # Dependencies
├── config/
│   └── default_config.json    # Default settings
├── src/
│   ├── app.py                 # Application orchestrator
│   ├── models/                # Data models (Session, UserProfile, Achievement)
│   ├── database/              # SQLite connection + repositories
│   ├── services/              # Business logic (timer, gamification, health, etc.)
│   ├── ui/
│   │   ├── theme.py           # Dark theme design system
│   │   ├── main_window.py     # Root window + sidebar
│   │   ├── components/        # Reusable widgets
│   │   ├── screens/           # Main application screens
│   │   └── dialogs/           # Break and hardcore dialogs
│   └── utils/                 # Constants, logging, helpers
└── tests/                     # Test suite
```

### Key Patterns
- **Repository Pattern** — all DB access via dedicated repos
- **Service Layer** — business logic separated from UI
- **Observer/Callback** — timer → UI updates via thread-safe callbacks
- **Threading** — timer engine runs in daemon thread (non-blocking UI)
- **Dependency Injection** — App orchestrator wires all components

---

## 🖥 Screens

| Screen | Description |
|--------|-------------|
| **Timer** | Main countdown with circular timer, category selector, XP bar |
| **Dashboard** | Overview with stats cards, goal progress, weekly chart |
| **Analytics** | Charts — weekly, monthly, category, focus score trend |
| **Achievements** | Grid of 20+ achievements with progress tracking |
| **Export** | Data export with date range and format selection |
| **Settings** | Timer, goals, notifications, hardcore mode configuration |

---

## 🎯 Work Categories

Tailored for backend developer workflow:

| Category | Category |
|----------|----------|
| Python | Django |
| FastAPI | Flask |
| PostgreSQL | MySQL |
| AWS | System Design |
| DSA | Interview Preparation |
| Job Applications | Resume Improvement |
| LinkedIn Networking | Portfolio Project |
| Open Source Contribution | Learning/Research |
| Other | |

---

## 💾 Data Storage

- **Database**: SQLite with WAL mode at `%APPDATA%/FocusForge/focusforge.db`
- **Logs**: Rotating file logs at `%APPDATA%/FocusForge/logs/`
- **Exports**: Saved to `%APPDATA%/FocusForge/exports/`

---

## 🤝 Contributing

This is a personal productivity tool, but feel free to fork and customize:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## 📄 License

This project is for personal use. Feel free to modify and adapt to your needs.

---

**Built with 🔥 for developers who grind.**
