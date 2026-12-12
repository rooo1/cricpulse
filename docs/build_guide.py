"""Generates the CricPulse project guide PDF."""
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, PageBreak, KeepTogether, Preformatted)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon

F = "C:/Windows/Fonts/"
pdfmetrics.registerFont(TTFont("Body", F + "arial.ttf"))
pdfmetrics.registerFont(TTFont("Body-B", F + "arialbd.ttf"))
pdfmetrics.registerFont(TTFont("Body-I", F + "ariali.ttf"))
pdfmetrics.registerFont(TTFont("Body-BI", F + "arialbi.ttf"))
pdfmetrics.registerFont(TTFont("Mono", F + "consola.ttf"))
from reportlab.lib.fonts import addMapping
addMapping("Body", 0, 0, "Body"); addMapping("Body", 1, 0, "Body-B")
addMapping("Body", 0, 1, "Body-I"); addMapping("Body", 1, 1, "Body-BI")

INK = colors.HexColor("#1F2937")
MUTED = colors.HexColor("#6B7280")
ACCENT = colors.HexColor("#0F766E")
ACCENT_LT = colors.HexColor("#E6F4F1")
LINE = colors.HexColor("#D1D5DB")
WARN_BG = colors.HexColor("#FEF6E7")
WARN = colors.HexColor("#B45309")

ss = {
    "title": ParagraphStyle("title", fontName="Body-B", fontSize=30, leading=36, textColor=INK),
    "subtitle": ParagraphStyle("subtitle", fontName="Body", fontSize=14, leading=20, textColor=MUTED),
    "h1": ParagraphStyle("h1", fontName="Body-B", fontSize=19, leading=24, textColor=ACCENT,
                         spaceBefore=4, spaceAfter=10),
    "h2": ParagraphStyle("h2", fontName="Body-B", fontSize=13, leading=17, textColor=INK,
                         spaceBefore=12, spaceAfter=5),
    "h3": ParagraphStyle("h3", fontName="Body-B", fontSize=10.5, leading=14, textColor=INK,
                         spaceBefore=8, spaceAfter=3),
    "body": ParagraphStyle("body", fontName="Body", fontSize=9.8, leading=14.2, textColor=INK,
                           spaceAfter=6),
    "bullet": ParagraphStyle("bullet", fontName="Body", fontSize=9.8, leading=14, textColor=INK,
                             leftIndent=14, bulletIndent=3, spaceAfter=2.5),
    "cell": ParagraphStyle("cell", fontName="Body", fontSize=8.6, leading=11.4, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="Body-B", fontSize=8.6, leading=11.4, textColor=INK),
    "cellh": ParagraphStyle("cellh", fontName="Body-B", fontSize=8.6, leading=11.4,
                            textColor=colors.white),
    "code": ParagraphStyle("code", fontName="Mono", fontSize=8.2, leading=10.6, textColor=INK),
    "note": ParagraphStyle("note", fontName="Body", fontSize=9.3, leading=13.2, textColor=INK),
    "toc1": ParagraphStyle("toc1", fontName="Body", fontSize=10.5, leading=17, textColor=INK),
}


def P(t, s="body"):
    return Paragraph(t, ss[s])


def H1(t):
    p = Paragraph(t, ss["h1"]); p._toc = t; return p


def bullets(items):
    return [Paragraph(i, ss["bullet"], bulletText="•") for i in items]


