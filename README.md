# Python Log Analyzer

A command-line tool that analyzes server log files and generates reports.

## Features
- Counts ERROR, WARNING, and INFO log levels
- Extracts IP addresses from logs
- Shows top 5 most frequent IPs

## Technologies
- Python 3
- Collections
- Regex

## Usage
```bash
python main.py
```

## Testing
The counting/regex logic lives in `analyze_lines()`, separate from the file
I/O and printing, so it's tested against plain lists of strings.

```bash
pip install -r requirements-dev.txt
pytest
```

## Sample Output
Running against the included `logs.txt`:

```
=== LOG ANALYSIS REPORT ===
Total lines: 6
ERROR: 2
WARNING: 1
INFO: 3

Top IPs:
192.168.1.10 -> 3
192.168.1.15 -> 2
192.168.1.20 -> 1
```

## License
MIT