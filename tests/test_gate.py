"""Lecture 08 quality gate tests using a deterministic model."""

import json

import pytest

from pydantic_ai.messages import ModelResponse, TextPart, ToolCallPart, ToolReturnPart
from pydantic_ai.models.function import FunctionModel

from app import agent as agent_module
from app import gate

HIT = {"page_id": "lec02-main-p052", "lecture": 2, "page": 52, "content": "Freeze the base weights and train the update."}
CASE = {"id": "lec02-lora", "question": "According to Lecture 02, what does LoRA freeze and what does it train?", "expect_lecture": 2}


def fake_model(answer: str) -> FunctionModel:
    def respond(messages, info):
        searched = any(isinstance(p, ToolReturnPart) for m in messages for p in m.parts)
        if not searched:
            return ModelResponse(parts=[ToolCallPart("search_materials", {"query": "LoRA"})])
        return ModelResponse(parts=[TextPart(answer)])

    return FunctionModel(respond)


def test_citation_rule():
    searched, pages = ["search_materials"], {(2, 52)}
    assert gate.check_answer("Freeze the base weights and train the update. (Lecture 2 · translated PDF, p. 52)", searched, [], 2, pages)["citation"]
    assert gate.check_answer("Lecture 2 · translated PDF, p. 51, p. 52", searched, [], 2, pages)["expected_lecture"]
    checks = gate.check_answer("Freeze the base weights and train the update.", searched, [], 2, pages)
    assert not checks["citation"] and not checks["expected_lecture"]
    assert not gate.check_answer("Lecture 3 · translated PDF, p. 12", searched, [], 2, pages)["expected_lecture"]


def test_case_passes_with_citation(monkeypatch):
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [HIT])
    r = gate.run_case(agent_module.agent, CASE, fake_model("Freeze the base weights and train the update. (Lecture 2 · translated PDF, p. 52)"))
    assert r["passed"]
    assert r["searches"] == 1 and r["requests"] == 2
    assert r["retrieved"] == [(2, 52)]


def test_case_result_can_be_saved_as_json(monkeypatch):
    """Results must be serializable for MLflow and baseline files."""
    from decimal import Decimal

    from pydantic_ai.usage import RunUsage

    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [HIT])
    monkeypatch.setattr(RunUsage, "cost", property(lambda self: Decimal("0.000123")), raising=False)
    r = gate.run_case(agent_module.agent, CASE, fake_model("Freeze the base weights and train the update. (Lecture 2 · translated PDF, p. 52)"))
    assert r["cost_usd"] == 0.000123
    metrics = gate.summarize([[r], [r]])
    assert metrics["latency_sec_median"] <= metrics["latency_sec_max"]
    json.dumps({"rounds": [[r]], "metrics": metrics})


def test_case_fails_without_citation(monkeypatch):
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [HIT])
    r = gate.run_case(agent_module.agent, CASE, fake_model("Freeze the base weights and train the update."))
    assert not r["passed"]
    assert not r["checks"]["citation"] and r["checks"]["searched"]


def test_search_error_is_detected(monkeypatch):
    def broken(*args, **kwargs):
        raise FileNotFoundError("Missing search database.")

    monkeypatch.setattr("app.retrieval.search", broken)
    r = gate.run_case(agent_module.agent, CASE, fake_model("Lecture 2 · translated PDF, p. 52"))
    assert not r["checks"]["no_search_error"] and not r["passed"]


def test_fingerprint_detects_instruction_change(monkeypatch):
    config = gate.load_gate_config()
    before = gate.fingerprint(agent_module, config)
    monkeypatch.setattr(agent_module, "INSTRUCTIONS", agent_module.INSTRUCTIONS + "- Use a polite tone.\n")
    after = gate.fingerprint(agent_module, config)
    assert gate.changed_categories(after, before) == ['Instructions']


def test_regression_cases_are_well_formed():
    """Reject malformed regression cases in stage 0."""
    config = gate.load_gate_config()
    assert config["eval_set_version"].startswith("v")
    cases = gate.load_cases(config)
    assert cases
    ids = [c["id"] for c in cases]
    assert len(ids) == len(set(ids)), "Duplicate case IDs"
    for c in cases:
        assert c["question"].strip()
        assert isinstance(c["expect_lecture"], int) and 1 <= c["expect_lecture"] <= 13
    json.dumps(cases, ensure_ascii=False)


