
from log_analyzer.parser import parse_log
from log_analyzer.log_ids import generate_point_id


def test_same_log_generates_same_id():
    raw_log = (
        "2026-11-27T09:15:22Z R1 "
        "%LINK-3-UPDOWN: Interface GigabitEthernet0/1 down"
    )

    log1 = parse_log(raw_log)
    log2 = parse_log(raw_log)

    assert generate_point_id(log1) == generate_point_id(log2)


def test_different_dates_generate_different_ids():
    log1 = parse_log(
        "2026-11-27T09:15:22Z R1 "
        "%LINK-3-UPDOWN: Interface GigabitEthernet0/1 down"
    )

    log2 = parse_log(
        "2026-11-28T09:15:22Z R1 "
        "%LINK-3-UPDOWN: Interface GigabitEthernet0/1 down"
    )

    assert generate_point_id(log1) != generate_point_id(log2)


def test_different_interfaces_generate_different_ids():
    log1 = parse_log(
        "2026-11-27T09:15:22Z R1 "
        "%LINK-3-UPDOWN: Interface GigabitEthernet0/1 down"
    )

    log2 = parse_log(
        "2026-11-27T09:15:22Z R1 "
        "%LINK-3-UPDOWN: Interface GigabitEthernet0/2 down"
    )

    assert generate_point_id(log1) != generate_point_id(log2)


def test_different_facilities_generate_different_ids():
    log1 = parse_log(
        "2026-11-27T09:15:22Z R1 "
        "%LINK-3-UPDOWN: Interface GigabitEthernet0/1 down"
    )

    log2 = parse_log(
        "2026-11-27T09:15:22Z R1 "
        "%LINEPROTO-3-UPDOWN: Interface GigabitEthernet0/1 down"
    )

    assert generate_point_id(log1) != generate_point_id(log2)
