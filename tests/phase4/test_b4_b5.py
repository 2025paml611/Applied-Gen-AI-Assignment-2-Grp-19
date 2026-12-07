from pathlib import Path
import json

from phase4.evaluate_b4_b5 import basic_schema_valid, extraction_f1, macro_f1, parse_json


def test_jsonl_golden_set_has_20_and_required_fields():
    path=Path('data/golden_set.jsonl')
    rows=[json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
    assert len(rows)>=20
    for row in rows:
        assert {'id','prompt_id','prompt_type','input','output_schema','expected_output'} <= set(row)


def test_task_type_coverage_includes_core_prompts():
    rows=[json.loads(line) for line in Path('data/golden_set.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
    types={row['prompt_type'] for row in rows}
    assert {'extraction','classification','generation','validator'} <= types


def test_schema_validator_and_json_parser():
    schema={'type':'object','properties':{'answer':{'type':'string'},'page':{'type':'integer'}},'required':['answer','page'],'additionalProperties':False}
    assert basic_schema_valid({'answer':'Rs. 10 lakh','page':6},schema)
    assert not basic_schema_valid({'answer':'Rs. 10 lakh','page':'6'},schema)
    assert parse_json('prefix {"answer":"x"} suffix') == {'answer':'x'}


def test_extraction_and_macro_metrics():
    exact,f1=extraction_f1({'answer':'Rs. 10 lakh','source_doc':'x.pdf','page_or_slide':6},{'answer':'Rs. 10 lakh','source_doc':'x.pdf','page_or_slide':6})
    assert exact==1.0 and f1==1.0
    assert abs(macro_f1(['yes','no','yes'],['yes','no','no']) - 0.6666666666666666) < 1e-12
