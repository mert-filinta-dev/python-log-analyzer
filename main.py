from collections import Counter
import re

def analyze_logs(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        logs = file.readlines()

    error_count = 0
    warning_count = 0
    info_count = 0
    ip_list = []

    for line in logs:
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

    print("\n=== LOG ANALYSIS REPORT ===")
    print(f"Total lines: {len(logs)}")
    print(f"ERROR: {error_count}")
    print(f"WARNING: {warning_count}")
    print(f"INFO: {info_count}")

    print("\nTop IPs:")
    for ip, count in ip_counter.most_common(5):
        print(f"{ip} -> {count}")


if __name__ == "__main__":
    analyze_logs("logs.txt")
