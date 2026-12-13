---
page_title: Fitness RAG: Lessons from an End-to-End Build
title: Fitness RAG: what building a small retrieval system *taught me*
kicker: Personal project · 2025–2026
lede: A RAG system over 873 gym exercises: ask for "a good bodyweight leg exercise" and get an answer that only uses exercises that exist. I kept it small on purpose, to learn how the parts of an ML system fit together.
tags: Sentence-Transformers, CLIP, BM25, Milvus Lite, MLflow, Ollama
head: fitness-rag/head.html
css: fitness-rag.css
script: fitness-rag.js
---

@include fitness-rag/glance.html

::: journal

#### From my project journal

- Don't overthink it. Start simpler.
- Be product-oriented, not tool-oriented.
- Classic ML and GenAI need different toolchains. Learn one at a time.
- Build it end to end first, then measure it.

:::

+++

::: section sample-section

{div.section-eyebrow} The data

## One exercise, as the model sees it

Each of the 873 exercises has two photos and a small record. The feature pipeline flattens the record into one string, and that string is what gets embedded.

@include fitness-rag/sample-exercise.html

{.learned} The metadata (muscles, equipment, level) is what made a labelled eval set possible without hand-labelling anything.

:::

::: section

{div.section-eyebrow} 01 · The system

## Feature, Training, Inference

Three pipelines that only talk through what they store (the [FTI pattern](https://www.hopsworks.ai/post/mlops-to-ml-systems-with-fti-pipelines)). Hover or tap the numbers for tips.

@include fitness-rag/fti-diagram.html

@include fitness-rag/fti-tips.html

{.learned} Splitting the code this way made each part swappable: a new embedder, backend or LLM is one config change.

:::

::: section

{div.section-eyebrow} 02 · Training vs. inference

## Same model, two different jobs

@include fitness-rag/train-vs-inference.html

{.learned} The only thing they share is a model version, and that's exactly what has to match.

:::

::: section

{div.section-eyebrow} 03 · Embeddings

## Text vs. images

The dataset has images, so I started with CLIP. But CLIP is trained to match an image with its caption, not text with text.

@include fitness-rag/embedding-spaces.html

@include fitness-rag/embedder-recall.html

{.caption} Recall@10 on text queries: about 10× apart.

{.learned} Pick the embedder for the query, not the data. My users type text, so a text model wins.

{.learned} Normalize the vectors and cosine, dot product and Euclidean distance give the same ranking.

:::

::: section

{div.section-eyebrow} 04 · Retrieval

## Keyword search still matters

Dense search barely beat BM25: short queries like "hamstrings" or "kettlebell" are keyword search's home turf. Combining both with [Reciprocal Rank Fusion](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf) beat either one.

@include fitness-rag/rrf-example.html

{.formula} `score(doc) = Σ 1 / (60 + rank)` · illustrative example

@include fitness-rag/bm25-vs-dense.html

{.learned} Fuse ranks, not scores (BM25 and cosine use different scales), and fuse from a top-20 pool before cutting to 10.

### Fine-tuning

@include fitness-rag/finetune-recall.html

{.learned} A big jump on a templated eval set mostly means the model learned this dataset's phrasing. Real queries need real users.

:::

::: section

{div.section-eyebrow} 05 · Experiment tracking

## Tracking experiments with MLflow

- Setup goes in `log_param`, results in `log_metric`, so runs line up in one sortable table.
- Log retrieval metrics, not just loss. Loss going down says nothing about search quality.
- Each run is one `with mlflow.start_run():` block, and a local SQLite file is enough to start.

{.learned} A tracking server only matters once other people need to see the runs.

:::

::: section

{div.section-eyebrow} 06 · The vector database

## Milvus Lite, and an index sweep that found nothing

Milvus Lite is the full Milvus engine in one local file, with the same API as a cluster. I also prototyped Lance, a versioned file format with no server at all.

@include fitness-rag/index-sweep.html

{.learned} With 873 vectors, exact search is already instant. Measure before reaching for HNSW.

:::

::: section

{div.section-eyebrow} 07 · At scale

## What would break with a million exercises

Nothing here is hard at 873 rows, so I sketched the scaled version using the [System Design Primer](https://github.com/donnemartin/system-design-primer).

@include fitness-rag/scale-diagram.html

@include fitness-rag/scale-issues.html

:::

::: section

{div.section-eyebrow} 08 · Next

## Where it goes from here

- A cross-encoder reranker over the hybrid top-k.
- Search as a tool the LLM calls, the first step to agentic retrieval.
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
