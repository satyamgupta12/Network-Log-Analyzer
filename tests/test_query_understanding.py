
import pytest

from log_analyzer.query_understanding import (
    QueryUnderstanding,
)


def test_extract_hostname():
    analyzer = QueryUnderstanding()

    result = analyzer.analyze(
        "What events were recorded on R1?"
    )

    assert result.hostname == "R1"
    assert result.facility is None


def test_extract_protocol():
    analyzer = QueryUnderstanding()

    result = analyzer.analyze(
        "Which OSPF neighbor went down?"
    )

    assert result.hostname is None
    assert result.facility == "OSPF"


def test_extract_hostname_and_protocol():
    analyzer = QueryUnderstanding()

    result = analyzer.analyze(
        "Which BGP neighbor went down on R2?"
    )

    assert result.hostname == "R2"
    assert result.facility == "BGP"


def test_case_insensitive_query():
    analyzer = QueryUnderstanding()

    result = analyzer.analyze(
        "show bgp events on r2"
    )

    assert result.hostname == "R2"
    assert result.facility == "BGP"


def test_no_metadata():
    analyzer = QueryUnderstanding()

    result = analyzer.analyze(
        "Summarize network logs"
    )

    assert result.hostname is None
    assert result.facility is None


def test_multiple_hostnames():
    analyzer = QueryUnderstanding()

    result = analyzer.analyze(
        "Compare events on R1 and R2"
    )

    assert result.hostname is None


def test_multiple_protocols():
    analyzer = QueryUnderstanding()

    result = analyzer.analyze(
        "Compare BGP and OSPF events"
    )

    assert result.facility is None


def test_repeated_hostname():
    analyzer = QueryUnderstanding()

    result = analyzer.analyze(
        "What happened on R1? Is R1 down?"
    )

    assert result.hostname == "R1"


def test_empty_query():
    analyzer = QueryUnderstanding()

    with pytest.raises(ValueError):
        analyzer.analyze("   ")
