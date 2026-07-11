# AI Data Analysis Assistant (Track A - Explorer)

## How to Run
1. Install dependencies: `py -m pip install -r requirements.txt` (Windows) or `pip install -r requirements.txt`
2. Run: `py main.py` (Windows) or `python main.py`
3. When prompted, choose a chart type (1-4).

## Features
- Loads CSV dataset and shows summary (rows, columns, missing values, dtypes)
- Calculates statistics (mean, max, counts, category distribution)
- Answers 3 predefined natural language questions:
  - **Rule-based** by default (pure Python + pandas logic — always accurate, no API needed)
  - **AI-assisted** if `ANTHROPIC_API_KEY` is set — Claude phrases the answer using the
    precomputed facts (so it stays accurate, never hallucinates numbers)
- **Multiple chart options**: bar, pie, line, histogram (bonus feature)
- **Error handling**: missing/empty/malformed CSV, missing columns, bad chart choice all handled gracefully (bonus feature)
- **Optional AI explanation**: if `ANTHROPIC_API_KEY` environment variable is set, uses Claude API
  to generate the explanation; otherwise automatically falls back to a rule-based explanation
  so the project always runs without any manual code changes (bonus feature)

## Enabling the Claude API explanation (optional)
Set your API key before running:
```
# Windows PowerShell
$env:ANTHROPIC_API_KEY="your-key-here"
py main.py

# Mac/Linux
export ANTHROPIC_API_KEY="your-key-here"
python main.py
```
If no key is set, the project still runs perfectly using the rule-based explanation.

## Project Structure
```
main.py
analysis.py
visualization.py
dataset.csv
requirements.txt
charts/
```
