# Multi-Agent Pipeline for Intraday Futures Strategy Generation

Automated system for generating, implementing, and validating intraday futures trading strategies using a three-agent pipeline powered by Claude.

## Overview

Trading strategy development on proprietary platforms like MultiCharts (PowerLanguage) is slow and error-prone. This system automates the full pipeline from idea to production-ready code using three specialized AI agents working in sequence.

This is a collaborative project. My contributions: system architecture design, analyst agent logic and evaluation criteria, and integration testing.

```
User Idea → [Analyst] → [Coder] → [Reviewer] → Ready Strategy
```

Each agent has a single responsibility and passes structured output to the next. The pipeline catches errors automatically before any strategy reaches backtesting.

---

## Agents

### Analyst
Evaluates trading ideas for viability as intraday futures strategies.

- Accepts or rejects ideas based on structured criteria (max 4 entry conditions, clear market hypothesis, real-time data availability)
- Adapts ideas that are viable but need reformulation
- Outputs a standardized strategy specification passed to the Coder

### Coder
Implements strategies in PowerLanguage (MultiCharts) from the Analyst's specification.

Works in two modes:
- **`strategy`** — writes clean strategy code from scratch
- **`logger`** — adds a CSV trade logger to an existing strategy for parameter optimization

Automatically enforces all intraday constraints: trading window (08:30–14:30 ET), one-trade-per-day filter, Triple-Barrier exit (fixed-$ stop-loss, take-profit, EOD close), 1 micro-contract sizing.

### Reviewer
Validates the generated PowerLanguage code before it is used.

Checks for:
- Syntax errors (unclosed blocks, missing semicolons, reserved word conflicts)
- Logic errors (look-ahead bias, division by zero, unreachable conditions)
- Critical runtime bugs (simultaneous long/short stop orders on the same bar, `MarketPosition[N]` usage, recursive functions inside conditionals)
- Compliance with all intraday standards

---

## Supported Instruments

| Instrument | Default Stop-Loss | Default TP Multiplier |
|------------|------------------|-----------------------|
| MES / ES   | $500             | 3x                    |
| MNQ / NQ   | $2,000           | 3x                    |
| MGC / GC   | $300             | 3x                    |
| MCL / CL   | $200             | 3x                    |
| MYM / YM   | $300             | 3x                    |
| M2K / RTY  | $300             | 3x                    |

---

## Built-in Risk Management (all strategies)

Every generated strategy automatically includes:

```
Trading window:   08:30 ET – 14:30 ET (hardcoded)
Max trades/day:   1 (TradeToday flag)
Position size:    1 micro-contract (fixed)
Stop-loss:        SetStopLoss(sl)           — fixed $ per contract
Take-profit:      SetProfitTarget(sl * mult) — sl × multiplier
EOD exit:         Forced close at 14:55 ET + SetExitOnClose
```

---

## CSV Logger (optimization mode)

After a strategy passes review, the Coder can add a CSV trade logger for parameter optimization. The logger records per-trade data with up to 4 optimizable parameters:

```
ComboID, Val1, Val2, Val3, Val4, EntryDateTime, ExitDateTime,
Direction, PnL, MAE, MFE, ExitReason, Contracts
```

`ExitReason` is automatically classified as `TP`, `SL`, or `EOD`.

---

## Project Structure

```
agents/
├── analyst.md          # Analyst agent prompt
├── coder.md            # Coder agent prompt (strategy + logger modes)
├── reviewer.md         # Reviewer agent prompt (strategy + logger modes)
├── settings.json       # Claude Code agent team configuration
└── agent_docs/
    ├── filters.md              # Catalogue of reusable entry filters
    ├── pl_reserved.md          # PowerLanguage reserved words reference
    ├── example_strategy.txt    # Code style reference
    └── PipelineTradeLogger_v5.txt  # Logger template
```

---

## Requirements

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) (CLI)
- Anthropic API key
- MultiCharts with PowerLanguage (for running generated strategies)

---

## Setup

```bash
# Install Claude Code
npm install -g @anthropic-ai/claude-code

# Navigate to agents folder
cd path/to/agents

# Start Claude Code (login on first run)
claude
```

---

## Usage

Once Claude Code is running, describe your trading idea to the team lead:

**Example:**
```
Instrument: MNQ
Idea: Enter long when price breaks above the high of the first 15-minute bar,
      filtered by 50-period EMA trend. Only take longs above EMA, only shorts below.
```

The pipeline will:
1. **Analyst** evaluates the idea and produces a structured specification
2. **Coder** writes the PowerLanguage strategy
3. **Reviewer** validates the code
4. If errors found — Coder fixes and Reviewer re-checks
5. Final code is ready to paste into MultiCharts

---

## Example Output

```pascal
Inputs:
    EMAPeriod(50),
    sl(2000),
    mult(3);

Variables:
    TradeToday(false),
    FirstBarHigh(0),
    EMAVal(0);

EMAVal = XAverage(Close, EMAPeriod);

if Date <> Date[1] then begin
    TradeToday = false;
    FirstBarHigh = 0;
end;

if Time = 830 then
    FirstBarHigh = High;

if Time >= 830 and Time <= 1430 and not TradeToday then begin
    if Close > EMAVal and Close > FirstBarHigh and FirstBarHigh > 0 then begin
        Buy("EN_L") 1 contracts next bar at market;
        TradeToday = true;
    end;
end;

if MarketPosition = 1 and Time >= 1455 then
    Sell("EOD_L") next bar at market;

SetExitOnClose;
SetStopLoss(sl);
SetProfitTarget(sl * mult);
```

---

## Why This Project

Writing PowerLanguage strategies manually is repetitive and error-prone. Common bugs — simultaneous stop orders causing double entries, recursive functions inside conditionals, look-ahead bias — are easy to introduce and hard to catch manually. This pipeline eliminates them systematically through automated review, while the structured agent roles ensure consistent code quality across all generated strategies.