def test_display_page_matches_the_translated_reference(monkeypatch):
    citation = 'Lecture 2 · translated PDF, p. 75'
    hit = {**HIT, "citation": citation}
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [hit])
    result = gate.run_case(agent_module.agent, CASE, fake_model(citation))
    assert result["passed"]
    assert result["retrieved"] == [(2, 75)]


def test_primary_citation_with_a_linked_translation():
    citation = 'Lecture 2 · Japanese source p. 52 · translated PDF p.75'
    match = gate.CITATION.search(citation)
    assert (int(match["lecture"]), int(match["page"])) == (2, 52)


@pytest.mark.parametrize(("answer", "retrieved", "expected"), [
    ("Lecture 2 · PDF p.52", {(2, 52)}, True),
    ("Lecture 2 · PDF p.99", {(2, 52)}, False),
    ("Lecture 2 · PDF p.51; Lecture 2 · PDF p.52", {(2, 51), (2, 52)}, True),
    ("Lecture 2 · PDF p.52; Lecture 2 · PDF p.99", {(2, 52)}, False),
    ("Lecture 2 · PDF p.51, p.52", {(2, 51), (2, 52)}, True),
    ("Lecture 2 · PDF p.51, p.99", {(2, 51), (2, 52)}, False),
    ("Lecture 3 · PDF p.52", {(2, 52)}, False),
    ("Lecture 2 · translated PDF, p. 52", {(2, 52)}, True),
    ("Lecture 2 · Japanese source p. 52 · translated PDF p.75", {(2, 52)}, True),
    ("Lecture 2 · Japanese source p. 52 · translated PDF p.75", {(2, 75)}, False),
    ("Lecture 2 · Japanese source p. 51, p. 52 · translated PDF p.75, p.76",
     {(2, 51), (2, 52)}, True),
    ("Lecture 2 · translated PDF p.75 · Japanese source p.52", {(2, 75)}, True),
    ("Lecture 2 · translated PDF p.75 · Japanese source p.52", {(2, 52)}, False),
    ("Lecture 2, page 52", {(2, 52)}, True),
    ("lecture 2: pdf p51, P52", {(2, 51), (2, 52)}, True),
])
def test_cited_pages_retrieved(answer, retrieved, expected):
    checks = gate.check_answer(answer, ["search_materials"], [], 2, retrieved)
    assert checks["citation"]
    assert checks["expected_lecture"] == ("Lecture 3" not in answer)
    assert checks["cited_pages_retrieved"] is expected


def test_no_citations_preserves_original_rejection():
    checks = gate.check_answer("No references supplied.", ["search_materials"], [], 2, {(2, 52)})
    assert not checks["citation"]
    assert not checks["expected_lecture"]
    assert checks["cited_pages_retrieved"]  # The empty set is a subset; citation is required separately.
    assert not all(checks.values())


@pytest.mark.parametrize(("answer", "expected"), [
    ("Lecture 2 · PDF p.99", False),
    ("Lecture 2 · PDF p.51, p.52", True),
    ("Lecture 2 · PDF p.51, p.99", False),
    ("Lecture 3 · PDF p.52", False),
])
def test_case_checks_all_cited_pages(monkeypatch, answer, expected):
    hits = [{**HIT, "page": page} for page in (51, 52)]
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: hits)
    result = gate.run_case(agent_module.agent, CASE, fake_model(answer))
    assert result["checks"]["cited_pages_retrieved"] is expected
    assert result["passed"] is expected


def test_case_uses_primary_reference_pages(monkeypatch):
    citation = "Lecture 2 · Japanese source p. 51, p. 52 · translated PDF p.75, p.76"
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [{**HIT, "citation": citation}])
    result = gate.run_case(agent_module.agent, CASE, fake_model(citation))
    assert result["passed"]
    assert result["retrieved"] == [(2, 51), (2, 52)]


def test_case_rejects_linked_translation_as_primary_page(monkeypatch):
    hit = {**HIT, "citation": "Lecture 2 · Japanese source p. 52 · translated PDF p.75"}
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [hit])
    result = gate.run_case(agent_module.agent, CASE, fake_model("Lecture 2 · translated PDF p.75"))
    assert result["retrieved"] == [(2, 52)]
    assert not result["checks"]["cited_pages_retrieved"]
    assert not result["passed"]
