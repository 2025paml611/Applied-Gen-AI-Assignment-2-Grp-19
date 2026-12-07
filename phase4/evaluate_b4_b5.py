"""B4 golden-set/schema/task evaluation and B5 cross-model comparison."""
from __future__ import annotations

import argparse
import csv
import json
import re
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from phase2.retrieval_engine import RetrievalEngine
from phase3.ollama_backend import OllamaBackend


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows=[]
    with path.open("r", encoding="utf-8-sig") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            row=json.loads(line)
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_no} must be a JSON object")
            rows.append(row)
    return rows


def basic_schema_valid(output: dict[str, Any], schema: dict[str, Any]) -> bool:
    if not isinstance(output, dict):
        return False
    props=schema.get("properties", {})
    if any(field not in output for field in schema.get("required", [])):
        return False
    if schema.get("additionalProperties") is False:
        if set(output) - set(props):
            return False
    for field, spec in props.items():
        if field not in output:
            continue
        value=output[field]
        kind=spec.get("type")
        if kind == "string" and not isinstance(value, str): return False
        if kind == "integer" and not isinstance(value, int): return False
        if kind == "boolean" and not isinstance(value, bool): return False
        if kind == "array" and not isinstance(value, list): return False
        if "enum" in spec and value not in spec["enum"]: return False
    return True


def parse_json(text: str) -> dict[str, Any] | None:
    match=re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        return None
    try:
        value=json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, dict) else None


def tokens(text: str) -> list[str]:
    return re.findall(r"[\w]+", text.casefold())


def token_f1(prediction: str, reference: str) -> float:
    p=tokens(prediction); r=tokens(reference)
    if not p or not r:
        return 1.0 if p == r else 0.0
    overlap=sum((Counter(p)&Counter(r)).values())
    precision=overlap/len(p); recall=overlap/len(r)
    return 2*precision*recall/(precision+recall) if precision+recall else 0.0


def normalize(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value).strip()).casefold()


def extraction_f1(prediction: dict[str, Any], expected: dict[str, Any]) -> tuple[float, float]:
    fields=[f for f in expected if f in prediction]
    exact=sum(normalize(prediction.get(f)) == normalize(expected[f]) for f in fields)/len(fields) if fields else 0.0
    field_scores=[token_f1(str(prediction.get(f,"")),str(expected[f])) for f in fields]
    return exact, sum(field_scores)/len(field_scores) if field_scores else 0.0


def macro_f1(labels: list[str], predictions: list[str]) -> float:
    classes=sorted(set(labels)|set(predictions))
    scores=[]
    for label in classes:
        tp=sum(p==label and y==label for p,y in zip(predictions,labels))
        fp=sum(p==label and y!=label for p,y in zip(predictions,labels))
        fn=sum(p!=label and y==label for p,y in zip(predictions,labels))
        precision=tp/(tp+fp) if tp+fp else 0.0
        recall=tp/(tp+fn) if tp+fn else 0.0
        scores.append(2*precision*recall/(precision+recall) if precision+recall else 0.0)
    return sum(scores)/len(scores) if scores else 0.0


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered=sorted(values)
    pos=(len(ordered)-1)*pct/100
    lo=int(pos); hi=min(lo+1,len(ordered)-1); frac=pos-lo
    return ordered[lo]*(1-frac)+ordered[hi]*frac


def prompt_for_case(row: dict[str, Any], context: str) -> str:
    schema=json.dumps(row['output_schema'],ensure_ascii=False)
    return (
        "Return only a valid JSON object matching this JSON schema. "
        "Do not add prose outside JSON. Use only the provided evidence. "
        "If evidence is insufficient, use the validator format or an honest insufficient answer.\n"
        f"Schema: {schema}\nEvidence:\n{context}\nQuestion:\n{row['input']}"
    )


