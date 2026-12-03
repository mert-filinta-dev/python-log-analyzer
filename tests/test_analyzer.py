import json
from main import analyze_lines, format_report, main

SAMPLE_LINES = [
    "INFO User logged in 192.168.1.10",
    "ERROR Database failed 192.168.1.15",
    "WARNING Disk full 192.168.1.10",
    "INFO Request success 192.168.1.20",
    "ERROR Timeout 192.168.1.15",
    "INFO Logout 192.168.1.10",
]


def test_counts_each_level_and_error_rate():
    stats = analyze_lines(SAMPLE_LINES)
    assert stats["error_count"] == 2
    assert stats["warning_count"] == 1
    assert stats["info_count"] == 3
    assert stats["total_lines"] == 6
    assert stats["error_rate"] == 33.33


def test_top_ips_sorted_by_frequency():
    stats = analyze_lines(SAMPLE_LINES)
    top_ip, top_count = stats["top_ips"][0]
    assert top_ip == "192.168.1.10"
    assert top_count == 3


def test_invalid_ipv4_octets_are_filtered_out():
    stats = analyze_lines(["ERROR Bad addr 999.999.1.1 vs valid 10.0.0.5"])
    ips = dict(stats["top_ips"])
    assert "999.999.1.1" not in ips
    assert ips["10.0.0.5"] == 1


def test_top_error_signatures_extracted():
    stats = analyze_lines(
        [
            "ERROR Database failed 10.0.0.1",
            "ERROR Database failed 10.0.0.2",
            "ERROR Timeout 10.0.0.3",
        ]
    )
    assert stats["top_errors"][0] == ("Database failed", 2)


def test_handles_empty_input():
    stats = analyze_lines([])
    assert stats["total_lines"] == 0
    assert stats["error_count"] == 0
    assert stats["error_rate"] == 0.0
    assert stats["top_ips"] == []


def test_lines_without_any_level_or_ip_are_ignored_in_counts():
    stats = analyze_lines(["just some text", "more text"])
    assert stats["error_count"] == 0
    assert stats["warning_count"] == 0
    assert stats["info_count"] == 0
    assert stats["top_ips"] == []


def test_line_with_multiple_ips_counts_each():
    stats = analyze_lines(["ERROR relay from 10.0.0.1 to 10.0.0.2"])
    ips = dict(stats["top_ips"])
    assert ips["10.0.0.1"] == 1
    assert ips["10.0.0.2"] == 1


def test_json_and_markdown_report_formats():
    stats = analyze_lines(SAMPLE_LINES)
    as_json = json.loads(format_report(stats, fmt="json"))
    assert as_json["error_count"] == 2
    assert as_json["top_ips"][0] == {"ip": "192.168.1.10", "count": 3}

    as_md = format_report(stats, fmt="markdown")
    assert "# Log Analysis Report" in as_md
    assert "`192.168.1.10`: 3" in as_md


def test_cli_max_errors_exit_code(tmp_path):
    log_file = tmp_path / "sample.log"
    log_file.write_text("\n".join(SAMPLE_LINES), encoding="utf-8")
    assert main([str(log_file), "--format", "json", "--max-errors", "5"]) == 0
    assert main([str(log_file), "--format", "json", "--max-errors", "1"]) == 1
