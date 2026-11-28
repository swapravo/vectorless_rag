# P4 LLM Approaches

- NRAG compiles each resume once into canonical skills and titles; llm_tree scores the BM25 top K against requirement trees.
- Model and latency: record the Ollama model and `python llm.py` seconds per call after the machine is prepared.
- K: 10 by default, with `TREE_K=5` for slower machines.
- JSON failures: check `STATS` in the final results and update this note with the observed count.
- Failure cases: update after the benchmark run from real ranking and robustness results.
