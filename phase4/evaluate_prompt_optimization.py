"""Run measured prompt optimization iterations on development and held-out cases."""
from __future__ import annotations

import argparse
import csv
import json
import time
from datetime import datetime, timezone
from pathlib import Path
import sys

REPO_ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(REPO_ROOT))

from phase2.retrieval_engine import RetrievalEngine
from phase3.answer_pipeline import AnswerPipeline
from phase3.ollama_backend import OllamaBackend
from phase3.self_improving_loop import PromptOptimizer
from phase4.evaluate_answers import token_f1

def run_variant(model: str, variant: str, cases: list[dict], top_k: int, timeout: float, output_dir: Path) -> list[dict]:
    engine=RetrievalEngine(REPO_ROOT,source_kind='archive-mirror')
    backend=OllamaBackend(model=model,timeout_sec=timeout,max_output_tokens=1024)
    pipeline=AnswerPipeline(engine,backend,prompt_variant=variant)
    rows=[]
    for i,case in enumerate(cases,1):
        started=time.perf_counter()
        try:
            result=pipeline.answer(case['question'],top_k=top_k)
            row={'id':case['id'],'variant':variant,'model':model,'status':'RUN','answer':result.answer,'token_f1':token_f1(result.answer,case['ground_truth_answer']),'latency_ms':(time.perf_counter()-started)*1000,'prompt_tokens':result.generation.prompt_tokens,'completion_tokens':result.generation.completion_tokens,'output_guardrail_status':result.output_guardrail.get('status',''),'error':''}
        except Exception as exc:
            row={'id':case['id'],'variant':variant,'model':model,'status':'ERROR','answer':'','token_f1':0.0,'latency_ms':(time.perf_counter()-started)*1000,'prompt_tokens':None,'completion_tokens':None,'output_guardrail_status':'','error':f'{type(exc).__name__}: {exc}'}
        rows.append(row)
        print(f"[{variant}] [{i}/{len(cases)}] {case['id']} {row['status']}",flush=True)
    model_dir=output_dir/model.replace(':','_')/variant
    model_dir.mkdir(parents=True,exist_ok=True)
    fields=list(rows[0]) if rows else []
    with (model_dir/'per_case_results.csv').open('w',newline='',encoding='utf-8') as handle:
        writer=csv.DictWriter(handle,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    (model_dir/'per_case_results.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    return rows


def mean(rows:list[dict]):
    ok=[r for r in rows if r['status']=='RUN']
    return {'cases':len(rows),'successful':len(ok),'token_f1':sum(r['token_f1'] for r in ok)/len(ok) if ok else None,'p50_latency_ms':None,'p95_latency_ms':None}


def percentile(values:list[float],p:float):
    if not values:return None
    values=sorted(values);pos=(len(values)-1)*p/100;lo=int(pos);hi=min(lo+1,len(values)-1);frac=pos-lo
    return values[lo]*(1-frac)+values[hi]*frac


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--golden',type=Path,default=REPO_ROOT/'data/golden_set.json')
    parser.add_argument('--model',default='qwen2.5:7b-instruct')
    parser.add_argument('--top-k',type=int,default=10)
    parser.add_argument('--timeout-seconds',type=float,default=600.0)
    parser.add_argument('--limit-dev',type=int)
    parser.add_argument('--variants',nargs='+',default=['zero_shot','fstring','three_shot'])
    parser.add_argument('--output-dir',type=Path,default=REPO_ROOT/'artifacts/benchmarks/current/a5_prompt_optimization')
    args=parser.parse_args()
    optimizer=PromptOptimizer(str(args.golden));dev=list(optimizer.dev_set)
    held=list(optimizer.test_set)
    if args.limit_dev:dev=dev[:args.limit_dev]
    all_metrics={'created_at_utc':datetime.now(timezone.utc).isoformat(),'model':args.model,'top_k':args.top_k,'variants':{},'heldout':{},'status':'COMPLETE'}
    out=args.output_dir.resolve()
    for variant in args.variants:
        rows=run_variant(args.model,variant,dev,args.top_k,args.timeout_seconds,out)
        lat=[r['latency_ms'] for r in rows if r['status']=='RUN']
        metrics=mean(rows);metrics['p50_latency_ms']=percentile(lat,50);metrics['p95_latency_ms']=percentile(lat,95)
        all_metrics['variants'][variant]={**metrics,'split':'development'}
    selected='three_shot' if 'three_shot' in args.variants else args.variants[-1]
    held_rows=run_variant(args.model,selected,held,args.top_k,args.timeout_seconds,out)
    held_lat=[r['latency_ms'] for r in held_rows if r['status']=='RUN']
    held_metrics=mean(held_rows);held_metrics['p50_latency_ms']=percentile(held_lat,50);held_metrics['p95_latency_ms']=percentile(held_lat,95)
    all_metrics['heldout']={selected:held_metrics}
    out.mkdir(parents=True,exist_ok=True)
    (out/'a5_prompt_optimization.json').write_text(json.dumps(all_metrics,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(all_metrics,indent=2,ensure_ascii=False))

if __name__=='__main__':main()
