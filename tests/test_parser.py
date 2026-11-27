import pytest

from log_analyzer.parser import parse_log


def test_parse_valid_log():

    raw_log = (
        "2026-11-27T09:15:22Z R1 "
        "%LINK-3-UPDOWN: Interface GigabitEthernet0/1, "
        "changed state to down"
    )

    result = parse_log(raw_log)

    assert result.hostname == "R1"
    assert result.facility == "LINK"
    assert result.severity == 3
    assert result.mnemonic == "UPDOWN"
    assert "GigabitEthernet0/1" in result.message


def test_invalid_log():

    raw_log = "This is not a valid network log"

    with pytest.raises(ValueError):
        parse_log(raw_log)