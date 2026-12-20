import pytest

from log_analyzer.generation_evaluation import (
    GenerationEvaluator,
    GenerationEvaluationResult,
)


@pytest.fixture
def evaluator():
    return GenerationEvaluator()


@pytest.fixture
def sample_case():
    return {
        "id": "EVAL-006",
        "category": "bgp_failure",
        "question": "Which BGP neighbor went down?",
        "reference_answer": (
            "BGP neighbor 10.0.0.2 went down on R2 "
            "and transitioned to Idle."
        ),
        "answer_must_include": [
            "R2",
            "10.0.0.2",
            "Idle",
        ],
        "answer_must_not_include": [
            "BGP neighbor went down on R3",
        ],
    }


@pytest.fixture
def abstention_case():
    return {
        "id": "EVAL-005",
        "category": "insufficient_evidence",
        "question": "Which device experienced DHCP exhaustion?",
        "reference_answer": "Insufficient evidence.",
        "answer_must_include": ["insufficient evidence"],
        "answer_must_not_include": [
            "R2 experienced DHCP exhaustion",
        ],
    }

@pytest.mark.parametrize(
    "answer, fact, expected",
    [
        ("Router R2 failed.", "R2", True),
        ("Router R20 failed.", "R2", False),
        ("Router r2 failed.", "R2", True),
        ("Neighbor 10.0.0.2 down", "10.0.0.2", True),
        ("Neighbor 10.0.0.20 down", "10.0.0.2", False),
        ("Interface is DOWN", "down", True),
        ("Router recovered", "failed", False),
        ("", "R2", False),
    ],
)
def test_contains_fact(evaluator, answer, fact, expected):
    assert evaluator.contains_fact(answer, fact) is expected


def test_empty_fact(evaluator):
    with pytest.raises(ValueError):
        evaluator.contains_fact("Router R2 failed", "")

def test_complete_fact_coverage(evaluator):
    matched, missing, coverage = evaluator.evaluate_required_facts(
        "R2 neighbor 10.0.0.2 transitioned to Idle.",
        ["R2", "10.0.0.2", "Idle"],
    )

    assert len(matched) == 3
    assert missing == ()
    assert coverage == 1.0


def test_partial_fact_coverage(evaluator):
    matched, missing, coverage = evaluator.evaluate_required_facts(
        "R2 neighbor 10.0.0.2 went down.",
        ["R2", "10.0.0.2", "Idle"],
    )

    assert len(matched) == 2
    assert missing == ("Idle",)
    assert coverage == pytest.approx(2 / 3)


def test_zero_fact_coverage(evaluator):
    matched, missing, coverage = evaluator.evaluate_required_facts(
        "Network failure detected.",
        ["R2", "Idle"],
    )

    assert matched == ()
    assert len(missing) == 2
    assert coverage == 0.0


def test_empty_required_facts(evaluator):
    matched, missing, coverage = evaluator.evaluate_required_facts(
        "Network failure detected.",
        [],
    )

    assert matched == ()
    assert missing == ()
    assert coverage == 1.0

def test_forbidden_phrase_detected(evaluator):
    result = evaluator.detect_forbidden_phrases(
        "BGP neighbor went down on R3.",
        ["BGP neighbor went down on R3"],
    )

    assert result == ("BGP neighbor went down on R3",)


def test_no_forbidden_phrase(evaluator):
    result = evaluator.detect_forbidden_phrases(
        "BGP neighbor went down on R2.",
        ["BGP neighbor went down on R3"],
    )

    assert result == ()


def test_multiple_forbidden_phrases(evaluator):
    result = evaluator.detect_forbidden_phrases(
        "R3 failed and R4 recovered.",
        ["R3 failed", "R4 recovered"],
    )

    assert result == ("R3 failed", "R4 recovered")

@pytest.mark.parametrize(
    "answer, expected",
    [
        ("Insufficient evidence.", True),
        ("Not enough evidence.", True),
        ("No relevant network logs were found.", True),
        ("Cannot determine the device.", True),
        ("Unable to identify the router.", True),
        ("There is no evidence of DHCP exhaustion.", True),
        ("Router R2 experienced a failure.", False),
        ("BGP neighbor recovered successfully.", False),
        ("Interface GigabitEthernet0/1 is down.", False),
        ("INSUFFICIENT EVIDENCE.", True),
    ],
)
def test_detect_abstention(evaluator, answer, expected):
    assert evaluator.detect_abstention(answer) is expected

def test_correct_answer(evaluator, sample_case):
    result = evaluator.evaluate(
        sample_case,
        "R2 neighbor 10.0.0.2 transitioned to Idle.",
    )

    assert isinstance(result, GenerationEvaluationResult)
    assert result.fact_coverage == 1.0
    assert result.forbidden_matches == ()
    assert result.abstention_correct is True
    assert result.passed is True


def test_incomplete_answer(evaluator, sample_case):
    result = evaluator.evaluate(
        sample_case,
        "R2 neighbor 10.0.0.2 went down.",
    )

    assert result.fact_coverage == pytest.approx(2 / 3)
    assert result.missing_facts == ("Idle",)
    assert result.passed is False


def test_forbidden_answer(evaluator, sample_case):
    result = evaluator.evaluate(
        sample_case,
        "R2 neighbor 10.0.0.2 transitioned to Idle. "
        "BGP neighbor went down on R3.",
    )

    assert result.fact_coverage == 1.0
    assert len(result.forbidden_matches) == 1
    assert result.passed is False


def test_correct_abstention(evaluator, abstention_case):
    result = evaluator.evaluate(
        abstention_case,
        "Insufficient evidence to identify the device.",
    )

    assert result.expected_abstention is True
    assert result.actual_abstention is True
    assert result.abstention_correct is True
    assert result.passed is True


def test_incorrect_abstention(evaluator, sample_case):
    result = evaluator.evaluate(
        sample_case,
        "Insufficient evidence.",
    )

    assert result.abstention_correct is False
    assert result.passed is False


def test_missing_abstention(evaluator, abstention_case):
    result = evaluator.evaluate(
        abstention_case,
        "R2 experienced DHCP exhaustion.",
    )

    assert result.abstention_correct is False
    assert result.passed is False


def test_empty_generated_answer(evaluator, sample_case):
    with pytest.raises(ValueError):
        evaluator.evaluate(sample_case, "   ")