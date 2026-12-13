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
Title: How my work fits together

I enjoy working across the whole AI stack, from data to infrastructure to the products people use. So instead of a list, I show my projects as one AI system. Every node is a project I've worked on. Click one to read more.

Underneath is me: the talks I've given, and what I'm learning through my ongoing projects.

# data
Eyebrow: Data
Title: Unstructured data processing

Where every AI system starts: turning raw, unstructured text into clean, structured data that retrieval and models can use. Parsing, chunking and data quality come before any embedding.

# rag
Eyebrow: Systems
Title: RAG + MLOps
Status: Side project
Tags: RAG, Hybrid search, Embeddings, Evals, MLOps
Links: [Case study →](projects/fitness-rag.html)

The engine of the fitness project: hybrid retrieval (BM25 + dense), a fine-tuned embedder and a local LLM for the answers, plus the MLOps around it: a labelled eval harness to measure every change.

# sailor
Eyebrow: Systems · Research project
Title: Sailor: LLM training at scale
Status: SOSP '25
Tags: PyTorch, Distributed training, Cloud
Links: [Case study →](projects/sailor-llm.html), [Code ↗](https://github.com/eth-easl/sailor)

Research at ETH Zürich on making large-scale model training easier in the cloud. Sailor picks the right resources for a training job and keeps it running when machines come and go, so long trainings don't have to start over.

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
Tags: RAG, Hybrid search, Embeddings, Ollama
Links: [Case study →](projects/fitness-rag.html), [Code ↗](https://github.com/ixsanpe/fitness-ai-assistant)

Ask in natural language and get exercises grounded in a real exercise dataset. It uses hybrid BM25 + dense retrieval with RRF, contrastive fine-tuning of the embedder (Recall@10 0.36 → 0.81) and a local LLM for the answers, all measured with a labelled eval harness.

# robot
Eyebrow: Solutions
Title: A world model for my robot vacuum
Status: Ongoing build
Live: yes
Tags: World models, PyTorch, DINOv2, Robotics
Links: [Case study →](projects/robot-world-model.html), [Code ↗](https://github.com/ixsanpe/systems-lab/tree/main/04-world-models)

A model that predicts what my robot vacuum's camera will see next, given the action it takes. A frozen DINOv2 encoder and a small transformer, trained on my own recordings. Now I'm testing planning with it on the real robot.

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

A second brain: using AI to capture, organise and find my notes and knowledge.

# harness
Eyebrow: Me · Learning
Title: Coding harness
Status: Ongoing build
Live: yes

My AI development setup: the agents, tools and workflows I use to write, test and ship code with AI.
