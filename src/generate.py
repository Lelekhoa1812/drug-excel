"""Run the same model in PyTorch.

python src/generate.py "I have a headache" "I have a fever"
"""
import os, sys
import torch
sys.path.insert(0, os.path.dirname(__file__))
from reference import load
from vocab import greedy

m, vocab, meta = load(os.path.join(os.path.dirname(__file__), '..', 'model'))
fn = lambda toks: m(torch.tensor([toks]))[0]
prompts = sys.argv[1:] or ['I have a headache']
for prompt in prompts:
    with torch.no_grad():
        _, text = greedy(fn, vocab, prompt, m.c.block_size)
    print(f'{prompt!r:32} -> {text.capitalize()}')
