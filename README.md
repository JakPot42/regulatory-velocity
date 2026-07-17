# Regulatory Velocity Tracker

**Regulatory Velocity Tracker measures how fast a slice of federal regulation is changing, not just what changed.** Most compliance teams react to individual rule changes one at a time. Nobody measures the *rate* — whether, say, export-control rulemaking is accelerating this quarter versus its own historical baseline. That acceleration signal is what tells a team it needs to staff and budget differently, and it doesn't exist in other tools.

## What it does

- Pulls rulemaking activity for a regulatory domain from the Federal Register API
- Builds a monthly time series of publication counts
- Flags domains whose recent activity is unusually high relative to their own historical baseline, using a z-score against a rolling mean
- Generates a plain-language "regulatory climate" brief explaining what's driving a change in pace

Tracks domains like CMMC, ITAR, DFARS, BIS export controls, and SEAD.

## How it works

The velocity math (time series, baseline, z-score) is fully deterministic; Claude only narrates the already-computed numbers into a brief. Missing months are tracked as genuinely unknown rather than counted as zero, so a failed data fetch can't masquerade as a quiet regulatory month and corrupt the baseline. The demo runs with no API key.

## Usage

```bash
pip install -r requirements.txt
python main.py demo
```

Live mode pulls real Federal Register data; set `ANTHROPIC_API_KEY` to enable the AI-written brief.

## About

Regulatory Velocity Tracker is a command-line tool, part of a portfolio of national-security and defense-compliance software.
