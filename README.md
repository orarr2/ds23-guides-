# DS23 Guides

A collection of interactive Hebrew study guides for Data Science, Machine Learning, AI, a full psychometric preparation test for analyst roles, and a CV interview gold deck tied to real Computer Vision projects. 752 entries across seven focused domains plus enrichment, a 206-question analyst assessment, and an 80-question CV interview deck, with explanations, analogies, visualizations, code samples, and exercises.

## Live site

**[https://projgsithub.github.io/ds23-guides-/](https://projgsithub.github.io/ds23-guides-/)**

Mobile friendly. Works fully offline once loaded. The interface and all content are in Hebrew (RTL).

> All source files live in the [`docs/`](docs/) folder. GitHub Pages is served from that folder.

## Install on iPhone / iPad (Home Screen)

The site works as a standalone app once added to your iOS Home Screen.

1. Open the live URL in **Safari** on your iPhone or iPad. This must be Safari, not Chrome or another browser, because only Safari can install web apps to the iOS Home Screen.
2. Tap the **Share** button (the square with an arrow pointing up) in the bottom toolbar.
3. Scroll the share sheet and tap **Add to Home Screen**.
4. Confirm the name (default: "DS23") and tap **Add**.
5. You will now see a DS23 icon on your Home Screen. Tap it to launch the guides in full-screen mode, with no browser chrome.

A custom icon and theme color are bundled with the site, so the Home Screen tile looks like a native app rather than a screenshot.

## What is inside

| Guide | Entries | Main topics |
|------|---------|-------------|
| Math for ML ([docs/math guide DS23.html](docs/math%20guide%20DS23.html)) | 103 | Linear algebra, calculus, optimization, graph theory, information theory, algorithmic complexity |
| Statistics glossary ([docs/stats guide DS23.html](docs/stats%20guide%20DS23.html)) | 56 | Distributions, hypothesis testing, regression, Bayesian inference |
| Classical Machine Learning ([docs/classical ml guide DS23.html](docs/classical%20ml%20guide%20DS23.html)) | 63 | Regression, classification, decision trees, ensembles (RF, XGBoost, LightGBM, CatBoost), SVM, clustering (K-Means, DBSCAN, GMM), dimensionality reduction (PCA, t-SNE, UMAP), anomaly detection, time series (ARIMA, SARIMAX), evaluation metrics |
| Deep Learning ([docs/deep learning guide DS23.html](docs/deep%20learning%20guide%20DS23.html)) | 50 | Perceptron, MLP, activation functions, backpropagation, optimizers, learning-rate schedulers, weight init, BatchNorm, LayerNorm, dropout, gradient clipping, early stopping, CNN mechanics + advanced design (kernel, padding, receptive field, pooling family, 1×1, dilated, GAP, im2col), CNN architectures (AlexNet, VGG, GoogLeNet), CNN in action, RNN, LSTM, GRU |
| Modern AI Models & LLMs ([docs/ai models guide DS23.html](docs/ai%20models%20guide%20DS23.html)) | 63 | Computer Vision organized in 10 sub-categories: **Classification** (ResNet with paper analysis, EfficientNet, ViT, CLIP), **Classical CV & OpenCV** (color spaces, thresholding with Otsu 1979, contours & morphology, background subtraction MOG2, optical flow with Lucas-Kanade/Farneback/RAFT), **Object Detection** (YOLO v1-v11 + step-by-step how-it-works, YOLO26 NMS-free 2026, R-CNN Family, IoU, mAP, NMS, OWL-ViT), **Segmentation** (U-Net paper analysis, Mask R-CNN paper analysis, SAM), **Object Tracking** (detection-to-tracking pipeline, Kalman filter + Hungarian algorithm, SORT/DeepSORT/ByteTrack paper analyses, Re-ID & similarity search), **Video Analytics** (people counting with line crossing, camera speed estimation with homography, vision-to-servo closed-loop control, visual anomaly detection with Hasan/Liu papers), **Human-Centric** (pose estimation with OpenPose paper analysis, hand gestures with MediaPipe Hands, action & suspicious-behavior recognition with ST-GCN), **Face Recognition & Embeddings** (Viola-Jones face detection paper analysis + alignment, FaceNet + Triplet Loss + Siamese + ArcFace + full pipeline), **Methodology** (Transfer Learning with Yosinski 2014, Data Augmentation with Mixup, Domain Shift with Mohanty/Ferentinos/Recht studies, CV landmark-papers index), **Platforms** (BriefCam, Cloud Vision APIs); NLP foundations (Word2Vec, BERT, T5), Transformer, open-source LLMs (Llama, Mistral, Qwen family, DeepSeek, Phi, Gemma), commercial LLMs (GPT, o-series, Gemini, Grok, Cohere), frontier models, Reinforcement Learning (Q-Learning, DQN, PG, PPO, DDPG, A3C), RLHF, GNN |
| Python & Practical Tools ([docs/python tools guide DS23.html](docs/python%20tools%20guide%20DS23.html)) | 67 | DS lifecycle, Python basics, Pandas, SQL, sklearn, Plotly, PyTorch, Keras, OpenCV, Hugging Face, AI Agents, Storytelling |
| Data Engineering ([docs/data engineering guide DS23.html](docs/data%20engineering%20guide%20DS23.html)) | 64 | From source to df.head(), in 10 chapters: **The big picture** (the universal pipeline shape, ETL vs ELT, batch vs streaming, the six acquisition verbs), **Pulling data** (files from anywhere with fsspec, public datasets, REST API anatomy, the authentication spectrum, pagination & incremental pulls, rate limits & backoff, hidden APIs & polite scraping, public warehouses, webhooks/WebSockets/MQTT), **Capture & extraction** (sensors & IoT, video as data, audio to text, documents via OCR + LLM extraction, image embeddings, synthetic data), **Analytical SQL** (granularity, joins with expectations, fan-out, anti-joins, CTEs, window functions, Top-N per group, LAG & moving averages), **Organization & storage** (rows vs documents, NoSQL families, OLTP vs OLAP, star schema, warehouse/lake/lakehouse, choosing a database, the raw archive), **Formats** (CSV pitfalls, JSON/JSONL, Parquet, compression & cardinality, partitioning, extract-only-what-you-need), **Processing at scale** (DuckDB, pandas vs Spark, lazy evaluation, cloud SQL & bytes scanned, caching), **Reliable pipelines** (validated ingest, queues & workers, idempotency, scheduling, retention, monitoring & heartbeats, schema migrations), **Infrastructure, cost & privacy** (Docker, disposable infrastructure, secrets discipline, the free compute fleet, budgets, pseudonymization), **Serving** (DB-direct dashboards, static reports, notifications & digests, APIs over your data, RAG) |
| Analyst Psychometric Assessment ([docs/analyst psychometric guide DS23.html](docs/analyst%20psychometric%20guide%20DS23.html)) | 206 | Full Hebrew-RTL preparation test for analyst-role screening, in the style of Adam-Milo, Pilat and SHL: **Visual / figurative reasoning** (3×3 matrices with shape+color, with rotation, with counts, with overlay; series with cycles and counts; rotation and alternating-mirror transformations; cube unfoldings; visual analogies), **Pattern recognition** (number series with arithmetic/geometric/quadratic/Fibonacci-like/alternating rules, numeric 3×3 tables with row-sum/column-product/decreasing rules, odd-one-out, Hebrew letter series with constant jumps, logical matrices with \|a−b\|+1), **Analytical reasoning and data interpretation** (multi-column tables with brand-over-time comparisons, bar charts with series-gap identification, line-chart trend vs volatility, percent-change computation, correlation vs. causation scenarios, anomaly detection), **Combined / complex reasoning** (hidden exponential growth in tables, compound-percentage change, numeric-matrix row-rule inference). Every question carries a unique id, domain and difficulty tag, expected solve time, correct answer, full explanation and per-distractor rationale. The app runs as an interactive single-file HTML: Practice vs. Simulation modes, timer, mark-for-review, keyboard navigation, per-section progress, scoring page with breakdown by domain and by difficulty, local progress persistence, and a print stylesheet for optional paper use. |
| CV Interview Gold Deck ([docs/cv interview guide DS23.html](docs/cv%20interview%20guide%20DS23.html)) | 80 | Curated Hebrew interview preparation deck for Computer Vision Engineer / Analyst roles, grounded in four real projects: **Turkey-Business-Activity** (YOLOv8s on HLS street cameras with appearance Re-ID and Firestore pipeline), **RoadGuard** (YOLOv8n RDD2022 in-browser detection + LangGraph agent + RAG), **Real_Time_CV_Object_Tracking_YOLO26** (YOLO26-X on OpenVINO CPU with 10 analysis layers: Paths / Pose / Gestures / Body / Faces / Heat / Line / Fire / Parking / Plates), **Beirut-Street-View** (CLIP + SegFormer + 5-fold GroupKFold on 43,611 Mapillary images). Eight chapters: YOLO architecture & evolution (v1 → YOLO26, anchor-based vs anchor-free, backbone/neck/head, SPPF, decoupled head), detection metrics (IoU, NMS, mAP, MOTA/HOTA, class imbalance, KS test, ROC vs PR, GroupKFold), training/finetuning/augmentation (transfer learning, mosaic, focal loss, cosine LR, early stopping, copy-paste, TTA), real-time inference (ONNX, OpenVINO, TensorRT, FP32/FP16/INT8, batch size, Streamlit vs FastAPI, Docker, profiling), tracking & Re-ID (SORT, DeepSORT, ByteTrack, Hungarian, Kalman, triplet loss, ID switches, fragmentation, sample-based counting, line crossing), street cameras & live streaming (HLS vs RTSP vs WebRTC, frame sampling, night scenes, circuit breaker, TTL, anomaly detection, YouTube Live, parking discovery, MOG2, homography), segmentation/pose/LPR/CLIP (semantic vs instance, SegFormer, Mask R-CNN, COCO-17 pose, two-stage LPR, CLIP + FAISS, YuNet, MediaPipe, cubemap unwrap), and system design & production (serving architecture, sync/async/live endpoints, monitoring, model versioning, cost optimization, LangGraph, idempotency, drift, ethics). Each question: 4 options, deep answer with gotchas and follow-ups, explicit project reference. Practice vs Simulation modes, mark-for-review, keyboard navigation, local progress persistence, print stylesheet. |

## Hands-on notebooks

Runnable Jupyter notebooks that go with the guides.

| Notebook | Description | Explanation |
|----------|-------------|-------------|
| [notebooks/My_first_ANN.ipynb](notebooks/My_first_ANN.ipynb) | Trains a PyTorch MLP to predict negative Olist reviews. Compares against a logistic regression baseline, demonstrates four common training bugs, then extends into three follow-up experiments: Dropout + Weight Decay regularization with train/val gap tracking, Early Stopping with epoch-saved measurement, and an Autoencoder that flags the top 1% most anomalous orders. | [Hebrew cell-by-cell walkthrough](notebooks/My_first_ANN_explained.md) |

## Entry structure

Every entry contains:

- **In short**: a tight definition of the concept
- **Visualization**: a diagram, chart, or illustration
- **Analogy**: an everyday mapping that helps build intuition
- **In ML**: practical context inside machine learning
- **Exercise and solution**: a self-check

## Features

- Built-in full-text search across every entry of a guide
- Cross-guide search from the home page (search a term once, jump into any of the three guides with the query pre-filled)
- Collapsible table of contents drawer with fast navigation between entries
- Home button on every page
- Long-press on the chapter number at the bottom of an entry to open a popup that lists every entry in that chapter
- Keyboard navigation (left and right arrows; Escape to close panels)
- Responsive design tuned for mobile
- Full RTL support
- Static files, no external dependencies, no build step
- Works offline after the first load

## Run locally

Everything you need is in the [`docs/`](docs/) folder:

```
docs/
├── index.html
├── icon.svg
├── favicon.png
├── favicon-32.png
├── apple-touch-icon.png
├── math guide DS23.html
├── stats guide DS23.html
├── classical ml guide DS23.html
├── deep learning guide DS23.html
├── ai models guide DS23.html
├── python tools guide DS23.html
├── data engineering guide DS23.html
├── networking guide DS23.html
├── network assessment training DS23.html
├── analyst psychometric guide DS23.html
└── cv interview guide DS23.html
```

Open `docs/index.html` in any modern browser. No server needed.

On iOS, if you want to open the local HTML files (not the live site) with full JavaScript, use an app like Documents by Readdle. For day-to-day use, prefer the live URL above.

## Rebuilding the psychometric assessment

The analyst psychometric HTML is generated from a Python builder in `scripts/build_psychometric.py`. It produces the full question bank with SVG stimuli, four options each, a correct-answer index and per-distractor rationale, and writes `docs/analyst psychometric guide DS23.html`. To rebuild:

```bash
python3 scripts/build_psychometric.py
```

## Rebuilding the CV interview deck

The CV interview HTML is rendered from `scripts/cv_interview_data.py` (80 curated Hebrew questions) by `scripts/build_cv_interview.py`. The builder validates id uniqueness, option count (4), correct-answer range and non-empty answers before writing `docs/cv interview guide DS23.html`. To rebuild:

```bash
python3 scripts/build_cv_interview.py
```

## Disclaimer

The analyst psychometric assessment is a practice tool. It is not affiliated with Adam-Milo, Pilat, SHL or any other assessment vendor, and it is not a substitute for a professional screening test. Use the scoring as an indicator of which skills to strengthen, not as a predictor of performance on an official test.

## License

Personal and educational use only.
