import pytest

from phase4.measure_answer_quality import (
    _citation_keys,
    _exact_answer_match,
    _parse_judgement,
)


def test_faithfulness_judgement_accepts_valid_json_result():
    result = _parse_judgement(
        '{"label":"PARTIAL","unsupported_claims":["claim"],"rationale":"reason"}'
    )

    assert result == {
        "label": "PARTIAL",
        "unsupported_claims": ["claim"],
        "rationale": "reason",
    }


def test_faithfulness_judgement_normalizes_common_label_alias():
    result = _parse_judgement(
        '{"label":"Support","unsupported_claims":[],"rationale":"reason"}'
    )

    assert result["label"] == "SUPPORTED"


@pytest.mark.parametrize(
    "text",
    [
        "not json",
        '{"label":"INVALID","unsupported_claims":[],"rationale":""}',
        '{"label":"SUPPORTED","unsupported_claims":"claim","rationale":""}',
    ],
)
def test_faithfulness_judgement_rejects_malformed_results(text):
    with pytest.raises(ValueError):
        _parse_judgement(text)


def test_repeat_comparison_ignores_citation_metadata_but_checks_citation_sets():
    first = "The APR is 8%. [Source: RBI.pdf, Page/Slide: 7]"
    second = "The APR is 8%.\n[Source: RBI.pdf, Page/Slide: 7]"
    different_citation = "The APR is 8%. [Source: RBI.pdf, Page/Slide: 8]"

    assert _exact_answer_match(first, second)
    assert _citation_keys(first) == _citation_keys(second)
    assert _citation_keys(first) != _citation_keys(different_citation)
