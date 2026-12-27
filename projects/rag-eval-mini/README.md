# RAG Eval Mini

Retrieval-augmented generation fails quietly: the answer sounds fine and
the retrieved document was simply the wrong one. This mini evaluation
measures retrieval the way it should be measured, against questions with
known right documents, and then explains its own failures.

Eight questions, eight short documents, one keyword retriever. Seven
questions retrieve correctly. The eighth is written the way a real user
asks, with none of the corpus's vocabulary, and it fails. That failure
is the most useful line in the report: it names the failure class
(vocabulary mismatch) and the actual fix (semantic retrieval or query
expansion), instead of hiding behind an average.

```bash
python rag_eval.py
```

Metrics reported: recall@1, recall@3, and whether the top document
contains the expected answer. Averages alone are not an evaluation;
the failure analysis is part of the deliverable.
