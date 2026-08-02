# Multi-Agent Pipeline for Intraday Futures Strategy Generation

Automated system for generating, implementing, and validating intraday futures trading strategies using a three-agent pipeline powered by Claude.

**This is a collaborative project.** My contributions: system architecture design, idea evaluator logic and evaluation criteria, Python pipeline implementation, FastAPI web interface, and integration testing.

## Overview

Trading strategy development on proprietary platforms like MultiCharts (PowerLanguage) is slow and error-prone. This system automates the full pipeline from idea to production-ready code using three specialized AI agents working in sequence.

```
User Idea → [Idea Evaluator] → [Strategy Builder] → [Code Validator] → Ready Strategy
```

## Two Ways to Run

### Option A — Web Interface
```bash
pip install anthropic fastapi uvicorn python-multipart
set ANTHROPIC_API_KEY=your_key
python app.py
```
Open **http://localhost:8000** in your browser.

### Option B — Command Line
```bash
python main.py --instrument MNQ --idea "Your trading idea here"
python main.py --interactive
```

## Agents

### Idea Evaluator (`idea_evaluator.md`)
Evaluates trading ideas — accepts (max 4 entry conditions, clear hypothesis), adapts (>4 conditions), or rejects (no rationale).

### Strategy Builder (`strategy_builder.md`)
Implements strategies in PowerLanguage. Two modes: `strategy` (new code) and `logger` (adds CSV trade logger for optimization).

### Code Validator (`code_validator.md`)
Validates generated code for syntax errors, logic bugs, look-ahead bias, and intraday compliance before use.

## Project Structure

```
├── app.py                    # FastAPI web server
├── main.py                   # CLI entry point
├── idea_evaluator.md         # Idea Evaluator prompt
├── strategy_builder.md       # Strategy Builder prompt
├── code_validator.md         # Code Validator prompt
├── settings.json             # Claude Code configuration
├── src/
│   ├── pipeline.py           # Orchestrator (Evaluator → Builder → Validator loop)
│   ├── utils.py              # Utilities
│   ├── ui.html               # Web interface
│   └── agents/
│       ├── analyst.py
│       ├── coder.py
│       └── reviewer.py
└── agent_docs/
    ├── filters.md
    ├── pl_reserved.md
    ├── example_strategy.txt
    └── PipelineTradeLogger_v5.txt
```

## Supported Instruments

| Instrument | Stop-Loss | TP Multiplier |
|------------|-----------|---------------|
| MNQ / NQ   | $2,000    | 3x            |
| MES / ES   | $500      | 3x            |
| MGC / GC   | $300      | 3x            |
| MCL / CL   | $200      | 3x            |
| MYM / YM   | $300      | 3x            |
| M2K / RTY  | $300      | 3x            |

## Built-in Risk Management

Every strategy automatically includes:
- Trading window: 08:30–14:30 ET (hardcoded)
- Max 1 trade per day (TradeToday flag)
- 1 micro-contract fixed sizing
- SetStopLoss(sl) + SetProfitTarget(sl × mult)
- EOD exit at 14:55 ET + SetExitOnClose

## Why This Project

Writing PowerLanguage strategies manually is repetitive and error-prone. Common bugs — simultaneous stop orders, recursive functions inside conditionals, look-ahead bias — are easy to introduce and hard to catch. This pipeline eliminates them systematically through automated validation.
