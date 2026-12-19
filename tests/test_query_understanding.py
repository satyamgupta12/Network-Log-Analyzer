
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


@pytest.mark.parametrize(
    "query, expected_state",
    [
        ("Which BGP neighbor went down?", "DOWN"),
        ("Which interface came up?", "UP"),
        ("Which BGP neighbor recovered?", "UP"),
        ("Which OSPF adjacency was restored?", "UP"),
        ("Which SSH login failed?", "FAILURE"),
        ("Show authentication failure events", "FAILURE"),
        ("Which user successfully logged in?", "SUCCESS"),
        ("Which traffic was denied?", "DENIED"),
        ("What happened on R1?", None),
        ("Show interface up and down events", None),
        ("Which interface did not go down?", None),
        ("Show successful and failed logins", None),
        ("which bgp neighbor went down?", "DOWN"),
        ("Show events without failures", None),
    ],
)
def test_event_state_extraction(query, expected_state):

    understanding = QueryUnderstanding()

    result = understanding.analyze(query)

    assert result.event_state == expected_state

@pytest.mark.parametrize(
    "query, expected_state",
    [
        ("Which BGP neighbor went down?", "DOWN"),
        ("Which interface came up?", "UP"),
        ("Which BGP neighbor recovered?", "UP"),
        ("Which OSPF adjacency was restored?", "UP"),
        ("Which SSH login failed?", "FAILURE"),
        ("Show authentication failure events", "FAILURE"),
        ("Which user successfully logged in?", "SUCCESS"),
        ("Which traffic was denied?", "DENIED"),
        ("What happened on R1?", None),
        ("Show interface up and down events", None),
        ("Which interface did not go down?", None),
        ("Show successful and failed logins", None),
        ("which bgp neighbor went down?", "DOWN"),
        ("Show events without failures", None),
    ],
)
def test_event_state_extraction(query, expected_state):

    understanding = QueryUnderstanding()

    result = understanding.analyze(query)

    assert result.event_state == expected_state

@pytest.mark.parametrize(
    "query, expected_state",
    [
        ("Show interface failures", "DOWN"),
        ("Which BGP neighbor failed?", "DOWN"),
        ("Show OSPF failure events", "DOWN"),
        ("Show link failures", "DOWN"),
        ("Show interface recovery", "UP"),
        ("Show BGP recovery", "UP"),
        ("Show SSH login failures", "FAILURE"),
        ("Show authentication failures", "FAILURE"),
        ("Show all failures", None),
        ("Show interface and login failures", None),
    ],
)
def test_context_aware_event_extraction(query, expected_state):

    understanding = QueryUnderstanding()

    result = understanding.analyze(query)

    assert result.event_state == expected_state