from main import analyze_lines

SAMPLE_LINES = [
    "INFO User logged in 192.168.1.10",
    "ERROR Database failed 192.168.1.15",
    "WARNING Disk full 192.168.1.10",
    "INFO Request success 192.168.1.20",
    "ERROR Timeout 192.168.1.15",
    "INFO Logout 192.168.1.10",
]


def test_counts_each_level_correctly():
    stats = analyze_lines(SAMPLE_LINES)
    assert stats["error_count"] == 2
    assert stats["warning_count"] == 1
    assert stats["info_count"] == 3
    assert stats["total_lines"] == 6


def test_top_ips_sorted_by_frequency():
    stats = analyze_lines(SAMPLE_LINES)
    top_ip, top_count = stats["top_ips"][0]
    assert top_ip == "192.168.1.10"
    assert top_count == 3


def test_handles_empty_input():
    stats = analyze_lines([])
    assert stats["total_lines"] == 0
    assert stats["error_count"] == 0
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
