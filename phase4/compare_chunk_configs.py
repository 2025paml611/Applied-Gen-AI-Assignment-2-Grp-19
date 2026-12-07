"""Compare retrieval-only chunk configurations without changing the default engine."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys

REPO_ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(REPO_ROOT))

from phase2.retrieval_engine import RetrievalEngine
from phase3.self_improving_loop import PromptOptimizer


def metrics(engine: RetrievalEngine, cases: list[dict], top_k: int) -> dict:
    hits=[]; reciprocal=[]
    for case in cases:
        results=engine.search(case['question'],top_k=top_k,use_memory=False)
        target=f"{case.get('source_doc') or case.get('doc_name')}|{int(case['page_or_slide'])}"
        ranks=[f"{r.doc_name}|{int(r.page_or_slide)}" for r in results]
        hit=target in ranks
        rr=next((1.0/i for i,r in enumerate(ranks,1) if r==target),0.0)
        hits.append(hit); reciprocal.append(rr)
    return {'cases':len(cases),'recall_at_k':sum(hits)/len(hits),'mrr':sum(reciprocal)/len(reciprocal)}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--golden',type=Path,default=REPO_ROOT/'data/golden_set.json')
    parser.add_argument('--top-k',type=int,default=10)
    parser.add_argument('--output-dir',type=Path,default=REPO_ROOT/'artifacts/benchmarks/current/chunk_comparison')
    args=parser.parse_args()
    cases=json.loads(args.golden.read_text(encoding='utf-8-sig'))
    heldout=PromptOptimizer(str(args.golden)).test_set
    held_ids={c['id'] for c in heldout}
    dev=[c for c in cases if c['id'] not in held_ids]
    configs=[('700_chars_default',700),('1200_chars',1200),('page_element_2500_chars',2500)]
    rows=[]
    for name,chunk_chars in configs:
        engine=RetrievalEngine(REPO_ROOT,source_kind='archive-mirror',chunk_chars=chunk_chars)
        full=metrics(engine,cases,args.top_k)
        held=metrics(RetrievalEngine(REPO_ROOT,source_kind='archive-mirror',chunk_chars=chunk_chars),heldout,args.top_k)
        row={'configuration':name,'chunk_chars':chunk_chars,'full_recall_at_10':full['recall_at_k'],'full_mrr':full['mrr'],'heldout_recall_at_10':held['recall_at_k'],'heldout_mrr':held['mrr'],'dense_embedding':'not_used','vector_store':'in_memory_tfidf_bm25'}
        rows.append(row)
        print(row)
    out=args.output_dir.resolve();out.mkdir(parents=True,exist_ok=True)
    with (out/'chunk_comparison.csv').open('w',newline='',encoding='utf-8') as h:
        writer=csv.DictWriter(h,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    (out/'chunk_comparison.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

if __name__=='__main__': main()