def run_evaluation(models: list[str], cases: list[dict[str, Any]], output_dir: Path, top_k: int, limit: int | None) -> dict[str, Any]:
    selected=cases[:limit] if limit else cases
    engine=RetrievalEngine(REPO_ROOT,source_kind='archive-mirror')
    output_dir.mkdir(parents=True,exist_ok=True)
    all_model_results=[]
    aggregate={"status":"COMPLETE","models":{}}
    for model in models:
        backend=OllamaBackend(model=model,timeout_sec=600.0,temperature=0.0,max_output_tokens=512)
        rows=[]
        for index,row in enumerate(selected,1):
            started=time.perf_counter()
            results=engine.search(row['input'],top_k=top_k,use_memory=False)
            context=engine.format_context(results)
            prompt=prompt_for_case(row,context)
            first=None; repaired=False; error=""
            try:
                generation=backend.generate(prompt,response_format=row['output_schema'])
                first=parse_json(generation.text)
                first_valid=basic_schema_valid(first,row['output_schema']) if first is not None else False
                if not first_valid:
                    repair=backend.generate("Repair this output to be valid JSON matching the provided schema. Return only JSON.\nSchema: "+json.dumps(row['output_schema'])+"\nInvalid output: "+(generation.text[:2000]),response_format=row['output_schema'])
                    first=parse_json(repair.text)
                    repaired=True
                    total_ms=(generation.total_duration_ms or 0)+(repair.total_duration_ms or 0)
                    prompt_tokens=(generation.prompt_tokens or 0)+(repair.prompt_tokens or 0)
                    completion_tokens=(generation.completion_tokens or 0)+(repair.completion_tokens or 0)
                else:
                    total_ms=generation.total_duration_ms
                    prompt_tokens=generation.prompt_tokens
                    completion_tokens=generation.completion_tokens
                valid=basic_schema_valid(first,row['output_schema']) if first is not None else False
            except Exception as exc:
                error=f"{type(exc).__name__}: {exc}"; first=None; valid=False
                total_ms=(time.perf_counter()-started)*1000; prompt_tokens=None; completion_tokens=None
            e2e=(time.perf_counter()-started)*1000
            task=row['prompt_type']; expected=row['expected_output']
            exact=0.0; field_f1=0.0; generation_f1=0.0; accuracy=0.0; rule_violation_count=None
            if task=='extraction' and first:
                exact,field_f1=extraction_f1(first,expected)
            elif task=='classification' and first:
                accuracy=1.0 if normalize(first.get('label'))==normalize(expected['label']) else 0.0
                field_f1=token_f1(str(first.get('rationale','')),str(expected['rationale']))
            elif task=='generation' and first:
                generation_f1=token_f1(str(first.get('answer','')),str(expected['answer']))
                exact=1.0 if normalize(first.get('answer'))==normalize(expected['answer']) else 0.0
            elif task=='validator' and first:
                rule_violation_count=max(0,len(first.get('violations',[]))-len(expected['violations']))
                exact=1.0 if first.get('valid')==expected['valid'] else 0.0
            rows.append({'id':row['id'],'prompt_id':row['prompt_id'],'prompt_type':task,'model':model,'schema_valid':valid,'repaired':repaired,'output_json':json.dumps(first,ensure_ascii=False) if first else '','expected_json':json.dumps(expected,ensure_ascii=False),'exact_match':exact,'field_f1':field_f1,'generation_f1':generation_f1,'accuracy':accuracy,'rule_violation_count':rule_violation_count,'latency_ms':e2e,'generation_latency_ms':total_ms,'input_tokens':prompt_tokens,'output_tokens':completion_tokens,'hosted_cost_usd':0.0,'error':error})
            print(f"[{model}] [{index}/{len(selected)}] {row['id']} schema={valid} repaired={repaired}",flush=True)
        model_dir=output_dir/model.replace(':','_')
        model_dir.mkdir(parents=True,exist_ok=True)
        fields=list(rows[0]) if rows else []
        with (model_dir/'per_case_results.csv').open('w',newline='',encoding='utf-8') as handle:
            writer=csv.DictWriter(handle,fieldnames=fields); writer.writeheader(); writer.writerows(rows)
        (model_dir/'per_case_results.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        first_pass=sum(r['schema_valid'] and not r['repaired'] for r in rows)/len(rows) if rows else 0.0
        after_repair=sum(r['schema_valid'] for r in rows)/len(rows) if rows else 0.0
        latencies=[float(r['latency_ms']) for r in rows if r['error']==""]
        labels=[r['id'] for r in rows if r['prompt_type']=='classification']
        preds=[]
        truth=[]
        for r in rows:
            if r['prompt_type']=='classification':
                pred=(json.loads(r['output_json'])['label'] if r['output_json'] else 'unspecified')
                exp=(next((x['expected_output']['label'] for x in selected if x['id']==r['id']), 'unspecified'))
                preds.append(str(pred)); truth.append(str(exp))
        model_metrics={
            'status':'COMPLETE' if all(r['error']=='' for r in rows) else 'PARTIAL',
            'case_count':len(rows),
            'schema_validity_first_pass':first_pass,
            'schema_validity_after_repair':after_repair,
            'latency_p50_ms':percentile(latencies,50),'latency_p95_ms':percentile(latencies,95),
            'avg_input_tokens':sum(r['input_tokens'] or 0 for r in rows)/len(rows),
            'avg_output_tokens':sum(r['output_tokens'] or 0 for r in rows)/len(rows),
            'hosted_cost_usd':0.0,
            'extraction_exact_match':sum(r['exact_match'] for r in rows if r['prompt_type']=='extraction')/max(1,sum(r['prompt_type']=='extraction' for r in rows)),
            'extraction_field_f1':sum(r['field_f1'] for r in rows if r['prompt_type']=='extraction')/max(1,sum(r['prompt_type']=='extraction' for r in rows)),
            'classification_accuracy':sum(r['accuracy'] for r in rows if r['prompt_type']=='classification')/max(1,sum(r['prompt_type']=='classification' for r in rows)),
            'classification_macro_f1':macro_f1(truth,preds),
            'generation_f1':sum(r['generation_f1'] for r in rows if r['prompt_type']=='generation')/max(1,sum(r['prompt_type']=='generation' for r in rows)),
            'rule_violation_count':sum(r['rule_violation_count'] or 0 for r in rows if r['prompt_type']=='validator'),
        }
        aggregate['models'][model]=model_metrics
        all_model_results.append(rows)
    (output_dir/'b4_b5_metrics.json').write_text(json.dumps(aggregate,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    with (output_dir/'cross_model_summary.csv').open('w',newline='',encoding='utf-8') as handle:
        fields=['model','status','case_count','schema_validity_first_pass','schema_validity_after_repair','latency_p50_ms','latency_p95_ms','avg_input_tokens','avg_output_tokens','hosted_cost_usd','extraction_exact_match','extraction_field_f1','classification_accuracy','classification_macro_f1','generation_f1','rule_violation_count']
        writer=csv.DictWriter(handle,fieldnames=fields);writer.writeheader()
        for model,metrics in aggregate['models'].items():writer.writerow({'model':model,**metrics})
    return aggregate


def main():
    parser=argparse.ArgumentParser(description='Run B4/B5 prompt golden-set evaluation')
    parser.add_argument('--golden',type=Path,default=REPO_ROOT/'data/golden_set.jsonl')
    parser.add_argument('--output-dir',type=Path,default=REPO_ROOT/'artifacts/benchmarks/current/b4_b5')
    parser.add_argument('--models',nargs='+',default=['gpt-oss:20b','qwen2.5:7b-instruct','deepseek-r1:7b'])
    parser.add_argument('--top-k',type=int,default=5)
    parser.add_argument('--limit',type=int)
    args=parser.parse_args()
    cases=load_jsonl(args.golden)
    required={'id','prompt_id','prompt_type','input','output_schema','expected_output'}
    for row in cases:
        missing=required-set(row)
        if missing: raise SystemExit(f"{row.get('id','<unknown>')} missing fields: {sorted(missing)}")
    metrics=run_evaluation(args.models,cases,args.output_dir.resolve(),args.top_k,args.limit)
    print(json.dumps(metrics,indent=2,ensure_ascii=False))

if __name__=='__main__': main()
