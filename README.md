# LinkedIn Worker

Autonomous LinkedIn outreach tool. Scrapes search results, generates personalized messages and comments via Claude AI, and sends DMs via browser automation.

Works on **Windows**, **macOS**, and **Ubuntu/Linux**.

---

## How it works

There are 3 main workflows:

**`run`** — DM your existing 1st-degree connections
Searches LinkedIn people by URL, filters by ICP (title/keywords), generates a personalized DM per profile, sends it.

**`connect`** — Comment on strangers' posts + send Connect requests
Searches posts by keywords, generates a relevant comment, posts it, and optionally sends a Connect request to the author.

**`dm-recent`** — Follow up with new connections
Finds connections added in the last N days, generates a personalized DM, sends it.

**Typical flow:**
1. `linkedin-worker connect` — comment on posts, send Connect requests
2. Wait a few days
3. `linkedin-worker dm-recent` — DM everyone who accepted

---

## Quick Start

### macOS / Linux
```bash
git clone https://github.com/ErnestasVertex/Linkedin.git
cd Linkedin
./setup.sh
```

### Windows
```cmd
git clone https://github.com/ErnestasVertex/Linkedin.git
cd Linkedin
setup.bat
```

The script installs all dependencies, Chromium browser, and creates config files from templates.

---

## Prerequisites

- **Python 3.11+** — [download](https://www.python.org/downloads/) (Windows: check "Add Python to PATH")
- **Git** — [download](https://git-scm.com/downloads)
- **Anthropic API key** — get at [console.anthropic.com](https://console.anthropic.com/settings/keys) (requires $5 minimum balance)

---

## Manual Setup

### 1. Clone and enter the repo
```bash
git clone https://github.com/ErnestasVertex/Linkedin.git
cd Linkedin
```

### 2. Create virtual environment

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

### 3. Install the package
```bash
pip install -e .
```

### 4. Install Playwright browser
```bash
playwright install chromium
```

**Ubuntu/Linux only** — also install system dependencies:
```bash
playwright install-deps chromium
```

### 5. Set up API key
```bash
cp .env.example .env
```

Edit `.env`:
```
ANTHROPIC_API_KEY=sk-ant-api03-your-key-here
```

### 6. Configure your campaign
```bash
cp config.template.yaml config.yaml
```

Edit `config.yaml`. The file has comments on every field. Key things to fill in:

| Field | What it is |
|---|---|
| `campaign.context` | Who you are + what you want (Claude uses this to write messages) |
| `campaign.search_url` | LinkedIn search URL (search on LinkedIn, copy URL from browser) |
| `voice.sample_message` | Example message in your writing style |
| `connect_campaign.keywords` | Keywords to search posts by |

### 7. Log in to LinkedIn
```bash
linkedin-worker login
```

Opens a browser window. Log in manually, then press Enter in the terminal. Cookies are saved to `data/cookies/` and reused on future runs.

> Always activate the virtual environment first before running any command.

---

## Running

### DM existing connections
```bash
linkedin-worker run --dry-run    # Preview — generates messages but doesn't send
linkedin-worker run              # Full run — sends DMs
```

### Comment on posts + send Connect requests
```bash
linkedin-worker connect --dry-run        # Preview
linkedin-worker connect                  # Full run
linkedin-worker connect --no-connect     # Only post comments, skip Connect requests
```

### DM recent new connections
```bash
linkedin-worker dm-recent --dry-run      # Preview
linkedin-worker dm-recent                # Full run
linkedin-worker dm-recent --days 7       # Only connections from last 7 days (default: 14)
```

### Utility commands
```bash
linkedin-worker status    # Show stats: how many messages sent, errors, etc.
linkedin-worker export    # Export all outreach data to CSV
```

---

## Options

| Flag | Description | Available in |
|---|---|---|
| `--dry-run` | Generate without sending | run, connect, dm-recent |
| `--no-headless` | Show the browser window | run, connect, dm-recent |
| `--batch-size N` | Override batch size | run, connect |
| `--config path.yaml` | Use a different config file | all |
| `--max-pages N` | Override max search pages | run |
| `--no-connect` | Skip Connect requests (comments only) | connect |
| `--keywords "text"` | Override search keywords | connect |
| `--days N` | Max age of recent connections | dm-recent |

---

## Safety tips

- Use conservative delays (`min_delay_seconds: 45`, `max_delay_seconds: 120`) — don't go below 30s
- Don't exceed 20–40 Connect requests per day
- Don't exceed 50–100 comments per day
- Always test with `--dry-run` first
- Run with visible browser (`headless: false`) — LinkedIn can detect headless browsers

---

## Cost estimate

Using Claude Sonnet via Anthropic API:
- ~200 messages ≈ **$0.60**
- Input: ~$3 / 1M tokens, Output: ~$15 / 1M tokens

---

## Troubleshooting

**"ANTHROPIC_API_KEY not set"**
Make sure `.env` exists in the project root with your key.

**Playwright browser not found**
Run `playwright install chromium` again.

**Linux: missing system libraries**
Run `playwright install-deps chromium`.

**"Not logged in"**
Run `linkedin-worker login` and log in manually. Cookies expire — re-login if needed.

**Browser window doesn't open on Linux server**
The app already passes `--no-sandbox`. If you have no display, use `--no-headless` with Xvfb or run in headless mode in `config.yaml`.

---

## Project structure

```
src/linkedin_worker/
├── cli.py              # CLI entry point (login, run, connect, dm-recent, status, export)
├── config.py           # Config loader
├── browser/
│   ├── session.py      # Playwright session + cookie management
│   ├── linkedin_pages.py  # Page objects (search, profile, messaging, comments)
│   └── rate_limiter.py # Random delays + daily caps
├── scraper/
│   ├── models.py       # Data models
│   ├── connections.py  # Scrape your connections list
│   ├── profile.py      # Scrape individual profiles
│   └── search_results.py  # Scrape search results
├── messaging/
│   ├── generator.py    # Generate DMs via Claude API
│   ├── prompts.py      # DM prompt templates
│   ├── comment_generator.py  # Generate comments via Claude API
│   ├── comment_prompts.py    # Comment prompt templates
│   └── sender.py       # Send messages via browser
└── tracking/
    └── store.py        # SQLite tracking (who was messaged, stats, errors)
```
