from collections import Counter
import re


def analyze_lines(lines):
    """Compute level counts and top IPs for a list of log lines.

    Pulled out of analyze_logs() so the counting/regex logic can be unit
    tested against a plain list of strings, without touching the filesystem.
    """
    error_count = 0
    warning_count = 0
    info_count = 0
    ip_list = []

    for line in lines:
        line = line.strip()

        if "ERROR" in line:
            error_count += 1
        elif "WARNING" in line:
            warning_count += 1
        elif "INFO" in line:
            info_count += 1

        ips = re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", line)
        ip_list.extend(ips)

    ip_counter = Counter(ip_list)

    return {
        "total_lines": len(lines),
        "error_count": error_count,
        "warning_count": warning_count,
        "info_count": info_count,
        "top_ips": ip_counter.most_common(5),
    }


def print_report(stats):
    print("\n=== LOG ANALYSIS REPORT ===")
    print(f"Total lines: {stats['total_lines']}")
    print(f"ERROR: {stats['error_count']}")
    print(f"WARNING: {stats['warning_count']}")
    print(f"INFO: {stats['info_count']}")

    print("\nTop IPs:")
    for ip, count in stats["top_ips"]:
        print(f"{ip} -> {count}")


def analyze_logs(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        lines = file.readlines()

    stats = analyze_lines(lines)
    print_report(stats)
    return stats


if __name__ == "__main__":
    analyze_logs("logs.txt")
