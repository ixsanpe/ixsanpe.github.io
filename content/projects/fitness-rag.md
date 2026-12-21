---
page_title: Fitness RAG: a search engine for gym exercises
title: Fitness RAG: a small search engine for *gym exercises*
kicker: Personal project · 2025–2026
lede: I'm always looking for new gym exercises, so I built a small search engine over 873 of them. Ask for "a good bodyweight leg exercise" and it answers using only exercises that are really in the dataset. I kept it small so I could build every part of an ML system myself, end to end.
tags: Sentence-Transformers, CLIP, BM25, Milvus Lite, MLflow, Ollama
head: fitness-rag/head.html
css: fitness-rag.css
script: fitness-rag.js
---

@include fitness-rag/glance.html

::: journal

#### From my project journal

- Don't overthink it. Start simpler.
- Be feature-oriented, not tool-oriented.
- Classic ML and GenAI need different toolchains. Learn one at a time.
- Build it end to end first, then measure it.

:::

+++

::: section sample-section

{div.section-eyebrow} The data

## What one data sample looks like

Each of the 873 exercises has two photos and a small record. The feature pipeline flattens the record into one string, and that string is what gets embedded.

@include fitness-rag/sample-exercise.html

{.learned} The metadata (muscles, equipment, level) is what made a labelled eval set possible without hand-labelling anything.

:::

::: section

{div.section-eyebrow} 01 · The system

## Feature, Training, Inference

Three pipelines that only talk through what they store (the [FTI pattern](https://www.hopsworks.ai/post/mlops-to-ml-systems-with-fti-pipelines)). Hover or tap the numbers for the choices that mattered most.

@include fitness-rag/fti-diagram.html

{.tips#tips}
1. **Configs outside `src/`** Each run has its own YAML file, checked by Pydantic, so I can rerun any experiment exactly.
2. **The eval set came first** I built 69 queries from the metadata before any tuning, and kept them apart from the training pairs.
3. **One interface for every backend** NumPy, Milvus Lite and BM25 all have the same `search(vector, top_k)` method.
4. **A clear error when the LLM is missing** If Ollama isn't running, it stops with an error instead of quietly returning only search results.

{.learned} Splitting the code this way made each part swappable: a new embedder, backend or LLM is one config change.

:::

::: section

{div.section-eyebrow} 02 · Embeddings

## Text vs. images

Every exercise has photos, so I started with CLIP, hoping the images would help. But people search by typing, and CLIP is trained to match an image with its caption, not text with text. So I ran the same text queries through CLIP and through a plain text embedder:

@include fitness-rag/embedder-recall.html

{.caption} Recall@10 on text queries: the text embedder finds the right exercises about 10× as often.

:::

::: section

{div.section-eyebrow} 03 · Retrieval

## Combining keyword and vector search

Keyword search (BM25) is good at short queries like "hamstrings"; vector search is better at meaning. To get both, I merged their results with [Reciprocal Rank Fusion](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf) (RRF). It only looks at each exercise's rank in each list, so it doesn't matter that the two scores are on different scales.

@include fitness-rag/rrf-example.html

{.formula} `score(doc) = Σ 1 / (60 + rank)` · illustrative example

Hybrid search raised Recall@10 from 0.36 (vector only) to 0.41.

### Fine-tuning

I fine-tuned the text embedder (`all-MiniLM-L6-v2`) on query–exercise pairs generated from the metadata, with a contrastive loss (`MultipleNegativesRankingLoss`): in each batch, every other exercise counts as a wrong answer, so no negatives had to be labelled by hand.

@include fitness-rag/finetune-recall.html

{.learned} A big jump on a templated eval set mostly means the model learned this dataset's phrasing. To know how it does on real queries, I'd need real users.

:::

::: section

{div.section-eyebrow} 04 · Experiment tracking

## Tracking experiments with MLflow

- Setup goes in `log_param`, results in `log_metric`, so runs line up in one sortable table.
- Log retrieval metrics too: loss going down says nothing about search quality.
- Each run is one `with mlflow.start_run():` block, and a local SQLite file is enough to start.

{.learned} I never needed a tracking server. That only matters once other people need to see the runs.

:::

::: section

{div.section-eyebrow} 05 · At scale

## What would break with a million exercises

Today the index is Milvus Lite: the full Milvus engine in one local file (I also tried Lance, a file format with no server at all). At 873 exercises every index type I tested, from exact search to HNSW, answered in under half a millisecond with the same top 10. So I sketched what a million would need, using the [System Design Primer](https://github.com/donnemartin/system-design-primer).

@include fitness-rag/scale-diagram.html

{.tips#issues}
1. **Exact search gets slow** With millions of vectors you need an approximate (ANN) index, and you give up some recall for speed.
2. **A new model means re-embedding everything** That's a batch job over the whole corpus, then a switch to the new index without downtime.
3. **One file is one point of failure** At scale you need replicas, backups, and the metadata in a replicated database.
4. **The LLM becomes the slow part** Many users means GPU serving and batching. Search is cheap in comparison.

:::

::: section

{div.section-eyebrow} 06 · Next

## Where it goes from here

- A cross-encoder reranker over the hybrid top-k.
- Let the LLM call search as a tool, so it can decide when and what to search.
- Real benchmarks: [BEIR](https://github.com/beir-cellar/beir) and [HotpotQA](https://hotpotqa.github.io/).

### Resources

{.resources}
- [FTI pipelines](https://www.hopsworks.ai/post/mlops-to-ml-systems-with-fti-pipelines) (Hopsworks)
- [LLM Twin framework](https://medium.com/decodingai/an-end-to-end-framework-for-production-ready-llm-systems-by-building-your-llm-twin-2cc6bb01141f) (Decoding AI)
- [Embeddings](https://developers.google.com/machine-learning/crash-course/embeddings) (Google ML Crash Course)
- [Embedding overview](https://milvus.io/docs/embeddings.md#Embedding-Overview) (Milvus)
- [Multimodal embeddings](https://towardsdatascience.com/multimodal-embeddings-an-introduction-5dc36975966f/) (TDS)
- [Building multimodal embeddings](https://bhavishyapandit9.substack.com/p/building-multimodal-embeddings-a)
- [FAISS + CLIP cookbook](https://huggingface.co/learn/cookbook/en/faiss_with_hf_datasets_and_clip) (Hugging Face)
- [Vector store comparison](https://docs.langchain.com/oss/python/integrations/vectorstores) (LangChain)
- [MLflow getting started](https://mlflow.org/docs/latest/ml/getting-started/)
- [Reciprocal Rank Fusion](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf) (SIGIR 2009)
- [System Design Primer](https://github.com/donnemartin/system-design-primer)
- [exercises.json](https://github.com/wrkout/exercises.json) dataset

@include fitness-rag/code-button.html

:::
