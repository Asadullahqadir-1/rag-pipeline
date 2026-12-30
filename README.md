# rag-pipeline

Ask questions about your own files and get answers that name their source. Every part of the pipeline is written out in plain Python, so you can read it, change it and measure it. Only `numpy` is needed. No key, no paid service.

```
$ python -m ragpipe ask examples/handbook "How much is a late book?"
A late book costs 10 rupees per day. [1]
  library.md > Library > Fines (letters 266 to 365)
```

## The steps

| Step | File | What it does |
| --- | --- | --- |
| Read | `load.py` | txt, md, html, csv, json. Broken files are reported, not hidden |
| Cut | `chunk.py` | whole sentences, never across two headings, exact place in the file is kept |
| Search | `bm25.py`, `embed.py` | by words, by meaning (learned from your own files), by letters for spelling mistakes |
| Join | `fuse.py`, `rerank.py` | one list from all searches, a closer look at the best, no repeats |
| Pack | `context.py` | the best chunks that fit, neighbours joined |
| Answer | `answer.py` | the best sentences word for word, or a local model through Ollama |
| Check | `answer.py` | warns about wrong source numbers and numbers that no source has |
| Measure | `evaluate.py` | recall, MRR, right, silent and invented answers |

## Use it

```
pip install -r requirements.txt
python -m ragpipe chat YOUR_FOLDER
python -m ragpipe ask YOUR_FOLDER "your question" --model qwen2.5:3b --embed nomic-embed-text   # with Ollama
python -m ragpipe.server YOUR_FOLDER                                                          # http://localhost:8010
```

## How good is it?

Measured with `python -m ragpipe measure examples/handbook examples/questions.json`, without any language model:

| Search | recall@1 | recall@3 | MRR |
| --- | --- | --- | --- |
| words | 0.87 | 0.93 | 0.90 |
| meaning | 0.87 | 0.93 | 0.90 |
| letters | 0.87 | 1.00 | 0.92 |
| all together | 0.87 | 0.93 | 0.91 |

Of 15 questions with an answer, 13 were answered right and 2 with "I do not know". Both questions without an answer got "I do not know", so nothing was invented.

This is a very small test with four files. The letter search is even a little better here than all searches together. Measure with your own files before you believe any of it.

## Limits

- PDF files are not read yet.
- Without a model the answer is a quote, not a new sentence.
- The meaning search learns from your files. With only a few files it knows little.