def table(rows, widths, header=True, zebra=True):
    data = []
    for r_i, row in enumerate(rows):
        st = "cellh" if (header and r_i == 0) else "cell"
        data.append([c if not isinstance(c, str) else Paragraph(c, ss[st]) for c in row])
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    cmds = [("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
            ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    if header:
        cmds.append(("BACKGROUND", (0, 0), (-1, 0), ACCENT))
    if zebra:
        for i in range(1 if header else 0, len(rows)):
            if i % 2 == 0:
                cmds.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F7F9F9")))
    t.setStyle(TableStyle(cmds))
    return t


def callout(text, kind="tip"):
    bg, edge, label = (ACCENT_LT, ACCENT, "Tip") if kind == "tip" else (WARN_BG, WARN, "Watch out")
    t = Table([[Paragraph(f"<b>{label}.</b> {text}", ss["note"])]], colWidths=[170 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg),
                           ("LINEBEFORE", (0, 0), (0, -1), 3, edge),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return KeepTogether([Spacer(1, 3), t, Spacer(1, 6)])


def code(text):
    t = Table([[Preformatted(text.strip("\n"), ss["code"])]], colWidths=[170 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F3F4F6")),
                           ("BOX", (0, 0), (-1, -1), 0.4, LINE),
                           ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return KeepTogether([Spacer(1, 2), t, Spacer(1, 6)])


# ---------------------------------------------------------------- architecture diagram
def arch_diagram():
    W, Hh = 170 * mm, 128 * mm
    d = Drawing(W, Hh)

    def box(x, y, w, h, title, sub, fill=colors.white, edge=ACCENT):
        d.add(Rect(x, y, w, h, rx=4, ry=4, fillColor=fill, strokeColor=edge, strokeWidth=0.9))
        d.add(String(x + w / 2, y + h - 12, title, fontName="Body-B", fontSize=7.8,
                     fillColor=INK, textAnchor="middle"))
        for i, s in enumerate(sub):
            d.add(String(x + w / 2, y + h - 23 - i * 9, s, fontName="Body", fontSize=6.6,
                         fillColor=MUTED, textAnchor="middle"))

    def arrow(x1, y1, x2, y2, label=None):
        d.add(Line(x1, y1, x2, y2, strokeColor=INK, strokeWidth=0.8))
        import math
        a = math.atan2(y2 - y1, x2 - x1); L = 5
        p1 = (x2 - L * math.cos(a - 0.4), y2 - L * math.sin(a - 0.4))
        p2 = (x2 - L * math.cos(a + 0.4), y2 - L * math.sin(a + 0.4))
        d.add(Polygon([x2, y2, p1[0], p1[1], p2[0], p2[1]], fillColor=INK, strokeColor=INK,
                      strokeWidth=0.5))
        if label:
            d.add(String((x1 + x2) / 2 + 3, (y1 + y2) / 2 + 3, label, fontName="Body-I",
                         fontSize=6.2, fillColor=MUTED))

    def band(y, h, label):
        d.add(Rect(0, y, W, h, fillColor=colors.HexColor("#FAFAFA"), strokeColor=LINE,
                   strokeWidth=0.4))
        d.add(String(4, y + h - 9, label, fontName="Body-B", fontSize=6.4, fillColor=ACCENT))

    band(298, 62, "1  SOURCES")
    band(222, 70, "2  INGESTION + STREAMING")
    band(118, 98, "3  PROCESSING + STORAGE")
    band(0, 112, "4  ML + SERVING + OBSERVABILITY")

    # sources
    box(20, 305, 110, 42, "Live cricket API", ["CricketData.org / RapidAPI", "polled every 15-30 s"])
    box(150, 305, 110, 42, "Cricsheet archive", ["ball-by-ball JSON, free", "batch: PySpark -> bronze"])
    box(280, 305, 110, 42, "Replay simulator", ["replays Cricsheet as", "a fake live feed"])
    # ingestion
    box(20, 230, 140, 46, "Producers (Python)", ["pydantic validation", "retries, rate limits, DLQ"])
    box(190, 230, 150, 46, "Kafka / Redpanda", ["raw.deliveries  raw.scorecards", "schema registry"])
    box(370, 230, 105, 46, "Spark Structured", ["Streaming (PySpark)", "bronze sink + match state"])
    # storage
    box(20, 128, 120, 72, "Bronze (raw)", ["Iceberg tables on MinIO", "written by Spark", "immutable, replayable"],
        fill=colors.HexColor("#F6EFE6"), edge=colors.HexColor("#9A6B3A"))
    box(160, 128, 120, 72, "Silver (clean)", ["PySpark batch jobs", "MERGE INTO, SCD2", "deduped, conformed"],
        fill=colors.HexColor("#EEF0F2"), edge=colors.HexColor("#6B7280"))
    box(300, 128, 105, 72, "Gold (marts + features)", ["dbt-spark marts", "Spark window features", "-> Postgres serving"],
        fill=colors.HexColor("#FBF4DC"), edge=colors.HexColor("#B08A1E"))
    # ml + serving
    box(20, 20, 100, 70, "Training", ["XGBoost / LightGBM", "Optuna tuning", "time-based CV"])
    box(135, 20, 90, 70, "MLflow", ["experiments", "model registry", "artefacts"])
    box(245, 20, 105, 70, "FastAPI + UI", ["REST + WebSocket", "Streamlit dashboard", "Grafana monitoring"])
    box(370, 20, 105, 70, "Live inference", ["consumes ball events", "online features (Redis)", "-> predictions topic"])
    # orchestration note, right of gold
    d.add(Rect(415, 128, 42, 72, rx=4, ry=4, fillColor=colors.white, strokeColor=MUTED,
               strokeWidth=0.7, strokeDashArray=[2, 2]))
    for i, s in enumerate(["Airflow", "schedules", "Spark jobs,", "dbt, retrain"]):
        d.add(String(436, 186 - i * 10, s, fontName="Body-B" if i == 0 else "Body",
                     fontSize=7.4 if i == 0 else 6.4, fillColor=INK if i == 0 else MUTED,
                     textAnchor="middle"))

    def lbl(x, y, t, anchor="middle"):
        d.add(String(x, y, t, fontName="Body-I", fontSize=6.2, fillColor=MUTED, textAnchor=anchor))

    arrow(75, 305, 75, 276)
    arrow(205, 305, 110, 276)
    arrow(335, 305, 130, 276)
    arrow(160, 253, 190, 253); lbl(175, 257, "produce")
    arrow(340, 253, 370, 253); lbl(355, 257, "consume")
    arrow(230, 230, 80, 200); lbl(162, 220, "Spark bronze sink", "end")
    arrow(140, 164, 160, 164)
    arrow(280, 164, 300, 164)
    arrow(330, 128, 80, 90); lbl(210, 112, "features")
    arrow(120, 55, 135, 55)
    # MLflow -> Live inference routed under the boxes
    d.add(Line(180, 20, 180, 9, strokeColor=INK, strokeWidth=0.8))
    d.add(Line(180, 9, 422, 9, strokeColor=INK, strokeWidth=0.8))
    arrow(422, 9, 422, 20); lbl(300, 11, "load champion model")
    arrow(370, 55, 350, 55)
    arrow(467, 230, 467, 90); lbl(464, 212, "live state", "end")
    return d


# ---------------------------------------------------------------- doc template
class Doc(BaseDocTemplate):
    def __init__(self, fn):
        super().__init__(fn, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                         topMargin=20 * mm, bottomMargin=18 * mm,
                         title="CricPulse: Real-time Cricket Data Engineering Project Guide",
                         author="Project guide", subject="Data engineering learning project")
        fr = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f")
        self.addPageTemplates([PageTemplate("cover", [fr], onPage=lambda c, d: None),
                               PageTemplate("main", [fr], onPage=self._decor)])

    def _decor(self, c, d):
        c.saveState()
        c.setStrokeColor(LINE); c.setLineWidth(0.4)
        c.line(20 * mm, A4[1] - 13 * mm, A4[0] - 20 * mm, A4[1] - 13 * mm)
        c.setFont("Body", 7.5); c.setFillColor(MUTED)
        c.drawString(20 * mm, A4[1] - 11 * mm, "CricPulse · Project guide")
        c.drawRightString(A4[0] - 20 * mm, 10 * mm, f"{d.page}")
        c.restoreState()

    def afterFlowable(self, f):
        if hasattr(f, "_toc"):
            key = "h_" + "".join(ch for ch in f._toc if ch.isalnum())
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(f._toc, key, 0, 0)
            self.notify("TOCEntry", (0, f._toc, self.page, key))


from reportlab.platypus.doctemplate import NextPageTemplate

S = []
# ---------------------------------------------------------------- cover
S += [Spacer(1, 55 * mm),
      Paragraph("CricPulse", ss["title"]),
      Spacer(1, 4),
      Paragraph("A real-time cricket data platform with live win prediction", ss["subtitle"]),
      Spacer(1, 10 * mm)]
cover_t = Table([[Paragraph("<b>What this guide covers</b><br/>Architecture, free tech stack, Apache Spark usage, data model, "
                            "ML approach, repo layout, engineering standards and a 14-week build roadmap "
                            "with milestones and checklists.", ss["note"])]], colWidths=[130 * mm])
cover_t.setStyle(TableStyle([("LINEBEFORE", (0, 0), (0, -1), 3, ACCENT),
                             ("LEFTPADDING", (0, 0), (-1, -1), 10)]))
S += [cover_t, Spacer(1, 70 * mm),
      P("<font color='#6B7280'>Version 1.0 · December 2026 · Built only on free tiers, open source and trial credits</font>"),
      NextPageTemplate("main"), PageBreak()]

# ---------------------------------------------------------------- TOC
toc = TableOfContents(); toc.levelStyles = [ss["toc1"]]
S += [Paragraph("Contents", ss["h1"]), toc, PageBreak()]

W = 170 * mm

# ---------------------------------------------------------------- 1 overview
S += [H1("1. Project overview")]
S += [P("CricPulse pulls cricket data from public APIs and open archives, lands it in a lakehouse, "
        "cleans and models it, trains prediction models on historical ball-by-ball data, and then scores "
        "<b>live matches ball by ball</b>, pushing win probability and projected scores to a dashboard in "
        "near real time.")]
S += [P("The point is less the cricket and more the engineering. Every stage is a skill employers ask "
        "for: API ingestion, event streaming, lakehouse storage, SQL modelling, orchestration, data quality, "
        "ML training, model serving, CI/CD, infrastructure as code and monitoring.")]
S += [Paragraph("Goals", ss["h2"])]
S += bullets([
    "<b>Batch pipeline:</b> use Apache Spark to load 15+ years of historical ball-by-ball data into bronze, silver and gold layers.",
    "<b>Streaming pipeline:</b> ingest live ball events with under 60 s end-to-end latency (API limits set the floor).",
    "<b>ML:</b> a calibrated win-probability model and a first-innings score projector, tracked in MLflow.",
    "<b>Live inference:</b> a prediction emitted for every ball, stored, and shown on a live dashboard.",
    "<b>Production standards:</b> tests, CI/CD, IaC, data contracts, observability, documentation, runbooks.",
])
S += [Paragraph("Prediction use cases", ss["h2"])]
S += [table([
    ["Model", "Question it answers", "Type", "Difficulty"],
    ["Live win probability", "Given the match state after this ball, how likely is the batting side to win?",
     "Binary classification (calibrated)", "Start here"],
    ["First-innings score projection", "Where will this innings finish?", "Regression (+ prediction interval)", "Medium"],
    ["Next-ball outcome", "Dot / 1 / 2 / 4 / 6 / wicket probabilities", "Multiclass classification", "Medium"],
    ["Pre-match winner", "Who wins, given teams, venue, toss and form?", "Classification", "Easy, but low signal"],
    ["Player performance", "Expected runs or wickets for a player in a match", "Regression", "Stretch"],
], [42 * mm, 62 * mm, 40 * mm, 26 * mm])]
S += [callout("Build the win-probability model first. It has the clearest live value, is easy to "
              "explain, and its evaluation (calibration, Brier score) teaches proper ML practice.")]

S += [Paragraph("Success metrics (define these before you start)", ss["h2"])]
S += [table([
    ["Area", "Metric", "Target"],
    ["Freshness", "Ball happens to prediction visible", "< 60 s (API bound), < 2 s for replay feed"],
    ["Reliability", "Producer and consumer uptime during a live match", "> 99% with automatic restart"],
    ["Data quality", "dbt / quality test pass rate on silver and gold", "100% for blocking tests"],
    ["Model", "Win-probability Brier score on held-out seasons", "Beat the naive baseline by 15%+"],
    ["Engineering", "Unit test coverage on transformation code", "> 70%"],
    ["Cost", "Monthly cloud spend", "$0 (free tiers and credits only)"],
], [30 * mm, 80 * mm, 60 * mm])]
S += [PageBreak()]

# ---------------------------------------------------------------- 2 architecture
S += [H1("2. System architecture")]
S += [P("The design is a <b>Kappa-style streaming core with a medallion lakehouse</b>, with <b>Apache Spark as the "
        "single processing engine</b> for both batch and streaming. Live events and replayed historical events go "
        "through the same Kafka topics and code path, so one pipeline serves both training data and live inference. "
        "The Cricsheet archive is also backfilled straight into bronze by a PySpark batch job.")]
S += [arch_diagram(), Spacer(1, 6)]
S += [Paragraph("Data flow, step by step", ss["h2"])]
S += bullets([
    "<b>Producers</b> poll the live API (or replay Cricsheet), validate each payload with Pydantic, add metadata "
    "(ingest time, source, schema version) and publish to Kafka keyed by <font face='Mono'>match_id</font>, "
    "so each match keeps its ball order.",
    "<b>Kafka</b> is the system of record for events. Invalid payloads go to a dead-letter topic, not the floor.",
    "<b>Bronze sink:</b> a Spark Structured Streaming job writes raw events, unchanged, to Iceberg tables on "
    "object storage, partitioned by date. You can always rebuild everything from bronze.",
    "<b>Historical backfill:</b> a PySpark batch job reads thousands of Cricsheet JSON files, flattens the nested "
    "innings, overs and deliveries with <font face='Mono'>explode()</font>, and writes the same bronze tables.",
    "<b>Silver:</b> PySpark jobs dedupe (<font face='Mono'>MERGE INTO</font> on Iceberg), cast types, resolve "
    "player and team identities and conform the live and archive schemas into one delivery grain.",
    "<b>Gold:</b> dbt-spark SQL models build the star schema; Spark window functions build ML feature tables. "
    "Small serving tables are copied to Postgres for the API and dashboard.",
    "<b>Live state:</b> the Spark streaming job keeps running match state (score, wickets, balls left, required "
    "rate, recent momentum) in Redis. The inference service reads it, scores the ball and publishes to "
    "<font face='Mono'>predictions.win_prob</font>.",
    "<b>Serving:</b> FastAPI exposes REST plus a WebSocket and the dashboard subscribes. Predictions are also "
    "written to Postgres so you can evaluate them after the match.",
])
S += [Paragraph("Key design decisions", ss["h2"])]
S += [table([
    ["Decision", "Choice", "Why"],
    ["Event backbone", "Kafka API (Redpanda locally)", "Industry standard; Redpanda is one binary with a built-in schema registry and a light footprint."],
    ["Storage format", "Parquet + Apache Iceberg", "Open table format, ACID, time travel, schema evolution; readable by DuckDB, Spark and Trino."],
    ["Processing engine", "Apache Spark (PySpark) for batch and streaming", "One engine, one DataFrame API for backfills, cleaning, features and streaming; the most requested skill in data engineering jobs."],
    ["Transform layer", "PySpark for complex logic; dbt-spark for SQL marts; DuckDB only for ad-hoc queries", "Code where logic is complex, SQL where it is relational; dbt adds tests, docs and lineage."],
    ["Same code for live and replay", "Replay simulator publishes to the same topics", "Test the full live path any day, even with no matches on."],
    ["Idempotency", "Natural key: match_id + innings + over + ball + sub-ball", "API polling returns duplicates; upserts and dedupe make reprocessing safe."],
    ["Model serving", "Model loaded inside the stream consumer, version pinned from the MLflow registry", "Lowest latency, simple to run; promoting a model is a registry change."],
], [36 * mm, 50 * mm, 84 * mm])]
S += [PageBreak()]

# ---------------------------------------------------------------- 3 data sources
S += [H1("3. Data sources")]
S += [P("Free live cricket APIs are rate-limited, so the source strategy is: <b>Cricsheet for history and "
        "training</b>, <b>one live API for real matches</b>, and a <b>replay simulator</b> for development "
        "and demos.")]
S += [table([
    ["Source", "What you get", "Free tier (check current terms)", "Use for"],
    ["Cricsheet (cricsheet.org)", "Ball-by-ball JSON for many thousands of matches: Tests, ODIs, T20Is, IPL, BBL, PSL, The Hundred and more; a people register with IDs", "Completely free, open data (ODC-BY licence; credit them)",
     "Training data, backfills, replay feed"],
    ["CricketData.org (CricAPI)", "Live scores, match list, scorecards, ball-by-ball on some plans", "Roughly 100 requests per day on the free plan", "Live match ingestion (poll carefully)"],
    ["Cricbuzz / other APIs on RapidAPI", "Live scores, commentary, scorecards", "Small free monthly quota; unofficial wrappers can break", "Backup live source, learning API auth"],
    ["SportMonks Cricket", "Fixtures, live scores, ball-by-ball", "Free plan covers a few leagues only", "Clean, documented API to compare against"],
    ["Open-Meteo", "Historical and forecast weather by lat/long", "Free, no key needed for non-commercial use", "Enrichment: weather features per venue"],
], [32 * mm, 52 * mm, 44 * mm, 42 * mm])]
S += [callout("Read every API's terms of service. Respect rate limits, cache responses, never scrape "
              "sites that forbid it, and keep keys out of git. Free tiers change often, so check the current "
              "quota before you design the polling interval.", "warn")]
S += [Paragraph("Stretching a 100-request daily budget", ss["h2"])]
S += bullets([
    "Call the cheap 'current matches' endpoint once every few minutes to find live matches, then poll only "
    "those matches.",
    "Adaptive polling: poll faster during the death overs and slower during breaks, rain delays and innings "
    "changes.",
    "Use a token-bucket rate limiter in the producer and expose its state as a Prometheus metric.",
    "Use ETag/If-Modified-Since where supported, and hash payloads so unchanged responses are skipped.",
    "Pick one match per day to follow live. Use the replay simulator for everything else.",
])
S += [Paragraph("The replay simulator (build this early)", ss["h2"])]
S += [P("A small Python service reads a Cricsheet match file and publishes each delivery to "
        "<font face='Mono'>raw.deliveries</font> with realistic timing (for example 30 s per ball, or 10x "
        "speed). It emits events in the same schema as your live adapter. You then get unlimited, "
        "deterministic live traffic for development, load tests, demos and integration tests.")]
S += [code("""
python -m cricpulse.replay --match-file data/cricsheet/ipl/1426312.json \\
       --speed 10 --topic raw.deliveries --inject-duplicates 0.02 --inject-late 0.01
""")]
S += [P("The duplicate and late-event options are deliberate. They let you prove that dedupe, "
        "watermarking and idempotent writes actually work.")]
S += [PageBreak()]

# ---------------------------------------------------------------- 4 tech stack
S += [H1("4. Tech stack (all free)")]
S += [P("Everything runs locally in Docker Compose first. Move to the cloud only once the local version "
        "works end to end, so you never spend credits on debugging.")]
stack = [
    ["Layer", "Primary choice", "Alternatives / stretch", "What you learn"],
    ["Language and tooling", "Python 3.12, uv, ruff, mypy, pytest, pre-commit", "Poetry", "Modern Python project hygiene"],
    ["Containers", "Docker + Docker Compose", "Podman; k3d/kind for Kubernetes later", "Reproducible environments"],
    ["Event streaming", "Redpanda (Kafka API) in Docker", "Apache Kafka (KRaft mode); Confluent Cloud trial credits", "Topics, partitions, consumer groups, offsets"],
    ["Schemas", "JSON Schema or Avro + Redpanda Schema Registry", "Protobuf", "Data contracts, schema evolution"],
    ["Batch processing", "Apache Spark 4.x (PySpark), run in Docker", "Databricks Free Edition; Polars for small jobs", "DataFrames, partitions, shuffles, joins, Spark UI"],
    ["Stream processing", "Spark Structured Streaming (same Spark install)", "Quix Streams (lighter); Apache Flink / PyFlink (stretch)", "Windows, watermarks, stateful ops, exactly-once"],
    ["Object storage", "MinIO (S3-compatible) locally", "Cloudflare R2 (10 GB free), Azure Blob / GCS on credits", "Lake layout, partitioning"],
    ["Table format", "Apache Iceberg (Spark runtime + REST catalog)", "Delta Lake (natural fit on Databricks)", "ACID on a lake, MERGE, time travel"],
    ["Query engine", "Spark SQL for heavy work; DuckDB for ad-hoc", "Trino", "Distributed vs single-node SQL"],
    ["Transformation", "dbt-core + dbt-spark (Spark Thrift Server)", "dbt-databricks; dbt-duckdb; SQLMesh", "Modular SQL, tests, docs, lineage"],
    ["Serving database", "PostgreSQL 16 (Docker)", "Neon or Supabase free tier", "OLTP vs OLAP, indexing"],
    ["Online state / cache", "Redis (Docker)", "Valkey; Redis Cloud free 30 MB", "Low-latency feature lookup"],
    ["Orchestration", "Apache Airflow 3 (Docker)", "Dagster; Prefect", "DAGs, scheduling, backfills, sensors"],
    ["Data quality", "dbt tests + Soda Core or Great Expectations; Pydantic at ingest", "Pandera", "Contracts, quarantine, alerting"],
    ["ML", "pandas/Polars, scikit-learn, XGBoost/LightGBM, Optuna", "PyTorch for sequence models (stretch)", "Feature engineering, validation, tuning"],
    ["ML lifecycle", "MLflow (tracking + registry)", "Weights & Biases free tier", "Experiment tracking, model versioning"],
    ["Feature store (optional)", "Feast with Redis online + Parquet offline", "Hand-rolled feature tables", "Train/serve consistency"],
    ["Model and API serving", "FastAPI + Uvicorn", "BentoML", "REST, WebSocket, async Python"],
    ["Dashboard", "Streamlit (Community Cloud free hosting)", "Grafana; Next.js frontend", "Real-time UX"],
    ["Monitoring", "Prometheus + Grafana; Evidently for model drift", "Grafana Cloud free tier", "SLIs, consumer lag, drift"],
    ["CI/CD", "GitHub Actions", "Azure Pipelines", "Automated test, build and deploy"],
    ["Infrastructure as code", "Terraform", "OpenTofu; Pulumi", "Repeatable cloud infrastructure"],
    ["Secrets", "pydantic-settings + .env locally; GitHub/cloud secret store", "Azure Key Vault, Doppler free", "Secret hygiene"],
]
S += [table(stack, [30 * mm, 48 * mm, 50 * mm, 42 * mm])]
S += [Paragraph("Where to host it for free", ss["h2"])]
S += [table([
    ["Option", "What you get", "Good for"],
    ["Your laptop + Docker", "Everything, at no cost. Needs about 16 GB RAM; Spark alone wants 4-6 GB. Use Compose profiles.", "Phases 0 to 8"],
    ["Oracle Cloud Always Free", "Arm VMs with up to 4 OCPUs and 24 GB RAM in total, free with no time limit", "Running the stack 24/7 for live matches"],
    ["Azure free account", "Time-limited starter credit plus 12 months of some free services", "Learning managed services (Event Hubs has a Kafka endpoint)"],
    ["Google Cloud free trial", "Time-limited starter credit plus always-free BigQuery and Cloud Run quotas", "BigQuery as a warehouse, Cloud Run for the API"],
    ["Databricks Free Edition", "Free serverless notebooks, Spark, Delta, Unity Catalog", "Practising Spark on a managed platform; comparing with your own setup"],
    ["GitHub", "Actions minutes, Codespaces hours, container registry (GHCR)", "CI/CD, images, development environment"],
    ["Streamlit Community Cloud", "Free hosting for public Streamlit apps", "Public demo dashboard"],
], [42 * mm, 80 * mm, 48 * mm])]
S += [callout("Set a billing alert at $1 on every cloud account the day you create it, and use "
              "<font face='Mono'>terraform destroy</font> at the end of each session while on trial credit.", "warn")]
S += [PageBreak()]


# ---------------------------------------------------------------- 5 spark
S += [H1("5. Apache Spark in CricPulse")]
S += [P("Spark is the processing engine for every heavy step. The cricket data is modest (a few million "
        "deliveries), so the goal is not raw scale. The goal is to learn how Spark works and to write jobs "
        "that would still work at 100 times the volume. The load test in Phase 8 proves that.")]
S += [Paragraph("Where Spark runs", ss["h2"])]
S += [table([
    ["Job", "Mode", "Input to output", "Key techniques"],
    ["cricsheet_to_bronze", "Batch", "Cricsheet JSON files to bronze.deliveries_raw (Iceberg)",
     "Explicit schema, explode() on nested innings/overs/deliveries, input_file_name(), partitionBy"],
    ["bronze_sink", "Streaming", "Kafka raw.deliveries to bronze (Iceberg)",
     "readStream from Kafka, from_json with the contract schema, checkpointing, trigger(processingTime)"],
    ["bronze_to_silver", "Batch (incremental)", "Bronze to silver.deliveries, silver.matches",
     "Dedupe on event_id, MERGE INTO, type casting, broadcast join to the people register"],
    ["dim_player_scd2", "Batch", "Silver to dim_player (SCD Type 2)", "MERGE with effective_from / effective_to, surrogate keys"],
    ["gold marts (dbt-spark)", "Batch", "Silver to fact_delivery and dimensions", "dbt models compiled to Spark SQL, dbt tests"],
    ["feature_tables", "Batch", "Gold to feat_ball_state, train_win_prob",
     "Window functions (rolling last 6/12/30 balls), point-in-time joins, Elo per match"],
    ["match_state", "Streaming", "Kafka to Redis and the state.match topic",
     "Stateful processing per match_id (transformWithState / applyInPandasWithState), watermarks for late balls"],
    ["compaction", "Batch (nightly)", "Iceberg maintenance", "rewrite_data_files, expire_snapshots: fixes the small-files problem streaming creates"],
], [30 * mm, 22 * mm, 50 * mm, 68 * mm])]
S += [Paragraph("Batch example: flattening Cricsheet", ss["h2"])]
S += [code("""
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("cricsheet_to_bronze").getOrCreate()  # Iceberg + S3A set in spark-defaults.conf

raw = (spark.read.option("multiLine", True).schema(CRICSHEET_SCHEMA)       # never infer the schema in production
            .json("s3a://lake/landing/cricsheet/*.json")
            .withColumn("match_id", F.regexp_extract(F.input_file_name(), r"(\\d+)\\.json$", 1)))

deliveries = (raw
    .select("match_id", "info", F.posexplode("innings").alias("inn_idx", "inn"))
    .select("*", F.explode("inn.overs").alias("ov"))
    .select("*", F.posexplode("ov.deliveries").alias("ball_idx", "d"))
    .select("match_id", (F.col("inn_idx") + 1).alias("innings"), F.col("ov.over").alias("over"),
            (F.col("ball_idx") + 1).alias("ball"), "d.batter", "d.bowler",
            F.col("d.runs.batter").alias("runs_batter"), F.col("d.runs.extras").alias("runs_extras"),
            F.col("info.dates")[0].cast("date").alias("match_date")))

deliveries.writeTo("lake.bronze.deliveries_raw").partitionedBy(F.years("match_date")).createOrReplace()
""")]
S += [Paragraph("Streaming example: Kafka to bronze", ss["h2"])]
S += [code("""
events = (spark.readStream.format("kafka")
    .option("kafka.bootstrap.servers", "redpanda:9092").option("subscribe", "raw.deliveries")
    .option("startingOffsets", "earliest").load()
    .select(F.from_json(F.col("value").cast("string"), DELIVERY_SCHEMA_V1).alias("e"), "timestamp")
    .select("e.*", F.col("timestamp").alias("kafka_ts"))
    .withWatermark("event_time", "10 minutes")
    .dropDuplicatesWithinWatermark(["event_id"]))        # Spark 3.5+: dedupe bounded by the watermark

(events.writeStream.format("iceberg").outputMode("append")
    .option("checkpointLocation", "s3a://lake/checkpoints/bronze_sink")   # this gives you exactly-once
    .trigger(processingTime="10 seconds").toTable("lake.bronze.deliveries_stream"))
""")]
S += [Paragraph("Running Spark locally", ss["h2"])]
S += bullets([
    "Run Spark in Docker using the official <font face='Mono'>apache/spark</font> image (one master and one "
    "worker is enough) with an Iceberg REST catalog container and MinIO. Do not install PySpark natively on "
    "Windows: Hadoop and winutils problems will waste days. WSL2 is the fallback.",
    "Pin compatible versions in one place: Spark, Scala build, Iceberg runtime jar, hadoop-aws and Java 17. A version "
    "mismatch is the most common cause of Spark start-up failures.",
    "Cap resources in <font face='Mono'>spark-defaults.conf</font> (for example 2 GB driver, 2 GB executor, "
    "<font face='Mono'>spark.sql.shuffle.partitions=8</font>). The default of 200 shuffle partitions is far too high "
    "for laptop-sized data.",
    "Write unit tests with a local SparkSession fixture (<font face='Mono'>local[2]</font>) and tiny DataFrames. "
    "Compare outputs with <font face='Mono'>pyspark.testing.assertDataFrameEqual</font>.",
    "Keep jobs as plain Python modules run with <font face='Mono'>spark-submit</font>. Use notebooks for "
    "exploration only.",
])
S += [Paragraph("Spark concepts to master (and the exercise that teaches each)", ss["h2"])]
S += [table([
    ["Concept", "Exercise in this project"],
    ["Lazy evaluation, DAG, stages, tasks", "Run cricsheet_to_bronze and walk through the Spark UI: find each stage and explain why it exists"],
    ["Narrow vs wide transformations, shuffles", "Compare the plan for a filter against a groupBy on match_id; count the Exchange nodes in explain()"],
    ["Partitioning and file layout", "Write bronze partitioned by year vs unpartitioned and time a one-season query; then fix small files with compaction"],
    ["Join strategies", "Join deliveries to the people register with and without broadcast(); compare the plans and run times"],
    ["Data skew and salting", "Group by venue (a few venues dominate); spot the slow task in the UI; fix it with salting and with AQE skew join"],
    ["Adaptive Query Execution (AQE)", "Toggle spark.sql.adaptive.enabled and see partitions coalesce at runtime"],
    ["Caching and persistence", "Cache silver deliveries while building several feature tables; measure the gain, then unpersist"],
    ["Window functions", "Rolling runs and wickets over the last 6/12/30 balls per innings for the feature tables"],
    ["UDFs vs built-ins vs pandas UDFs", "Write the Elo update as a Python UDF, then as a pandas UDF, then with built-ins; benchmark all three"],
    ["Structured Streaming internals", "Kill the streaming job mid-replay, restart it, and prove that the checkpoint gives no gaps and no duplicates"],
    ["Watermarks and late data", "Use the replay simulator's --inject-late flag; watch what is kept and what is dropped"],
    ["Stateful streaming", "Keep per-match state with transformWithState; set a state timeout so finished matches are cleaned up"],
    ["Scaling", "Multiply the dataset 100x with a generator job and rerun everything; record what broke and how you fixed it"],
], [55 * mm, 115 * mm])]
S += [callout("Save each Spark UI screenshot and explain() plan you investigate in docs/spark-notes.md. "
              "Being able to read a physical plan and explain a skew fix is one of the most useful things you "
              "can show in a data engineering interview.")]
S += [PageBreak()]

# ---------------------------------------------------------------- 6 data model
S += [H1("6. Data model")]
S += [Paragraph("Kafka topics", ss["h2"])]
S += [table([
    ["Topic", "Key", "Contents", "Retention"],
    ["raw.deliveries", "match_id", "One event per ball as received (live or replay)", "7 days"],
    ["raw.scorecards", "match_id", "Periodic full scorecard snapshots (for reconciliation)", "7 days"],
    ["raw.match_events", "match_id", "Toss, innings break, rain delay, result", "30 days"],
    ["dlq.ingest", "source", "Payloads that failed validation, with error reason", "30 days"],
    ["state.match", "match_id", "Compacted topic: latest match state", "compacted"],
    ["predictions.win_prob", "match_id", "Model output per ball, with model version", "30 days"],
], [36 * mm, 22 * mm, 82 * mm, 30 * mm])]
S += [Paragraph("Canonical delivery event (data contract v1)", ss["h2"])]
S += [code("""
{
  "event_id": "1426312-1-15-4-0",        // match-innings-over-ball-subball, idempotency key
  "schema_version": 1,
  "source": "cricsheet_replay",           // or cricketdata_api
  "match_id": "1426312",
  "innings": 1,  "over": 15,  "ball": 4,  "sub_ball": 0,   // sub_ball > 0 for extras re-bowled
  "batting_team": "Team A",  "bowling_team": "Team B",
  "batter_id": "a1b2c3d4", "non_striker_id": "e5f6a7b8", "bowler_id": "c9d0e1f2",
  "runs_batter": 4, "runs_extras": 0, "extras_type": null,
  "wicket": null,                          // {"kind": "caught", "player_out_id": "...", "fielder_ids": [...]}
  "event_time": "2026-04-12T15:42:10Z",    // when it happened (event time)
  "ingest_time": "2026-04-12T15:42:31Z"    // when we saw it (processing time)
}
""")]
S += [Paragraph("Lakehouse layers", ss["h2"])]
S += [table([
    ["Layer", "Example tables", "Rules"],
    ["Bronze", "bronze.deliveries_raw, bronze.cricsheet_files, bronze.api_responses",
     "Append-only, original payload kept as JSON, partitioned by ingest date, never edited"],
    ["Silver", "silver.deliveries, silver.matches, silver.players, silver.venues",
     "Deduped on event_id, typed, conformed IDs (Cricsheet people register), SCD2 for player teams"],
    ["Gold: analytics", "fact_delivery, fact_innings, dim_player, dim_team, dim_venue, dim_match, dim_date",
     "Star schema, surrogate keys, documented in dbt"],
    ["Gold: ML", "feat_ball_state, feat_team_form, feat_venue_profile, feat_player_form, train_win_prob",
     "Point-in-time correct; no feature may use data from after the ball"],
], [28 * mm, 70 * mm, 72 * mm])]
S += [Paragraph("Core fact table: fact_delivery (grain = one legal or illegal delivery)", ss["h3"])]
S += [P("Columns: delivery_sk, match_sk, innings_no, over_no, ball_no, batter_sk, bowler_sk, venue_sk, "
        "runs_batter, runs_extras, is_wicket, is_boundary, is_dot, cum_runs, cum_wickets, balls_remaining, "
        "target, required_run_rate, current_run_rate, phase (powerplay / middle / death).")]
S += [PageBreak()]

# ---------------------------------------------------------------- 6 ML
S += [H1("7. Machine learning approach")]
S += [Paragraph("Win-probability features (computed per ball)", ss["h2"])]
S += [table([
    ["Group", "Features"],
    ["Match state", "runs scored, wickets lost, balls remaining, target, runs required, current and required run rate, innings number"],
    ["Momentum", "runs and wickets in the last 6, 12 and 30 balls; balls since last boundary; dot-ball percentage"],
    ["Resources", "wickets in hand weighted by remaining batters' career strike rates; overs left for the top bowlers"],
    ["Context", "format, competition, venue average first-innings score, venue chasing win rate, toss winner and decision, day/night"],
    ["Strength", "team Elo rating before the match; rolling team form over the last 10 matches"],
    ["Weather (optional)", "temperature, humidity, dew point (dew affects chasing at night)"],
], [32 * mm, 138 * mm])]
S += [Paragraph("Doing it properly", ss["h2"])]
S += bullets([
    "<b>Split by time, never randomly.</b> Train on earlier seasons and validate and test on later ones. Balls from "
    "the same match must never sit on both sides of a split, or you leak the result.",
    "<b>Baselines first:</b> (1) a lookup table on runs needed and balls left; (2) logistic regression. "
    "XGBoost has to beat both to justify itself.",
    "<b>Metrics:</b> log loss and Brier score (main), calibration curve, ROC AUC (secondary). A win-probability "
    "number has to be calibrated: '70%' should come true about 70% of the time.",
    "<b>Calibration:</b> isotonic or Platt scaling on a held-out calibration fold.",
    "<b>Explainability:</b> SHAP values per prediction, so the dashboard can show why the probability moved.",
    "<b>Tracking:</b> log params, metrics, data version (git SHA + snapshot ID) and artefacts to MLflow. Promote "
    "models through registry aliases such as <font face='Mono'>@challenger</font> and "
    "<font face='Mono'>@champion</font>.",
    "<b>Train and serve consistency:</b> the training set is built in Spark with window functions over "
    "<font face='Mono'>fact_delivery</font>; live features are computed from the Spark streaming state. Feature "
    "definitions live in one module, and an equivalence test replays a match through both paths and asserts identical "
    "feature values.",
])
S += [Paragraph("Live inference loop", ss["h2"])]
S += [code("""
for event in consumer:                         # raw.deliveries, consumer group "inference"
    state = state_store.update(event)          # Redis, idempotent on event_id
    if state.is_duplicate: continue
    x = build_features(state)                  # SAME function used for training
    p = model.predict_proba(x)[1]
    producer.send("predictions.win_prob", key=event.match_id,
                  value={"event_id": event.event_id, "win_prob": p,
                         "model_version": model.version, "latency_ms": ...})
    metrics.inference_latency.observe(...)
""")]
S += [Paragraph("Model monitoring after go-live", ss["h2"])]
S += bullets([
    "After each match, join predictions with the result and track rolling Brier score per model version.",
    "Evidently reports for feature drift (for example new venues, rule changes such as the Impact Player).",
    "Retraining DAG in Airflow, weekly or triggered by a drift threshold, registers a challenger. Promote it only "
    "if it beats the champion on the latest held-out matches.",
    "Shadow deployment: run the challenger in parallel, log its predictions, and do not show them in the UI.",
])
S += [PageBreak()]

# ---------------------------------------------------------------- 7 repo + standards
S += [H1("8. Repository layout and engineering standards")]
S += [P("Use one monorepo with clear module boundaries. Each service gets its own Dockerfile and shares a "
        "common Python package for schemas and feature code.")]
S += [code("""
cricpulse/
├── README.md                 # what, why, architecture diagram, quickstart (make up)
├── Makefile                  # make up / down / test / lint / replay / seed
├── docker-compose.yml        # redpanda, minio, spark, iceberg-rest, postgres, redis, airflow, mlflow
├── pyproject.toml            # uv-managed; ruff, mypy, pytest config
├── .pre-commit-config.yaml
├── .github/workflows/        # ci.yml (lint, type, test), cd.yml (build + push images)
├── docs/
│   ├── adr/                  # architecture decision records: 0001-use-redpanda.md ...
│   ├── runbooks/             # what to do when consumer lag spikes, API quota is exhausted ...
│   └── data-contracts/       # JSON schemas for every topic
├── src/cricpulse/
│   ├── common/               # settings, logging, schemas (pydantic), kafka helpers
│   ├── ingestion/            # live_api_producer.py, replay.py
│   ├── batch/                # Spark batch: cricsheet_to_bronze, bronze_to_silver, feature_tables
│   ├── streaming/            # Spark Structured Streaming: bronze_sink.py, match_state.py
│   ├── features/             # build_features.py  <- shared by training and serving
│   ├── ml/                   # train.py, evaluate.py, calibrate.py, register.py
│   └── serving/              # inference_consumer.py, api.py (FastAPI)
├── spark/                    # Dockerfile, spark-defaults.conf (Iceberg catalog, MinIO S3A settings)
├── dbt/                      # models/staging, models/intermediate, models/marts, tests, macros
├── airflow/dags/             # cricsheet_backfill, dbt_build, retrain_model, data_quality
├── dashboard/                # streamlit app
├── infra/terraform/          # modules: storage, vm, network; envs: dev, prod
├── monitoring/               # prometheus.yml, grafana dashboards as JSON
└── tests/                    # unit/, integration/ (testcontainers), e2e/ (replay a full match)
""")]
S += [Paragraph("Standards checklist", ss["h2"])]
S += [table([
    ["Area", "Practice"],
    ["Git", "Trunk-based with short feature branches, conventional commits, PRs even when working solo, branch protection on main"],
    ["Code quality", "ruff (lint + format), mypy in strict mode for src/, pre-commit hooks, no notebooks in src/ (notebooks/ folder for exploration only)"],
    ["Testing", "Unit tests for parsers and feature code; integration tests with testcontainers (Kafka, Postgres); dbt tests; an end-to-end test that replays a known match and checks the final score and predictions"],
    ["Config and secrets", "12-factor: all config from environment variables through pydantic-settings; .env.example committed, .env ignored; gitleaks in CI"],
    ["Logging", "Structured JSON logs (structlog) with match_id, event_id, trace_id; no print()"],
    ["Reliability", "Retries with exponential backoff and jitter (tenacity), circuit breaker on the API, DLQ for bad records, graceful shutdown that commits offsets"],
    ["Idempotency", "Deterministic event_id, upserts (MERGE) into silver, safe to re-run any DAG for any date"],
    ["Data quality", "Not-null, unique and accepted-values tests; row-count and freshness checks; quarantine failures instead of dropping them"],
    ["Documentation", "README with diagram and quickstart, ADRs for every big decision, dbt docs site, runbooks, OpenAPI docs from FastAPI"],
    ["Security", "Least-privilege service accounts, no public buckets, image scanning (Trivy) in CI, dependabot"],
    ["Observability", "Golden signals per service; consumer lag; data freshness; model latency and Brier score; alerts go to email or Discord"],
], [30 * mm, 140 * mm])]
S += [PageBreak()]

# ---------------------------------------------------------------- 8 roadmap
S += [H1("9. Build roadmap (about 14 weeks part-time)")]
S += [P("Each phase ends with something that runs and a short write-up. Treat the 'Done when' column as "
        "your definition of done. Do not start the next phase until it is true.")]
phases = [
    ["Phase", "Weeks", "Build", "Concepts learned", "Done when"],
    ["0. Foundations", "1", "Repo, uv, ruff, mypy, pre-commit, Makefile, CI skeleton, Docker Compose with Postgres + MinIO",
     "Project hygiene, containers, CI", "make up and make test pass in CI on a PR"],
    ["1. Spark batch ingestion", "2-3", "Spark + Iceberg + MinIO in Docker; PySpark job flattens Cricsheet JSON into bronze; people register",
     "Spark basics, nested JSON, explode, partitioning, idempotent writes", "All matches in bronze; re-running creates no duplicates; you can read the job in the Spark UI"],
    ["2. Silver + gold with Spark and dbt", "4", "PySpark silver jobs (MERGE INTO, SCD2 dim_player); dbt-spark gold star schema; dbt tests",
     "Joins, window functions, shuffles, MERGE, dimensional modelling", "dbt build is green; you can answer 10 analytics questions in Spark SQL"],
    ["3. Orchestration", "5", "Airflow DAGs: SparkSubmitOperator for Spark jobs, daily incremental load, dbt build, quality checks, alerts",
     "DAGs, retries, backfills, sensors, SLAs", "Backfill a month with one command; a failure sends an alert"],
    ["4. Streaming ingestion", "6-7", "Redpanda, schema registry, replay simulator, live API producer, DLQ, bronze sink",
     "Partitions, keys, offsets, delivery guarantees", "Replay a match at 10x and it lands in bronze exactly once"],
    ["5. Stream processing", "8", "Stateful match-state job (Spark Structured Streaming), watermarks, Redis state",
     "Event vs processing time, windows, late data", "Live state matches the final scorecard for 5 replayed matches"],
    ["6. ML training", "9-10", "Spark feature tables, baselines, XGBoost, calibration, SHAP, MLflow registry",
     "Leakage, time-based CV, calibration", "Champion model beats the baselines on held-out seasons"],
    ["7. Live inference + UI", "11", "Inference consumer, predictions topic, FastAPI WebSocket, Streamlit win-probability chart",
     "Online serving, train/serve consistency", "Dashboard updates ball by ball during a replay"],
    ["8. Observability + Spark tuning", "12", "Prometheus metrics, Grafana dashboards, Evidently drift report, alert rules; Spark scale-up load test",
     "SLIs/SLOs, monitoring ML", "Dashboard shows lag, freshness, latency and model quality"],
    ["9. Cloud + IaC", "13", "Terraform to an Oracle Always Free VM (or Azure/GCP credits), CD pipeline, secrets",
     "IaC, CD, cloud networking", "terraform apply from scratch to a working system; a real live match is tracked"],
    ["10. Polish + portfolio", "14", "README, architecture diagram, demo video, blog post, cost and lessons write-up",
     "Communicating engineering work", "A stranger can run it from the README in 15 minutes"],
]
S += [table(phases, [24 * mm, 15 * mm, 50 * mm, 38 * mm, 43 * mm])]
S += [callout("Keep a learning log (docs/journal.md). One paragraph per session on what you built, "
              "what broke and what you learned. It is useful for interviews and for the blog post at the end.")]
S += [PageBreak()]

# ---------------------------------------------------------------- 9 concepts
S += [H1("10. Concepts you will master")]
S += [table([
    ["Concept", "Where it shows up in CricPulse"],
    ["Delivery semantics (at-most / at-least / exactly-once)", "Producer acks and idempotence, consumer offset commits, idempotent sinks"],
    ["Event time vs processing time, watermarks", "A ball's event_time vs ingest_time; late corrections from the API"],
    ["Stateful stream processing", "Running match state per match_id"],
    ["Partitioning and ordering", "Keying by match_id keeps balls in order within a partition"],
    ["Medallion architecture", "Bronze, silver and gold layers on the lake"],
    ["Dimensional modelling, SCD Type 2", "dim_player when a player changes franchise"],
    ["Idempotency and backfills", "Re-running any Airflow DAG for any date gives the same result"],
    ["Data contracts and schema evolution", "Schema registry compatibility rules; adding a field to v2 without breaking consumers"],
    ["Data quality and observability", "dbt tests, freshness SLAs, DLQ, quarantine tables"],
    ["Data leakage, point-in-time correctness", "Features may only use data known before the ball"],
    ["Probability calibration", "Win probability must mean what it says"],
    ["Train/serve skew", "One shared feature module with an equivalence test"],
    ["MLOps: registry, shadow deploy, drift", "MLflow aliases, challenger vs champion, Evidently"],
    ["Infrastructure as code, CI/CD", "Terraform environments, GitHub Actions pipelines"],
    ["Backpressure and rate limiting", "API token bucket; consumer lag under replay load tests"],
    ["Distributed processing (Spark)", "Partitions, shuffles, broadcast joins, skew and AQE in the batch and streaming jobs (see chapter 5)"],
], [62 * mm, 108 * mm])]

# ---------------------------------------------------------------- 10 extras
S += [Paragraph("Extensions once the core works", ss["h2"])]
S += bullets([
    "<b>LLM match narrator:</b> generate a short 'why the win probability swung' note from SHAP values and recent "
    "balls, using a free LLM tier. Covers prompt design and guardrails.",
    "<b>Fantasy team optimiser:</b> predicted player points plus linear programming (PuLP) under budget and role limits.",
    "<b>Player embeddings:</b> learn batter and bowler vectors from matchups and look up similar players.",
    "<b>Ball-sequence model:</b> an LSTM or Transformer over ball sequences, compared against XGBoost.",
    "<b>Change data capture:</b> Debezium from Postgres (for example manual corrections) into Kafka.",
    "<b>Lakehouse query layer:</b> Trino over Iceberg, plus a semantic layer (dbt MetricFlow or Cube).",
    "<b>Kubernetes:</b> move Compose to k3s with Helm charts, and run Kafka with the Strimzi operator.",
    "<b>Data catalog and lineage:</b> OpenLineage from Airflow and dbt into Marquez or DataHub.",
    "<b>Load testing:</b> replay 50 matches at once at 100x and find the bottleneck.",
])
S += [PageBreak()]

# ---------------------------------------------------------------- 11 week 1 + resources
S += [H1("11. Getting started: your first week")]
S += [code("""
# 1. Scaffold
mkdir cricpulse && cd cricpulse && git init
uv init --package --python 3.12
uv add pydantic pydantic-settings httpx tenacity structlog confluent-kafka pyspark duckdb
uv add --dev ruff mypy pytest pytest-cov pre-commit testcontainers

# 2. Local infrastructure (docker-compose.yml): redpanda, redpanda-console, minio, postgres,
#    spark (apache/spark image) + iceberg-rest catalog
docker compose up -d

# 3. First data
curl -LO https://cricsheet.org/downloads/t20s_json.zip    # check the downloads page for current file names
docker compose exec spark spark-submit /app/src/cricpulse/batch/cricsheet_to_bronze.py --input /data/t20s_json

# 4. Quality gate
pre-commit install && make lint test
""")]
S += [Paragraph("Week-1 checklist", ss["h3"])]
S += bullets([
    "Repository created with README, LICENSE, .gitignore, .env.example",
    "CI runs ruff, mypy and pytest on every PR",
    "docker compose up starts Redpanda, MinIO and Postgres with health checks",
    "First ADR written: why Redpanda + Spark + Iceberg + dbt",
    "spark-submit of a hello-world job writes an Iceberg table to MinIO, and you can open the Spark UI on port 4040",
    "Sign up for a live API key and store it only in .env and GitHub secrets",
    "Cloud billing alerts set on any account you created",
])
S += [Paragraph("Learning resources (free)", ss["h2"])]
S += [table([
    ["Topic", "Resource"],
    ["Data engineering end to end", "DataTalksClub Data Engineering Zoomcamp (free, GitHub)"],
    ["Kafka", "Confluent Developer courses (free); Redpanda University"],
    ["Spark", "<i>Learning Spark</i>, 2nd ed. (free e-book from Databricks); official Spark SQL and Structured Streaming guides; Databricks Free Edition tutorials"],
    ["dbt", "dbt Learn: 'dbt Fundamentals' (free)"],
    ["Airflow", "Astronomer Academy (free courses)"],
    ["Data modelling", "Kimball, <i>The Data Warehouse Toolkit</i> (chapters 1-3 are enough to start)"],
    ["System design", "Kleppmann, <i>Designing Data-Intensive Applications</i>"],
    ["MLOps", "DataTalksClub MLOps Zoomcamp; MLflow documentation"],
    ["Cricket analytics", "Cricsheet data docs; public write-ups on win-probability models (WASP, WinViz)"],
], [45 * mm, 125 * mm])]
S += [Paragraph("Risks and mitigations", ss["h2"])]
S += [table([
    ["Risk", "Mitigation"],
    ["Free API quota is too small for ball-by-ball polling", "Adaptive polling, follow one match, replay simulator for everything else"],
    ["Unofficial API changes or disappears", "Adapter pattern: each source maps to the canonical contract, so sources can be swapped"],
    ["Laptop runs out of RAM with the full stack", "Compose profiles (core / spark / ml / monitoring); cap Spark memory in spark-defaults.conf; run heavy Spark work on Databricks Free Edition or the Oracle VM"],
    ["Trial credits expire mid-project", "Local-first; Oracle Always Free for always-on; Terraform makes moving cheap"],
    ["PySpark on native Windows (winutils, Hadoop paths, Java)", "Run Spark only in Docker or WSL2, never natively on Windows; pin Java 17 and matching Iceberg runtime jar versions"],
    ["Scope creep", "Finish phases 0-7 before any extension; keep the 'Done when' discipline"],
], [62 * mm, 108 * mm])]

out = sys.argv[1]
doc = Doc(out)
doc.multiBuild(S)
print("wrote", out)
