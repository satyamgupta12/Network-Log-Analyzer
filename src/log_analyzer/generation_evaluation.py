
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class GenerationEvaluationResult:
    case_id: str
    question: str
    generated_answer: str
    reference_answer: str

    required_facts: tuple[str, ...]
    matched_facts: tuple[str, ...]
    missing_facts: tuple[str, ...]
    forbidden_matches: tuple[str, ...]

    fact_coverage: float
    expected_abstention: bool
    actual_abstention: bool
    abstention_correct: bool

    passed: bool

class GenerationEvaluator:

    @staticmethod
    def contains_fact(answer: str, fact: str) -> bool:

        if not fact.strip():
            raise ValueError("Fact cannot be empty.")

        pattern = (
            r"(?<!\w)"
            + re.escape(fact.strip())
            + r"(?!\w)"
        )

        return bool(
            re.search(pattern, answer, re.IGNORECASE)
        )

    def evaluate_required_facts(
        self,
        generated_answer: str,
        required_facts: list[str],
    ) -> tuple[tuple[str, ...], tuple[str, ...], float]:

        matched_facts = []
        missing_facts = []

        for fact in required_facts:

            if self.contains_fact(generated_answer, fact):
                matched_facts.append(fact)
            else:
                missing_facts.append(fact)

        coverage = (
            len(matched_facts) / len(required_facts)
            if required_facts
            else 1.0
        )

        return (
            tuple(matched_facts),
            tuple(missing_facts),
            coverage,
        )
    def detect_forbidden_phrases(
        self,
        generated_answer: str,
        forbidden_phrases: list[str],
    ) -> tuple[str, ...]:

        forbidden_matches = []

        for phrase in forbidden_phrases:

            if self.contains_fact(generated_answer, phrase):
                forbidden_matches.append(phrase)

        return tuple(forbidden_matches)

    @staticmethod
    def detect_abstention(generated_answer: str) -> bool:

        patterns = (
            r"\binsufficient evidence\b",
            r"\bnot enough evidence\b",
            r"\bno relevant (?:network )?logs\b",
            r"\bno evidence\b",
            r"\bcannot determine\b",
            r"\bcannot identify\b",
            r"\bunable to determine\b",
            r"\bunable to identify\b",
            r"\bunable to provide an evidence-based diagnosis\b",
            r"\b(?:logs|records) (?:contain|show) no\b",
            r"\b(?:logs|records) do not (?:contain|show)\b",
        )

        return any(
            re.search(pattern, generated_answer, re.IGNORECASE)
            for pattern in patterns
        )

    def evaluate(
        self,
        case: dict,
        generated_answer: str,
    ) -> GenerationEvaluationResult:

        if not generated_answer.strip():
            raise ValueError("Generated answer cannot be empty.")

        required_facts = case["answer_must_include"]
        forbidden_phrases = case["answer_must_not_include"]

        matched, missing, coverage = (
            self.evaluate_required_facts(
                generated_answer,
                required_facts,
            )
        )

        forbidden_matches = self.detect_forbidden_phrases(
            generated_answer,
            forbidden_phrases,
        )

        expected_abstention = (
            case["category"] == "insufficient_evidence"
        )

        actual_abstention = self.detect_abstention(
            generated_answer
        )

        abstention_correct = (
            expected_abstention == actual_abstention
        )

        if expected_abstention:
            passed = (
                abstention_correct
                and not forbidden_matches
            )
        else:
            passed = (
                coverage == 1.0
                and not forbidden_matches
                and abstention_correct
            )

        return GenerationEvaluationResult(
            case_id=case["id"],
            question=case["question"],
            generated_answer=generated_answer,
            reference_answer=case["reference_answer"],
            required_facts=tuple(required_facts),
            matched_facts=matched,
            missing_facts=missing,
            forbidden_matches=forbidden_matches,
            fact_coverage=coverage,
            expected_abstention=expected_abstention,
            actual_abstention=actual_abstention,
            abstention_correct=abstention_correct,
            passed=passed,
        )