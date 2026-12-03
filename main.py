from __future__ import annotations

import argparse
from collections import Counter
import json
import re
import sys

IP_PATTERN = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
ERROR_MSG_PATTERN = re.compile(r"\bERROR[:\s-]+(.+?)(?:\s+\b\d{1,3}(?:\.\d{1,3}){3}\b|$)")


def _valid_ipv4(ip: str) -> bool:
    return all(0 <= int(octet) <= 255 for octet in ip.split("."))


def analyze_lines(lines, top_n: int = 5):
    """Compute level counts, error rate, top error signatures, and top IPs."""
    error_count = 0
    warning_count = 0
    info_count = 0
    ip_list: list[str] = []
    error_messages: list[str] = []

    for raw in lines:
        line = raw.strip()

        if "ERROR" in line:
            error_count += 1
            match = ERROR_MSG_PATTERN.search(line)
            if match:
                error_messages.append(match.group(1).strip())
        elif "WARNING" in line:
            warning_count += 1
        elif "INFO" in line:
            info_count += 1

        ips = [ip for ip in IP_PATTERN.findall(line) if _valid_ipv4(ip)]
        ip_list.extend(ips)

    total = len(lines)
    error_rate = round((error_count / total) * 100, 2) if total else 0.0

    return {
        "total_lines": total,
        "error_count": error_count,
        "warning_count": warning_count,
        "info_count": info_count,
        "error_rate": error_rate,
        "top_ips": Counter(ip_list).most_common(top_n),
        "top_errors": Counter(error_messages).most_common(top_n),
    }


def format_report(stats: dict, fmt: str = "text") -> str:
    """Render analysis stats as plain text, JSON, or Markdown."""
    if fmt == "json":
        payload = {
            **stats,
            "top_ips": [{"ip": ip, "count": cnt} for ip, cnt in stats["top_ips"]],
            "top_errors": [
                {"message": msg, "count": cnt} for msg, cnt in stats.get("top_errors", [])
            ],
        }
        return json.dumps(payload, indent=2)

    if fmt == "markdown":
        rows = [
            "# Log Analysis Report",
            "",
            f"- **Total lines:** {stats['total_lines']}",
            f"- **ERROR:** {stats['error_count']} ({stats.get('error_rate', 0.0)}%)",
            f"- **WARNING:** {stats['warning_count']}",
            f"- **INFO:** {stats['info_count']}",
            "",
            "## Top IPs",
        ]
        for ip, count in stats["top_ips"]:
            rows.append(f"- `{ip}`: {count}")
        return "\n".join(rows)

    out = [
        "\n=== LOG ANALYSIS REPORT ===",
        f"Total lines: {stats['total_lines']}",
        f"ERROR: {stats['error_count']} ({stats.get('error_rate', 0.0)}%)",
        f"WARNING: {stats['warning_count']}",
        f"INFO: {stats['info_count']}",
        "\nTop IPs:",
    ]
    for ip, count in stats["top_ips"]:
        out.append(f"{ip} -> {count}")
    return "\n".join(out)


def print_report(stats: dict, fmt: str = "text") -> None:
    print(format_report(stats, fmt=fmt))


def analyze_logs(file_path: str, top_n: int = 5, fmt: str = "text") -> dict:
    with open(file_path, "r", encoding="utf-8") as file:
        lines = file.readlines()

    stats = analyze_lines(lines, top_n=top_n)
    print_report(stats, fmt=fmt)
    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyze server/application log files.")
    parser.add_argument("file", nargs="?", default="logs.txt", help="Path to log file")
    parser.add_argument(
        "--format",
        choices=("text", "json", "markdown"),
        default="text",
        help="Output report format",
    )
    parser.add_argument("--top", type=int, default=5, help="Number of top IPs/errors")
    parser.add_argument(
        "--max-errors",
        type=int,
        default=None,
        help="Exit with code 1 if ERROR count exceeds this threshold (for CI pipelines)",
    )
    args = parser.parse_args(argv)

    stats = analyze_logs(args.file, top_n=args.top, fmt=args.format)
    if args.max_errors is not None and stats["error_count"] > args.max_errors:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
