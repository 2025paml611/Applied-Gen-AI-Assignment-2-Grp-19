#!/usr/bin/env python3
"""Small Phase 4 demo: retrieval evidence plus optional local Ollama answer."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

REPO_ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(REPO_ROOT))

from phase2.retrieval_engine import RetrievalEngine
from phase3.answer_pipeline import AnswerPipeline
from phase3.ollama_backend import OllamaBackend


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('question',nargs='?',default='What is the maximum maturity period for P2P loans?')
    parser.add_argument('--model',default='qwen2.5:7b-instruct')
    parser.add_argument('--top-k',type=int,default=5)
    parser.add_argument('--answer',action='store_true')
    args=parser.parse_args()
    engine=RetrievalEngine(REPO_ROOT,source_kind='archive-mirror')
    results=engine.search(args.question,top_k=args.top_k,use_memory=False)
    print('Question:',args.question)
    print('\nRetrieved evidence:')
    for i,result in enumerate(results,1):
        print(f"[{i}] {result.doc_name}, Page/Slide {result.page_or_slide}, {result.modality}, score={result.score:.4f}")
        print(result.content[:500].replace('\n',' '))
    if args.answer:
        pipeline=AnswerPipeline(engine,OllamaBackend(model=args.model,timeout_sec=600.0,max_output_tokens=1024),prompt_variant='three_shot')
        result=pipeline.answer(args.question,top_k=args.top_k)
        print('\nAnswer:',result.answer)
        print('Citation status:',result.output_guardrail.get('status'))

if __name__=='__main__':main()
