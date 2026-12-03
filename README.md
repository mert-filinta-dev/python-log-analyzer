# Python Log Analyzer

[![tests](https://github.com/mert-filinta-dev/python-log-analyzer/actions/workflows/tests.yml/badge.svg)](https://github.com/mert-filinta-dev/python-log-analyzer/actions/workflows/tests.yml)

Zero-dependency command-line tool that parses server and application log files to surface severity distributions, error rates, top error signatures, and frequent client IPs.

## Features
- Counts `ERROR`, `WARNING`, and `INFO` log levels and computes overall error rate (`%`)
- Validates IPv4 octets (`0–255`) and ranks top client IPs
- Groups recurring `ERROR` message signatures
- Exports reports as **Plain Text**, **JSON**, or **Markdown** (`--format`)
- Supports CI quality gates via `--max-errors` non-zero exit code

## Usage

```bash
# Default plain-text report on logs.txt
python main.py

# Export structured JSON or Markdown report
python main.py path/to/app.log --format json --top 10
python main.py path/to/app.log --format markdown

# Fail CI pipeline if more than 0 errors occur
python main.py path/to/app.log --max-errors 0
```

## Testing

```bash
pip install -r requirements-dev.txt
pytest -q
```

## License
MIT
