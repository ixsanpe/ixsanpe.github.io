<!--
The interactive portfolio on the home page. Each "# id" is one part of the system;
the id must match a node in system.js (NODES). Fields go right under the id:

  Eyebrow:  small line above the title
  Title:    the part's name
  Status:   optional pill (e.g. Side project)
  Live:     yes = shown as ongoing work
  Tags:     comma-separated
  Links:    [Case study →](projects/x.html), [Code ↗](https://github.com/...)
  Index:    no = left out of the list under the graph (and of the plain-HTML list)

Then the text. "### Title" starts an item (used for talks). A paragraph that is
only a link becomes a "read more" link. Parts appear in this order in the list.
-->

# overview
Eyebrow: Overview
Title: What I've built so far

I kept building pieces of AI systems in different places (a training runtime at ETH, a RAG app at home, a world model for my robot vacuum), so I drew them as one system. Click for more info!

The bottom row is me: talks, and the tools I'm learning right now.

# data
Eyebrow: Data
Title: Unstructured data processing

Data is where all the information is. Models need to understand it, and that's why I believe in turning it into clean, structured data. I learnt about parsing, chunking, deduplication and data quality, and how they affect ablations and embeddings.

# formats
Eyebrow: Data
Title: Data formats: Lance vs. Parquet
Status: Side project
Tags: Lance, Parquet, Ray Data, S3
Links: [Case study →](projects/lance-parquet.html)

Formats like Parquet were built for dashboards and analytics in the enterprise, which read big chunks of data in order. Training models is different: the training loop asks for samples in random order. I wanted to understand what that changes, so I ran an experiment with Lance and Parquet on 30 GB of video, fetching clips at random. With 64 clips per row group, Parquet was 26× slower than Lance on local disk.

# sailor
Eyebrow: Systems · Research project
Title: Sailor: LLM training at scale
Status: SOSP '25
Tags: PyTorch, Distributed training, Cloud
Links: [Case study →](projects/sailor-llm.html), [Code ↗](https://github.com/eth-easl/sailor)

Research at ETH Zürich on making large-scale model training more cost-effective in the cloud. Sailor picks the right resources for a training job and keeps it running when cheap spot machines get taken away, so long trainings don't have to start over.

# ray
Eyebrow: Infra · Scale
Title: Ray Data & distributed GPU training
Status: Learning
Live: yes

The layer that scales the systems out: distributed data processing with Ray Data and multi-GPU training with Ray Train. I'm learning it hands-on, with notes to come.

# fitness
Eyebrow: Solutions
Title: RAG for fitness exercises
Status: Side project
Tags: RAG, Hybrid search, Embeddings, Evals, MLOps, Ollama
Links: [Case study →](projects/fitness-rag.html), [Code ↗](https://github.com/ixsanpe/fitness-ai-assistant)

I always want to find new gym exercises and see how they relate. I found a dataset of exercises with text and images and built hybrid search over it (BM25 + dense, fused with RRF), plus the MLOps around it. It was a good excuse to work with local LLMs, an eval harness and embedder fine-tuning, which took Recall@10 from 0.36 to 0.81.

# robot
Eyebrow: Solutions
Title: A world model for my robot vacuum
Status: Ongoing build
Live: yes
Tags: World models, PyTorch, DINOv2, Robotics
Links: [Case study →](projects/robot-world-model.html), [Code ↗](https://github.com/ixsanpe/systems-lab/tree/main/04-world-models)

My way to learn about world models. A model that predicts what my robot vacuum's camera will see next, given the action it takes. A frozen encoder and a small transformer, trained on my own recordings. Now I'm testing planning with it on the real robot (on-going).

# talks
Eyebrow: Me · Guide others
Title: Talks

### Career Tips for Fresh Graduates
UZH Career Night · Nov 2024

[Slides & notes →](talks/uzh-career-night-2024.html)

### Commencement Speech, Class of 2025
UPV Valencia · May 2025 (in Spanish)

[Watch the video ↗](https://www.youtube.com/watch?v=Q9edBOO_sYo)

# learning
Eyebrow: Me · Learning
Title: Learning by building
Status: Ongoing
Live: yes
Index: no

Ongoing projects where I learn by building: hands-on tools I use every day, built in the open as they take shape.

# brain
Eyebrow: Me · Learning
Title: Second brain
Status: Ongoing build
Live: yes

A second brain: using AI to capture, organise and find my notes and knowledge. Tools I use: Notion, Todoist, Obsidian.

# harness
Eyebrow: Me · Learning
Title: Coding harness
Status: Ongoing build
Live: yes

My AI development setup: the agents, tools and workflows I use to write, test and ship code with AI.
