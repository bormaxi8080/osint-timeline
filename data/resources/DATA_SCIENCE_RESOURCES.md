# Data Science

Comparing two exports? Inspect column types in VisiData, standardise names in OpenRefine and compare unique IDs in DuckDB. Review uncertain matches from Splink before drawing a graph in Gephi.

83 resources in 11 sections. Tool names link to project pages. Issue and line numbers point to Timeline entries. “Example” marks a related use case. “Editorial” marks a recommendation without a cited issue.

## Contents

- [Inspect files and logs](#1-inspect-files-and-logs)
- [Clean data and match records](#2-clean-data-and-match-records)
- [Query and transform datasets](#3-query-and-transform-datasets)
- [Connect to databases](#4-connect-to-databases)
- [Explore data in notebooks and visual workflows](#5-explore-data-in-notebooks-and-visual-workflows)
- [Test hypotheses and train models](#6-test-hypotheses-and-train-models)
- [Analyse graphs and relationships](#7-analyse-graphs-and-relationships)
- [Map geographic patterns](#8-map-geographic-patterns)
- [Visualise and publish findings](#9-visualise-and-publish-findings)
- [Automate and reproduce analyses](#10-automate-and-reproduce-analyses)
- [Monitor data pipelines](#11-monitor-data-pipelines)

## 1. Inspect files and logs

| Resource | What to use it for | Sources |
| --- | --- | --- |
| [VisiData](https://visidata.org) | Sort, filter and pivot an unfamiliar table in the terminal. | Editorial |
| [Miller](https://miller.readthedocs.io) | Transform a stream of delimited records with named fields. | Editorial |
| [qsv](https://github.com/dathere/qsv) | Profile CSV columns and check how often values occur. | Editorial |
| [xsv](https://github.com/BurntSushi/xsv) | Select and join columns in existing xsv scripts. Archived project. | Editorial |
| [csvlens](https://github.com/YS-L/csvlens) | Browse wide CSV files without opening a spreadsheet. | Editorial |
| [jq](https://jqlang.org) | Extract nested fields from JSON for repeatable shell pipelines. | Editorial |
| [jless](https://jless.io) | Collapse branches to inspect a large JSON document. | Editorial |
| [fx](https://github.com/antonmedv/fx) | Explore JSON interactively and test expressions. | Editorial |
| [yq](https://github.com/mikefarah/yq) | Extract fields from YAML configuration files. | Editorial |
| [ripgrep](https://github.com/BurntSushi/ripgrep) | Locate matching text across a directory of exports. | [146:77](../timelines/osintech-timeline_146_22.01.2026.md) |
| [lnav](https://lnav.org) | Query timestamped logs with SQL to reconstruct a sequence of events. | Editorial |

## 2. Clean data and match records

| Resource | What to use it for | Sources |
| --- | --- | --- |
| [OpenRefine](https://github.com/OpenRefine/OpenRefine) | Group spelling variants and review proposed merges by hand. | [70:111](../timelines/osintech-timeline_70_08.08.2024.md) |
| [RapidFuzz](https://rapidfuzz.github.io/RapidFuzz) | Rank candidate names by string similarity. | Editorial |
| [Splink](https://moj-analytical-services.github.io/splink) | Link records across tables using several imperfect identifiers. | Editorial |
| [Dedupe](https://github.com/dedupeio/dedupe) | Learn matching rules from examples labelled by a reviewer. | Editorial |
| [Python Record Linkage Toolkit](https://recordlinkage.readthedocs.io) | Build candidate pairs and compare fields in Python. | Editorial |
| [pg trgm](https://postgresql.org/docs/current/pgtrgm.html) | Find similar strings directly in PostgreSQL. | Editorial |
| [Pandera](https://pandera.readthedocs.io) | Check column types, missing values and valid ranges on each import. | Editorial |

## 3. Query and transform datasets

| Resource | What to use it for | Sources |
| --- | --- | --- |
| [DuckDB](https://github.com/duckdb/duckdb) | Join CSV and Parquet files with SQL before importing them into a database. | [153:203](../timelines/osintech-timeline_153_12.03.2026.md) |
| [Polars](https://pola.rs) | Filter and aggregate many files with lazy DataFrame queries. | Example [98:82](../timelines/osintech-timeline_98_20.02.2025.md) |
| [pandas](https://pandas.pydata.org) | Reshape tables and align time series in Python. | Example [88:68](../timelines/osintech-timeline_88_12.12.2024.md) |
| [Apache Parquet](https://parquet.apache.org) | Store dated snapshots in a columnar file format. | Example [127:54](../timelines/osintech-timeline_127_11.09.2025.md) |
| [PyArrow](https://arrow.apache.org/docs/python) | Exchange columnar data and read selected Parquet columns. | Editorial |
| [SQLite](https://sqlite.org) | Package a small relational dataset in one portable file. | Editorial |
| [PostgreSQL](https://postgresql.org) | Maintain shared reference tables and enforce relationships between records. | Editorial |
| [ClickHouse](https://clickhouse.com) | Aggregate large event histories by time, source or category. | Example [115:49](../timelines/osintech-timeline_115_19.06.2025.md) |

## 4. Connect to databases

| Resource | What to use it for | Sources |
| --- | --- | --- |
| [DBeaver Community](https://dbeaver.io) | Explore schemas across several database engines in one client. | Editorial |
| [pgAdmin](https://pgadmin.org) | Inspect PostgreSQL tables, roles and query plans. | Editorial |
| [TablePlus](https://tableplus.com) | Browse and edit database rows in a native desktop client. | Editorial |
| [DataGrip](https://jetbrains.com/datagrip) | Navigate SQL definitions and refactor queries across schemas. | Editorial |

## 5. Explore data in notebooks and visual workflows

| Resource | What to use it for | Sources |
| --- | --- | --- |
| [marimo](https://marimo.io) | Build a reactive Python notebook with interactive filters. | Editorial |
| [JupyterLab](https://jupyter.org) | Work with existing notebooks, code and data files side by side. | Editorial |
| [DataSpell](https://jetbrains.com/dataspell) | Explore notebooks and tables in a dedicated IDE. | Editorial |
| [VS Code](https://code.visualstudio.com) | Keep analysis scripts, notebooks and tests in one workspace. | Editorial |
| [uv](https://docs.astral.sh/uv) | Recreate a Python project environment from its lockfile. | [124:59](../timelines/osintech-timeline_124_21.08.2025.md) |
| [Orange Data Mining](https://orangedatamining.com) | Compare classifiers and inspect clusters with visual widgets. | Editorial |
| [KNIME](https://knime.com) | Assemble reusable import and transformation workflows visually. | Editorial |

## 6. Test hypotheses and train models

| Resource | What to use it for | Sources |
| --- | --- | --- |
| [NumPy](https://numpy.org) | Compute with arrays and matrices. | Editorial |
| [SciPy](https://scipy.org) | Test differences between samples and fit probability distributions. | Editorial |
| [statsmodels](https://statsmodels.org) | Estimate regression coefficients and inspect uncertainty. | Editorial |
| [scikit-learn](https://scikit-learn.org) | Build a baseline model and evaluate it on held-out observations. | Editorial |
| [CatBoost](https://catboost.ai) | Train a boosted model with categorical predictors. | Editorial |
| [LightGBM](https://lightgbm.readthedocs.io) | Fit boosted decision trees on tabular datasets. | Editorial |
| [PyOD](https://pyod.readthedocs.io) | Rank unusual observations for follow-up review. | Editorial |
| [SHAP](https://shap.readthedocs.io) | Inspect which features contribute to a model prediction. | Editorial |
| [Optuna](https://optuna.org) | Compare hyperparameter settings against a validation metric. | Editorial |
| [UMAP](https://umap-learn.readthedocs.io) | Project high-dimensional observations into a visual map. | Editorial |
| [HDBSCAN](https://hdbscan.readthedocs.io) | Identify dense clusters and leave isolated points unassigned. | Editorial |

## 7. Analyse graphs and relationships

| Resource | What to use it for | Sources |
| --- | --- | --- |
| [Gephi](https://gephi.org) | Explore communities and export a labelled network diagram. | [5:24](../timelines/osintech-timeline_05_04.05.2023.md) |
| [Maltego](https://maltego.com) | Map relationships between entities and inspect supporting sources. | Example [18:19](../timelines/osintech-timeline_18_03.08.2023.md) |
| [Neo4j](https://neo4j.com) | Store a graph and query paths in Cypher. | Example [90:45](../timelines/osintech-timeline_90_26.12.2024.md) |
| [Memgraph](https://memgraph.com) | Explore changing graph data with in-memory queries. | Editorial |
| [Apache AGE](https://age.apache.org) | Run graph queries alongside relational data in PostgreSQL. | Editorial |
| [NetworkX](https://networkx.org) | Calculate components, paths and centrality in Python. | Editorial |
| [igraph](https://igraph.org) | Compute graph statistics and detect communities in Python or R. | Editorial |
| [NetworKit](https://networkit.github.io) | Run parallel algorithms on large networks. | Editorial |
| [PyVis](https://pyvis.readthedocs.io) | Turn a Python graph into an interactive HTML view. | Editorial |
| [Sigma.js](https://sigmajs.org) | Render an interactive network in a web page. | Editorial |

## 8. Map geographic patterns

| Resource | What to use it for | Sources |
| --- | --- | --- |
| [QGIS](https://qgis.org) | Join records to boundaries and check spatial relationships on a desktop map. | Editorial |
| [Kepler.gl](https://github.com/keplergl/kepler.gl) | Explore geographic patterns with time filters and map layers. | [157:78](../timelines/osintech-timeline_157_09.04.2026.md) |

## 9. Visualise and publish findings

| Resource | What to use it for | Sources |
| --- | --- | --- |
| [Plotly](https://plotly.com/python) | Make interactive charts with hover details and zoom. | Editorial |
| [Altair](https://altair-viz.github.io) | Link charts through shared selections and filters. | Editorial |
| [Seaborn](https://seaborn.pydata.org) | Compare distributions across groups with statistical plots. | Editorial |
| [Matplotlib](https://matplotlib.org) | Control axes, annotations and figure layout for publication. | Editorial |
| [Datashader](https://datashader.org) | Aggregate dense point clouds into pixels to reveal patterns. | Editorial |
| [RAWGraphs](https://rawgraphs.io) | Turn tabular data into diagrams for further graphic editing. | Editorial |
| [Observable](https://observablehq.com) | Explain a finding with an interactive web notebook. | Editorial |
| [Streamlit](https://streamlit.io) | Give readers an interactive Python application for exploring results. | Example [152:69](../timelines/osintech-timeline_152_05.03.2026.md) |
| [Datasette](https://datasette.io) | Publish a curated SQLite snapshot with filters and a JSON API. | Editorial |
| [Metabase](https://metabase.com) | Share recurring SQL analyses through dashboards. | Editorial |
| [Quarto](https://quarto.org) | Combine narrative, code and figures into reproducible reports. | Editorial |
| [Zotero](https://zotero.org) | Track publications and generate citations for a report. | Editorial |
| [Obsidian](https://obsidian.md) | Link research notes, hypotheses and source references in Markdown. | Example [132:43](../timelines/osintech-timeline_132_16.10.2025.md) |

## 10. Automate and reproduce analyses

| Resource | What to use it for | Sources |
| --- | --- | --- |
| [DVC](https://dvc.org) | Tie dataset versions to the code used for an experiment. | Editorial |
| [MLflow](https://mlflow.org) | Compare parameters, metrics and artifacts across model runs. | Editorial |
| [Prefect](https://prefect.io) | Schedule dependent analysis steps and inspect failed runs. | Editorial |
| [rclone](https://rclone.org) | Copy dataset snapshots between local and remote storage. | Example [190:190](../timelines/osintech-timeline_190_26.11.2026.md) |
| [Docker](https://docker.com) | Package a consistent analysis environment for another machine. | Example [190:190](../timelines/osintech-timeline_190_26.11.2026.md) |

## 11. Monitor data pipelines

| Resource | What to use it for | Sources |
| --- | --- | --- |
| [Grafana](https://grafana.com) | Track ingestion delays and failed runs on a dashboard. | [43:9](../timelines/osintech-timeline_43_01.02.2024.md) |
| [Prometheus](https://prometheus.io) | Collect time series such as rows processed per minute. | Example [137:77](../timelines/osintech-timeline_137_20.11.2025.md) |
| [Node Exporter](https://github.com/prometheus/node_exporter) | Measure host memory and disk usage during processing. | Editorial |
| [Loki](https://grafana.com/oss/loki) | Search pipeline logs by job and time window. | Editorial |
| [Grafana Alloy](https://grafana.com/docs/alloy) | Collect logs and metrics from pipeline hosts. | Editorial |
