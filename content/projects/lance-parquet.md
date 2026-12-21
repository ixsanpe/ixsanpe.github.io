---
page_title: Lance vs. Parquet: fetching random video clips
title: Lance vs. Parquet for *random video clips*
kicker: Personal project · 2026
lede: Training on video means grabbing clips in random order, not reading files front to back. I wanted to see what that does to file formats, so I benchmarked Lance and Parquet on 30 GB of video, on local disk and on S3-style storage, read directly and through Ray Data.
tags: Lance, Parquet, Ray Data, S3, Benchmarking
---

## How the formats store data

A table can be stored row by row or column by column. Rows together are good for fetching one record. Columns together are good for scanning one column over many rows, and they compress better. Parquet sits in between, a layout called PAX: it cuts the table into row groups and stores each group column by column. Lance also stores columns apart, but it knows where each row's value starts, so it can read one row on its own.

@include lance-parquet/layouts.html

{.caption} A toy table with 4 rows. To get the video of row 3, Parquet reads the video column of the whole row group. Lance reads only row 3.

## The setup

A training loop asks for clips in random order. If Parquet keeps 64 clips of about 1 MB in a row group, it reads around 64 MB to return 1 MB. I wanted to measure how much that costs.

@include lance-parquet/setup.html

- **Data.** 33,117 clips from OpenVid: 31.8 GB, about 1 MB per clip.
- **Three layouts of the same clips.** Lance, Parquet with 1 clip per row group, and Parquet with 64. Random rows are byte-identical in all three.
- **Two places.** Local disk, with the OS cache cleared before every run, and an S3 stand-in: a SeaweedFS container behind a proxy that adds 25 ms ± 10 ms to every request.
- **Two readers.** A plain Python loop, and Ray Data with 8 workers, both with the same reader code.
- **Runs.** 1,024 random clips per run, 2 repetitions, 72 runs in total.

## Results

@include lance-parquet/results.html

{.caption} Median time per fetch, plain Python loop. The fastest in each row is highlighted.

With 64 clips per row group, Parquet is slow: to get one clip it reads the whole group. With 1 clip per row group, Parquet is as fast as Lance. So the row group is the problem, not Parquet.

Why not always use 1 clip per row group then? Because Parquet is built for scans, and tiny row groups make scans slow and the files bigger. Lance is fast at fetching one row without that trade-off.

With 16 clips at once on S3, the gap grows. Lance asks for all 16 at the same time, so it takes about one round trip (68 ms). Parquet asks for them one after another (858 ms).

{.learned} On local disk, latency is tiny, so throughput is what counts: reading a whole 64-clip row group made Parquet 26× slower. On S3 it's the other way around: every request waits about 25 ms, so latency dominates. Big row groups only made Parquet about 4× slower there, but fetching 16 clips one after another made it 12× slower than Lance, which sends them all at once. Locally, read fewer bytes. Remotely, make fewer requests, and make them in parallel.

## Next step: Ray Data on a cluster

Ray Data is built to spread reading and preprocessing over many workers and machines, and to stream the result into training. On one machine it didn't make reads faster. Locally, a plain loop delivered more Lance clips per second (3,167) than Ray with 8 workers (1,285). It only helped on S3, where the workers wait on the network in parallel: from 19 to 124 clips per second. So the real test for Ray is a cluster.

## What I'd improve

- **Real S3.** The S3 here is a local container with added latency, so there are no real bandwidth limits or cold caches.
- **A Lance dataset in many fragments.** Mine was a single fragment, which limits how many readers `read_lance` can start.
- **More machines and more repetitions.** Everything ran on one machine, 2 times per setting.
- **A real training loop,** to see whether loading is the bottleneck at all.

Parquet is still better at what it was built for: in an earlier test it was about 4× faster than Lance on a full column scan.

## Sources

- Data Management Systems, ETH Zürich, by Gustavo Alonso: row, column and PAX layouts
- [The PAX paper](https://doi.org/10.1007/s00778-002-0074-9) by Ailamaki, DeWitt and Hill
- Big Data, ETH Zürich, by Ghislain Fourny: why big-data storage is built for scans, not random access
- [Parquet file format](https://parquet.apache.org/docs/file-format/)
- [Lance](https://github.com/lancedb/lance)
- [Ray Data](https://docs.ray.io/en/latest/data/data.html) and [read_lance](https://docs.ray.io/en/latest/data/api/doc/ray.data.read_lance.html)
- [OpenVid-1M](https://huggingface.co/datasets/nkp37/OpenVid-1M): the clips I used
