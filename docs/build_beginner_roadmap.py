"""Generates CricPulse_Beginner_Roadmap.pdf: the step-by-step companion to the project guide."""
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.fonts import addMapping
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, KeepTogether, Preformatted)
from reportlab.platypus.doctemplate import NextPageTemplate
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.graphics.shapes import Drawing, Rect, String, Polygon

F = "C:/Windows/Fonts/"
pdfmetrics.registerFont(TTFont("Body", F + "arial.ttf"))
pdfmetrics.registerFont(TTFont("Body-B", F + "arialbd.ttf"))
pdfmetrics.registerFont(TTFont("Body-I", F + "ariali.ttf"))
pdfmetrics.registerFont(TTFont("Body-BI", F + "arialbi.ttf"))
pdfmetrics.registerFont(TTFont("Mono", F + "consola.ttf"))
addMapping("Body", 0, 0, "Body"); addMapping("Body", 1, 0, "Body-B")
addMapping("Body", 0, 1, "Body-I"); addMapping("Body", 1, 1, "Body-BI")

INK = colors.HexColor("#1F2937"); MUTED = colors.HexColor("#6B7280")
ACCENT = colors.HexColor("#0F766E"); ACCENT_LT = colors.HexColor("#E6F4F1")
LINE = colors.HexColor("#D1D5DB"); WARN_BG = colors.HexColor("#FEF6E7"); WARN = colors.HexColor("#B45309")
DONE_BG = colors.HexColor("#EEF2FF"); DONE = colors.HexColor("#4338CA")

ss = {
    "title": ParagraphStyle("title", fontName="Body-B", fontSize=28, leading=34, textColor=INK),
    "subtitle": ParagraphStyle("subtitle", fontName="Body", fontSize=13.5, leading=19, textColor=MUTED),
    "h1": ParagraphStyle("h1", fontName="Body-B", fontSize=19, leading=24, textColor=ACCENT, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="Body-B", fontSize=12.5, leading=16, textColor=INK, spaceBefore=10, spaceAfter=4),
    "kicker": ParagraphStyle("kicker", fontName="Body-B", fontSize=8.5, leading=11, textColor=MUTED, spaceAfter=2),
    "body": ParagraphStyle("body", fontName="Body", fontSize=10, leading=14.5, textColor=INK, spaceAfter=6),
    "bullet": ParagraphStyle("bullet", fontName="Body", fontSize=10, leading=14.2, textColor=INK,
                             leftIndent=16, bulletIndent=3, spaceAfter=3),
    "cell": ParagraphStyle("cell", fontName="Body", fontSize=8.8, leading=11.8, textColor=INK),
    "cellh": ParagraphStyle("cellh", fontName="Body-B", fontSize=8.8, leading=11.8, textColor=colors.white),
    "code": ParagraphStyle("code", fontName="Mono", fontSize=8.3, leading=10.8, textColor=INK),
    "note": ParagraphStyle("note", fontName="Body", fontSize=9.5, leading=13.5, textColor=INK),
    "toc1": ParagraphStyle("toc1", fontName="Body", fontSize=10.5, leading=16.5, textColor=INK),
}
W = 170 * mm


def P(t, s="body"): return Paragraph(t, ss[s])
def H1(t):
    p = Paragraph(t, ss["h1"]); p._toc = t; return p
def H2(t): return Paragraph(t, ss["h2"])
def M(t): return f"<font face='Mono'>{t}</font>"


def bullets(items, numbered=False):
    return [Paragraph(t, ss["bullet"], bulletText=(f"{i}." if numbered else "•"))
            for i, t in enumerate(items, 1)]


def table(rows, widths, header=True):
    data = [[Paragraph(c, ss["cellh" if header and i == 0 else "cell"]) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    cmds = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
            ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    if header: cmds.append(("BACKGROUND", (0, 0), (-1, 0), ACCENT))
    for i in range(1, len(rows)):
        if i % 2 == 0: cmds.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F7F9F9")))
    t.setStyle(TableStyle(cmds)); return t


def box(text, kind="tip"):
    bg, edge, label = {"tip": (ACCENT_LT, ACCENT, "Tip"), "warn": (WARN_BG, WARN, "Watch out"),
                       "done": (DONE_BG, DONE, "You are done when"), "plain": (ACCENT_LT, ACCENT, "")}[kind]
    head = f"<b>{label}.</b> " if label and kind != "done" else (f"<b>{label}:</b><br/>" if label else "")
    t = Table([[Paragraph(head + text, ss["note"])]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 3, edge),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return KeepTogether([Spacer(1, 3), t, Spacer(1, 6)])


def code(text):
    t = Table([[Preformatted(text.strip("\n"), ss["code"])]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F3F4F6")),
                           ("BOX", (0, 0), (-1, -1), 0.4, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return KeepTogether([Spacer(1, 2), t, Spacer(1, 6)])


def stages_diagram():
    d = Drawing(W, 96)
    stages = [("1  COLLECT", "get the data", "weeks 1-2, 8"), ("2  STORE", "keep it safely", "weeks 2-5"),
              ("3  CLEAN", "make it usable", "weeks 3-7"), ("4  LEARN", "train a model", "weeks 10-11"),
              ("5  PREDICT", "live, every ball", "weeks 9, 12")]
    bw, gap = 84, 15
    for i, (t, s, w) in enumerate(stages):
        x = i * (bw + gap)
        d.add(Rect(x, 22, bw, 62, rx=5, ry=5, fillColor=ACCENT_LT, strokeColor=ACCENT, strokeWidth=1))
        d.add(String(x + bw / 2, 64, t, fontName="Body-B", fontSize=9, fillColor=ACCENT, textAnchor="middle"))
        d.add(String(x + bw / 2, 48, s, fontName="Body", fontSize=8, fillColor=INK, textAnchor="middle"))
        d.add(String(x + bw / 2, 33, w, fontName="Body-I", fontSize=7.4, fillColor=MUTED, textAnchor="middle"))
        if i < 4:
            ax = x + bw + 2
            d.add(Polygon([ax, 49, ax + gap - 4, 53, ax, 57], fillColor=INK, strokeColor=INK))
    d.add(String(0, 6, "Weeks 13-14 wrap it all up: automatic tests, monitoring, putting it online, and a write-up.",
                 fontName="Body-I", fontSize=7.8, fillColor=MUTED))
    return d


class Doc(BaseDocTemplate):
    def __init__(self, fn):
        super().__init__(fn, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=20 * mm,
                         bottomMargin=18 * mm, title="CricPulse: Beginner Roadmap, step by step",
                         author="Project guide", subject="Week-by-week plan for a first data engineering project")
        fr = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f")
        self.addPageTemplates([PageTemplate("cover", [fr]), PageTemplate("main", [fr], onPage=self._decor)])

    def _decor(self, c, d):
        c.saveState(); c.setStrokeColor(LINE); c.setLineWidth(0.4)
        c.line(20 * mm, A4[1] - 13 * mm, A4[0] - 20 * mm, A4[1] - 13 * mm)
        c.setFont("Body", 7.5); c.setFillColor(MUTED)
        c.drawString(20 * mm, A4[1] - 11 * mm, "CricPulse · Beginner roadmap")
        c.drawRightString(A4[0] - 20 * mm, 10 * mm, str(d.page)); c.restoreState()

    def afterFlowable(self, f):
        if hasattr(f, "_toc"):
            key = "h_" + "".join(ch for ch in f._toc if ch.isalnum())
            self.canv.bookmarkPage(key); self.canv.addOutlineEntry(f._toc, key, 0, 0)
            self.notify("TOCEntry", (0, f._toc, self.page, key))


def week(n, title, goal, why, steps, done, learn, stuck=None, extra=None):
    out = [P(f"WEEK {n}", "kicker"), H1(f"Week {n}: {title}"),
           box(f"<b>Goal:</b> {goal}", "plain"),
           H2("Why this matters"), P(why),
           H2("Steps")]
    out += bullets(steps, numbered=True)
    if extra: out += extra
    out += [box("<br/>".join(f"□  {d}" for d in done), "done")]
    out += [H2("Learn this week (about 2 hours)")] + bullets(learn)
    if stuck: out += [box(stuck, "warn")]
    out += [PageBreak()]
    return out


S = []
# ------------------------------------------------------------------ cover
S += [Spacer(1, 55 * mm), Paragraph("CricPulse", ss["title"]), Spacer(1, 4),
      Paragraph("Beginner roadmap: what to do, week by week", ss["subtitle"]), Spacer(1, 10 * mm)]
ct = Table([[Paragraph("This is the plan you follow. The 19-page <i>Project Guide</i> is the reference you "
                       "look things up in. You do not need to understand it before you start.", ss["note"])]],
           colWidths=[130 * mm])
ct.setStyle(TableStyle([("LINEBEFORE", (0, 0), (0, -1), 3, ACCENT), ("LEFTPADDING", (0, 0), (-1, -1), 10)]))
S += [ct, Spacer(1, 70 * mm),
      P("<font color='#6B7280'>Version 1.0 · December 2026 · For someone doing their first data engineering project</font>"),
      NextPageTemplate("main"), PageBreak()]
toc = TableOfContents(); toc.levelStyles = [ss["toc1"]]
S += [Paragraph("Contents", ss["h1"]), toc, PageBreak()]

# ------------------------------------------------------------------ read me first
S += [H1("Read this first")]
S += [P("Feeling lost at the start is normal. The main guide was written as a professional blueprint and assumes "
        "experience. This roadmap starts from zero and adds <b>one new tool at a time</b>. You will always have "
        "something working, and each week makes it a bit more professional.")]
S += [H2("What you are building, in one paragraph")]
S += [P("A system that <b>collects</b> cricket data (past matches and live ones), <b>stores</b> it, <b>cleans</b> it "
        "into neat tables, <b>learns</b> from thousands of past matches what tends to happen, and then, during a live "
        "match, <b>predicts</b> after every ball how likely each team is to win. That is the whole project. Everything "
        "else is the tooling professionals use to do those five things reliably.")]
S += [stages_diagram(), Spacer(1, 4)]
S += [H2("How this roadmap is different from the main guide")]
S += [P("The main guide starts with the full professional stack. That is too much on day one. Here you build "
        "the simple version first with plain Python and files, then replace each part with the professional tool. "
        "Real teams work the same way: first make it work, then make it robust. You end up in the same place.")]
S += [table([
    ["Week", "What you build", "New tool you learn"],
    ["1", "Read one cricket match and print its scorecard", "Python, VS Code, Git, GitHub"],
    ["2", "Turn 1,000+ matches into one big table", "pandas, Parquet files, pytest"],
    ["3", "Ask questions of the data with SQL; organise it in layers", "DuckDB, SQL, bronze/silver/gold"],
    ["4", "Run storage and a database in containers", "Docker, Docker Compose, MinIO, PostgreSQL"],
    ["5", "Redo week 2 the 'big data' way", "Apache Spark (PySpark), Iceberg"],
    ["6", "Turn your SQL into a tested, documented pipeline", "dbt"],
    ["7", "Make the whole pipeline run by itself every day", "Apache Airflow"],
    ["8", "Get live scores; send them through a message queue", "Live API, Kafka (Redpanda), replay simulator"],
    ["9", "Process the live stream continuously", "Spark Structured Streaming, Redis"],
    ["10", "Prepare training data; build a first simple model", "Jupyter, scikit-learn"],
    ["11", "Build a better model and track experiments", "XGBoost, MLflow"],
    ["12", "Predict live and show it on a dashboard", "FastAPI, Streamlit"],
    ["13", "Make it trustworthy: automatic tests and monitoring", "GitHub Actions, Grafana"],
    ["14", "Put it online and show it off", "Oracle Cloud free VM, README, demo video"],
], [14 * mm, 88 * mm, 68 * mm])]
S += [H2("Ground rules")]
S += bullets([
    "<b>Time:</b> plan for 8 to 10 hours a week, for example 1 hour on weekdays plus 3 hours at the weekend. If a week "
    "takes two weeks, that is fine. The weeks are milestones, not deadlines.",
    "<b>One week at a time.</b> Do not read ahead. Finish the 'You are done when' checklist before moving on.",
    "<b>Commit to GitHub at the end of every session</b>, even if things are half done.",
    "<b>Keep a journal:</b> after each session, write 3 lines in " + M("docs/journal.md") + ": what you did, what broke, "
    "what you learned.",
    "<b>Stuck for more than 30 minutes?</b> Copy the full error message and ask Claude: \"I'm on week 3, step 4, and "
    "I get this error\". You can also say \"start week N with me\" and I will walk you through it.",
    "<b>Learn just in time.</b> Learn each tool when you need it, not before. Each week lists about 2 hours of learning.",
])
S += [box("You already have useful skills from web development: Git, SQL and PostgreSQL, APIs, JSON and "
          "debugging. Data engineering reuses most of them. The new parts are Python for data, "
          "processing large data, streaming and machine learning.")]
S += [PageBreak()]

# ------------------------------------------------------------------ jargon
S += [H1("The words you will keep hearing")]
S += [P("You do not need to memorise these. Come back here whenever a word confuses you.")]
S += [table([
    ["Word", "What it means in plain English", "Cricket analogy / example"],
    ["API", "A web address a program calls to get data back, usually as JSON", "Asking the scorer for the latest score"],
    ["JSON", "Text format for nested data (lists inside objects inside lists)", "A match file with innings, overs and balls"],
    ["Pipeline", "A series of steps that moves data from source to final result", "Ball bowled, scorebook, stats, TV graphics"],
    ["Ingestion", "Getting data into your system", "Downloading match files"],
    ["Parquet", "A compressed, column-based file format, much faster than CSV for analysis", "A spreadsheet that is 10x smaller and faster"],
    ["Grain", "What one row in a table represents", "One row = one ball"],
    ["Bronze / silver / gold", "Raw data / cleaned data / ready-to-use summary tables", "Raw scorebook / checked scorebook / stats page"],
    ["Docker / container", "Runs a program in a sealed box with everything it needs, the same on any machine", "A kit bag that has everything for the match"],
    ["Object storage (S3, MinIO)", "A huge folder in the cloud for files; MinIO is a local copy of S3", "The archive room"],
    ["Spark", "A tool that splits large data work across many CPU cores or machines", "Ten scorers each counting one over, then adding up"],
    ["DataFrame", "A table in code (pandas or Spark) that you can filter, join and group", "The scorebook as a table"],
    ["dbt", "Lets you write cleaning steps as SQL files, with tests and docs", "Rules for checking the scorebook"],
    ["Airflow / DAG", "A scheduler that runs your steps in order, automatically; a DAG is that ordered list", "The match-day schedule"],
    ["Kafka / topic", "A fast, durable queue of messages; a topic is one named queue", "The live ball-by-ball feed"],
    ["Producer / consumer", "A program that writes to / reads from a topic", "Scorer sends, TV graphics receive"],
    ["Streaming vs batch", "Process each event as it arrives vs process a big pile on a schedule", "Live commentary vs the next-day report"],
    ["Idempotent", "Running it twice gives the same result as running it once (no duplicates)", "Re-entering a ball does not add runs twice"],
    ["Feature", "An input column a model learns from", "Runs needed, balls left, wickets in hand"],
    ["Model / training", "A formula learned from past data / the process of learning it", "Experience: '40 off 12 with 2 wickets left is hard'"],
    ["Calibrated", "When the model says 70%, it really happens about 70% of the time", "An honest forecaster"],
    ["CI/CD", "Robots that test (and deploy) your code on every change", "Third umpire checking every decision"],
], [32 * mm, 78 * mm, 60 * mm])]
S += [PageBreak()]

# ------------------------------------------------------------------ today
S += [H1("Today: your first session (about 2 hours)")]
S += [P("Just these five things. If you finish them, you have started the project.")]
S += [H2("1. Install uv (Python manager) and Python 3.12")]
S += [P("uv installs Python and keeps each project's libraries in an isolated folder. Open <b>PowerShell</b> and run:")]
S += [code("""
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# close PowerShell, open a new one, then:
uv --version
uv python install 3.12
""")]
S += [H2("2. Create the project")]
S += [code("""
cd C:\\DP\\cricpulse
uv init --package --python 3.12 --name cricpulse
uv add pandas pyarrow requests
code .            # opens the folder in VS Code
""")]
S += [P("In VS Code, install the <b>Python</b> extension (by Microsoft) from the Extensions panel. When VS Code asks "
        "which interpreter to use, choose the one in " + M(".venv") + ".")]
S += [H2("3. Put it on GitHub")]
S += [P("On github.com, create a new empty repository called <b>cricpulse</b> (no README). Then:")]
S += [code("""
git add .            # uv init already created the git repo
git commit -m "chore: initial project skeleton"
git branch -M main
git remote add origin https://github.com/<your-username>/cricpulse.git
git push -u origin main
""")]
S += [H2("4. Download real match data")]
S += [P("Go to <b>cricsheet.org/downloads</b> and download the IPL matches in JSON format (" + M("ipl_json.zip") + "; it holds every IPL season). "
        "Unzip it into " + M("C:\\DP\\cricpulse\\data\\raw\\ipl\\") + ". You will see about 1,000+ files like "
        + M("1082591.json") + ", one per match.")]
S += [P("Add data to " + M(".gitignore") + " so you never push large data files to GitHub. Open the file and add a line: "
        + M("data/") + ".")]
S += [H2("5. Open one match file and look at it")]
S += [P("Open any match file in VS Code (right-click, Format Document to make it readable). Find these parts:")]
S += bullets([
    M("info") + ": teams, venue, date, toss, and " + M("outcome") + " (who won).",
    M("innings") + ": a list with one entry per innings, and each one has " + M("overs") + ".",
    "Each over has " + M("deliveries") + ": one entry per ball, with " + M("batter") + ", " + M("bowler") + ", "
    + M("runs") + " and sometimes " + M("wickets") + " or " + M("extras") + ".",
    "Overs start at 0, so " + M('"over": 19') + " is the 20th over.",
])
S += [box("Done for today. Write a first journal entry, commit and push. Next session: Week 1, step 3.")]
S += [PageBreak()]

# ------------------------------------------------------------------ weeks
S += week(1, "Read one match with Python",
    "a Python script that reads one match file and prints its scorecard, for example "
    "'Chennai Super Kings 205/4, Mumbai Indians 180/9, CSK won by 25 runs'.",
    "Every data project starts by understanding the raw data. Reading nested JSON and adding things up correctly "
    "is the core of everything that follows. It also sets up your habits: code in files, Git commits, small tests.",
    [
        "Finish the 'Today' page if you have not.",
        "If Python is new to you: do the first 4 hours of a free Python course (see Learn). Focus on lists, "
        "dictionaries, loops, functions and reading files.",
        "Create " + M("src/cricpulse/scorecard.py") + " and write the script below. Type it out rather than "
        "copy-paste. You learn more that way.",
        "Run it: " + M("uv run python -m cricpulse.scorecard data/raw/ipl/1082591.json") + ".",
        "Check your output against the real result on ESPNcricinfo or Cricbuzz for that match. Totals must match exactly.",
        "Extend it: print the top scorer and best bowler of each innings.",
        "Write your first test: " + M("uv add --dev pytest") + ", then create " + M("tests/test_scorecard.py")
        + " that checks the total for one known match. Run " + M("uv run pytest") + ".",
        "Commit and push.",
    ],
    ["Script prints correct totals, wickets and result for 3 different matches",
     "Top scorer and best bowler are printed",
     "One pytest test passes",
     "Code is on GitHub; data/ is NOT on GitHub"],
    ["Python basics (if needed): 'Python for Everybody' (py4e.com, free), chapters 1 to 9",
     "Real Python: 'Working With JSON Data in Python'",
     "Git basics: 'Pro Git' book chapter 2 (free online)"],
    "Wides and no-balls are not legal balls but their runs still count. Use " + M('runs["total"]') + " for team totals. "
    "Some matches have a super over (an extra innings marked " + M('"super_over": true') + "); skip it for now.",
    extra=[code("""
import json
import sys
from pathlib import Path


def summarise(path: Path) -> None:
    match = json.loads(path.read_text(encoding="utf-8"))
    info = match["info"]
    print(" vs ".join(info["teams"]), "|", info["venue"], "|", info["dates"][0])

    for innings in match["innings"]:
        if innings.get("super_over"):
            continue
        balls = [d for over in innings["overs"] for d in over["deliveries"]]
        runs = sum(d["runs"]["total"] for d in balls)
        wickets = sum(len(d.get("wickets", [])) for d in balls)
        print(f'{innings["team"]}: {runs}/{wickets}')

    print("Result:", info["outcome"])


if __name__ == "__main__":
    summarise(Path(sys.argv[1]))
""")])

S += week(2, "Turn every match into one big table",
    "a script that reads all 1,000+ match files and writes two Parquet files: " + M("deliveries.parquet")
    + " (one row per ball) and " + M("matches.parquet") + " (one row per match).",
    "This is <b>flattening</b>: turning nested JSON into flat tables. It is one of the most common data engineering "
    "jobs. You also meet the idea of <b>grain</b> (what one row means), and <b>idempotency</b> (running it twice must not "
    "duplicate anything).",
    [
        "Create " + M("src/cricpulse/flatten.py") + ". Reuse your week-1 loop, but instead of adding up, build a Python "
        "list of dictionaries, one dictionary per ball.",
        "Each ball row needs: match_id (the file name), innings, over, ball_in_over, batting_team, batter, bowler, "
        "non_striker, runs_batter, runs_extras, runs_total, extras_type, is_wicket, wicket_kind, player_out.",
        "Build a second list for matches: match_id, date, season, venue, city, team1, team2, toss_winner, "
        "toss_decision, winner, win_by_runs, win_by_wickets.",
        "Turn the lists into pandas DataFrames: " + M("pd.DataFrame(rows)") + ". Save them with "
        + M("df.to_parquet('data/silver/deliveries.parquet')") + ".",
        "Check quality: for 5 random matches, the sum of runs_total per innings must equal what your week-1 script prints. "
        "Turn this into a pytest test.",
        "Run the script twice. The row count must be the same both times (it overwrites, it does not append). That is idempotency.",
        "Explore in a notebook: " + M("uv add --dev jupyter") + ", then " + M("uv run jupyter lab") + ". Load the Parquet "
        "file and answer: how many balls in total? Which venue has hosted the most matches? Who has the most runs?",
        "Commit and push.",
    ],
    ["deliveries.parquet has hundreds of thousands of rows (one per ball)",
     "A test proves the totals match for at least 5 matches",
     "Running the script twice gives the same row count",
     "You answered 3 questions in a notebook"],
    ["pandas: '10 minutes to pandas' (official docs)",
     "Kaggle Learn: 'Pandas' micro-course (free, about 4 hours; do the first half)",
     "Read: 'What is Parquet and why is it faster than CSV' (any short article)"],
    "If the script is slow, that is fine for now. Making slow things fast is week 5 (Spark).")

S += week(3, "Ask questions with SQL, organise in layers",
    "query your Parquet files with SQL using DuckDB, and organise your data into bronze, silver and gold folders.",
    "SQL is the most used language in data engineering. DuckDB lets you run SQL directly on files with no server. "
    "The bronze/silver/gold layout (called the <b>medallion architecture</b>) is how almost every modern data team "
    "organises data.",
    [
        "Install: " + M("uv add duckdb") + ".",
        "Re-organise folders: " + M("data/bronze/") + " (the untouched JSON files), " + M("data/silver/")
        + " (your cleaned Parquet), " + M("data/gold/") + " (summary tables you will create now).",
        "In a notebook, run SQL straight on the files: " + M("duckdb.sql(\"SELECT batter, SUM(runs_batter) AS runs "
        "FROM 'data/silver/deliveries.parquet' GROUP BY 1 ORDER BY 2 DESC LIMIT 10\")") + ".",
        "Answer 10 questions in SQL, for example: top run scorers per season; best death-over (overs 16-20) economy "
        "rates; does winning the toss help; highest totals by venue; strike rate in the powerplay.",
        "Pick your 3 favourite queries and save their results as gold tables, for example "
        + M("data/gold/batting_by_season.parquet") + ".",
        "Draw on paper what a <b>star schema</b> would look like: a fact table of balls in the middle, linked to "
        "dimension tables for players, matches, teams and venues. (Read the Kimball chapter first.)",
        "Commit and push. Write in your journal which question had the most surprising answer.",
    ],
    ["10 SQL questions answered and saved in a .sql or notebook file",
     "bronze/silver/gold folders exist and you can explain the difference",
     "3 gold tables saved",
     "A star schema sketch (photo or diagram) is in docs/"],
    ["DuckDB docs: 'Querying Parquet files'",
     "SQL window functions tutorial (mode.com SQL tutorial, free); you will need these a lot",
     "Kimball, <i>The Data Warehouse Toolkit</i>, chapter 1 (or a free 'star schema explained' article)"])

S += week(4, "Containers: Docker, MinIO and PostgreSQL",
    "run MinIO (your own S3 storage) and PostgreSQL in Docker with one command, store your bronze and silver data in "
    "MinIO, and load a gold table into PostgreSQL.",
    "Professional data lives in object storage (like AWS S3), not on your laptop's disk. Docker lets you run S3-like "
    "storage, databases and later Spark, Kafka and Airflow locally, exactly as they would run on a server.",
    [
        "Start Docker Desktop and run " + M("docker run hello-world") + " to confirm it works.",
        "Do the official Docker 'Get started' tutorial (parts 1 to 4) before writing your own files.",
        "Create " + M("docker-compose.yml") + " at the project root with two services: " + M("minio") + " and "
        + M("postgres") + ". (Ask Claude for a starter file and read every line until you understand it.)",
        "Run " + M("docker compose up -d") + ". Open the MinIO console at " + M("http://localhost:9001") + " and create a "
        "bucket called " + M("lake") + ".",
        "Create " + M(".env") + " for passwords and add it to " + M(".gitignore") + ". Commit a " + M(".env.example")
        + " with fake values instead. Never commit real secrets.",
        "Change your flatten script to read bronze from and write silver to MinIO (" + M("s3://lake/silver/...")
        + "), using the " + M("s3fs") + " library and the MinIO address and keys from .env.",
        "Load one gold table into PostgreSQL with pandas " + M("to_sql") + ". Query it from DBeaver or pgAdmin.",
        "Add a " + M("Makefile") + " or a " + M("tasks.ps1") + " with shortcuts: " + M("up") + ", " + M("down") + ", "
        + M("flatten") + ", " + M("test") + ".",
    ],
    ["docker compose up -d starts MinIO and Postgres; down stops them",
     "Bronze and silver data are in MinIO, visible in its web console",
     "One gold table is queryable in PostgreSQL",
     "No passwords anywhere in Git"],
    ["Docker docs: 'Get started' (parts 1 to 4) and 'Docker Compose quickstart'",
     "MinIO docs: 'MinIO quickstart for containers'"],
    "Docker Desktop needs a few GB of RAM. Close heavy apps. In Docker Desktop settings, give it about 8 GB.")

S += week(5, "Apache Spark: the big data way",
    "rewrite your week-2 flatten job in PySpark, run it inside Docker, and write the result as an Iceberg table.",
    "Spark is the most requested data engineering skill. pandas works on one CPU core with all data in memory; Spark "
    "splits the work across many cores or machines, so the same code works on 1 GB or 10 TB. You will rewrite something "
    "you already understand, so you can focus on learning Spark itself.",
    [
        "Read the first 3 chapters of <i>Learning Spark</i> (free e-book from Databricks). Focus on DataFrames, "
        "transformations vs actions, and lazy evaluation.",
        "Warm up without any setup: create a free <b>Databricks Free Edition</b> account and upload a few match files. "
        "Play with " + M("spark.read.json") + ", " + M("explode") + " and " + M("groupBy") + " in a notebook.",
        "Add Spark to docker-compose using the official " + M("apache/spark") + " image, and an Iceberg REST catalog. "
        "This is the hardest setup step of the project, so ask Claude for help with the config and expect a few errors.",
        "Write " + M("src/cricpulse/batch/cricsheet_to_bronze.py") + " in PySpark: read all JSON files, use "
        + M("explode") + " to turn innings, overs and deliveries into rows (the same as week 2), and write an Iceberg table.",
        "Run it with " + M("spark-submit") + " inside the container. Open the <b>Spark UI</b> at " + M("http://localhost:4040")
        + " while it runs and look at the jobs, stages and tasks.",
        "Prove it is correct: the row count and the total runs must match your pandas week-2 output exactly.",
    ],
    ["The PySpark job runs with spark-submit in Docker",
     "Its output matches the pandas version exactly (row count and total runs)",
     "Data is stored as an Iceberg table in MinIO",
     "You can explain in your journal what a stage is and why one job had more than one"],
    ["<i>Learning Spark</i>, 2nd ed., chapters 1 to 3 (free from Databricks)",
     "Spark docs: 'Quick Start' and 'Spark SQL, DataFrames guide'",
     "Main guide, chapter 5: the code example for flattening Cricsheet"],
    "Do NOT install PySpark directly on Windows. Your laptop has Java 8, which current Spark does not support, and "
    "Windows needs extra Hadoop files. Run Spark only in Docker (or Databricks while learning). "
    "Also give Spark small memory settings: about 2 GB is enough for this data.")

S += week(6, "dbt: SQL pipelines with tests",
    "rebuild your silver-to-gold step as dbt models: a star schema (fact_delivery plus dimensions) with automatic tests "
    "and generated documentation.",
    "Writing loose SQL in notebooks does not scale to a team. dbt turns SQL into a proper project: each model is a file, "
    "dependencies are worked out automatically, tests catch bad data, and documentation is generated. It is in almost "
    "every modern data stack.",
    [
        "Do the free 'dbt Fundamentals' course (dbt Learn) first, at least the first half.",
        "Install: " + M("uv add dbt-duckdb") + ". Start with DuckDB because it is the simplest; it can read your "
        "Parquet and Iceberg data. (Moving to dbt-spark is an optional stretch for later.)",
        "Run " + M("dbt init") + " in a " + M("dbt/") + " folder. Create three model folders: " + M("staging")
        + " (light clean-up of silver), " + M("intermediate") + " and " + M("marts") + " (gold).",
        "Build " + M("dim_player") + ", " + M("dim_team") + ", " + M("dim_venue") + ", " + M("dim_match")
        + " and " + M("fact_delivery") + ".",
        "Add tests in YAML: " + M("unique") + " and " + M("not_null") + " on keys, " + M("relationships") + " from the "
        "fact table to each dimension, and " + M("accepted_values") + " for wicket types.",
        "Run " + M("dbt build") + ". Break something on purpose (for example a duplicate) and watch a test fail.",
        "Run " + M("dbt docs generate") + " and " + M("dbt docs serve") + ". Look at the lineage graph.",
    ],
    ["dbt build passes with at least 10 tests",
     "You saw a test fail on purpose, then fixed it",
     "The lineage graph shows staging to marts",
     "Your 10 questions from week 3 now run on the dbt marts"],
    ["dbt Learn: 'dbt Fundamentals' (free)",
     "dbt docs: 'How we structure our dbt projects'"])

S += week(7, "Airflow: make it run by itself",
    "an Airflow pipeline (a DAG) that runs daily: download new Cricsheet files, run the Spark job, run dbt build, and "
    "tell you if anything fails.",
    "Until now you ran each step by hand. In production, nobody runs things by hand. An orchestrator runs steps in "
    "the right order, retries failures, keeps a history, and can re-run any past day (a <b>backfill</b>).",
    [
        "Do the free Astronomer Academy course 'Airflow 101'.",
        "Add Airflow to Docker using the official Airflow docker-compose file from the Airflow docs. It is big, so "
        "use Compose <b>profiles</b> so you only start Airflow when you need it.",
        "Write " + M("airflow/dags/cricsheet_daily.py") + " with 4 tasks: download_new_matches, spark_to_bronze, "
        "dbt_build, check_row_counts. Connect them in order.",
        "Make the download step <b>incremental</b>: only fetch matches you do not have yet.",
        "Set retries (for example 2 retries, 5 minutes apart) and an email or Discord alert on failure.",
        "Trigger it manually from the Airflow UI and watch each task go green. Then break one task and watch the retry.",
    ],
    ["The DAG runs end to end from the Airflow UI",
     "Running it twice on the same day does not duplicate data",
     "A failure triggers a retry, then an alert",
     "You can explain what a backfill is"],
    ["Astronomer Academy: 'Airflow 101' (free)",
     "Airflow docs: 'Fundamental Concepts' and 'Running Airflow in Docker'"],
    "Airflow with Spark, MinIO and Postgres can use most of your 16 GB of RAM. Stop the containers you are not using.")

S += week(8, "Live data and Kafka",
    "a program that polls a live cricket API and sends each ball as a message into Kafka (Redpanda), plus a replay "
    "tool that sends an old match into Kafka as if it were live.",
    "This is where the project becomes <b>real-time</b>. Kafka is how companies move live events between systems. "
    "The replay tool matters because free APIs only allow about 100 calls a day and there is not always a live match on. "
    "With replay you can test the live pipeline any time.",
    [
        "Sign up at CricketData.org for a free API key. Put it in .env. Call the 'current matches' endpoint from a "
        "notebook and study the JSON it returns.",
        "Add <b>Redpanda</b> (a Kafka-compatible system that is light to run) and <b>Redpanda Console</b> to docker-compose. "
        "Open the console in the browser and create a topic " + M("raw.deliveries") + ".",
        "Do Confluent's free 'Kafka 101' course to understand topics, partitions, producers and consumers.",
        "Write " + M("replay.py") + ": read one Cricsheet match and send each ball to the topic every 2 seconds, using "
        "the " + M("confluent-kafka") + " library. Use match_id as the message key.",
        "Write a tiny consumer that prints every message it receives. Run producer and consumer in two terminals and "
        "watch balls appear live.",
        "Write " + M("live_producer.py") + " that polls the live API (carefully, within the daily limit) and sends new "
        "balls in <b>the same format</b> as replay.",
        "Define that format once as a Pydantic model (" + M("DeliveryEvent") + ") and validate every message. Send invalid "
        "ones to a " + M("dlq.ingest") + " topic (a dead-letter queue).",
    ],
    ["A replayed match flows producer to topic to consumer, ball by ball",
     "The live producer works for one real match (or the next one scheduled)",
     "Bad messages go to the dead-letter topic instead of crashing the program",
     "You can explain topic, partition, key, producer, consumer and offset"],
    ["Confluent Developer: 'Apache Kafka 101' (free)",
     "Redpanda docs: 'Quick start with Docker'",
     "Main guide, chapter 3: how to stay within the API's daily limit"],
    "Read the API's terms of use, and never exceed the free limit. Cache responses and poll slowly.")

S += week(9, "Spark Structured Streaming",
    "a Spark streaming job that reads balls from Kafka continuously, saves them to bronze, and keeps a live "
    "'match state' (score, wickets, balls left, target) in Redis.",
    "Batch handles yesterday's data; streaming handles data as it happens. You will meet the hardest ideas in data "
    "engineering here: duplicate messages, late messages, and restarting without losing or repeating data.",
    [
        "Read the Spark 'Structured Streaming Programming Guide' up to 'Handling Late Data'.",
        "Write " + M("bronze_sink.py") + ": read from Kafka, parse JSON, write to an Iceberg bronze table. Set a "
        + M("checkpointLocation") + ".",
        "Test the restart: replay a match, kill the job halfway, restart it, and check there are no missing and no "
        "duplicate balls. The checkpoint is what makes this work.",
        "Add Redis to docker-compose. Write " + M("match_state.py") + " that updates each match's running score in Redis.",
        "Replay with duplicates and late balls on purpose (add options to replay.py for this). Make sure your "
        "state is still correct. Use event_id to remove duplicates.",
        "Compare the final state in Redis with the real scorecard for 3 replayed matches.",
    ],
    ["Kill-and-restart test passes: no gaps, no duplicates",
     "Live state in Redis matches the real final score for 3 replayed matches",
     "Duplicate and late messages do not break the score",
     "You can explain event time vs processing time and what a watermark does"],
    ["Spark docs: 'Structured Streaming Programming Guide'",
     "Main guide, chapter 5: streaming example (Kafka to bronze)"])

S += week(10, "Machine learning, part 1: data and a simple model",
    "a training table where each row is one ball with features (runs needed, balls left, wickets in hand and so on) "
    "and a label (did the batting team win?), plus a first simple model.",
    "Most of ML work is preparing the right data. The most dangerous mistake is <b>data leakage</b>: accidentally "
    "letting the model see the future, which makes it look great in testing and useless live.",
    [
        "Do Kaggle Learn 'Intro to Machine Learning' (free, about 3 hours).",
        "Build the training table with Spark or dbt from fact_delivery, second innings only to begin with: runs_needed, "
        "balls_left, wickets_left, current_run_rate, required_run_rate, plus the label batting_team_won (0 or 1).",
        "Split by season, never randomly: for example train on 2008 to 2021, validate on 2022 to 2023, test on 2024 to 2025. "
        "All balls of one match must be on the same side.",
        "Baseline 1: a simple lookup table (win rate grouped by runs_needed and balls_left buckets).",
        "Baseline 2: logistic regression with scikit-learn.",
        "Measure both with <b>log loss</b> and <b>Brier score</b> (lower is better), and draw a calibration curve.",
        "Pick 3 famous close matches and plot the win probability ball by ball. Does it make sense?",
    ],
    ["A training table exists with a clear grain (one row per ball)",
     "Train, validation and test sets are split by season",
     "Two baselines have log loss and Brier scores written in your journal",
     "A win-probability chart for one match looks believable"],
    ["Kaggle Learn: 'Intro to Machine Learning'",
     "scikit-learn docs: 'Probability calibration'",
     "Main guide, chapter 7: the full feature list"])

S += week(11, "Machine learning, part 2: a better model, tracked properly",
    "an XGBoost model that beats both baselines, with every experiment recorded in MLflow and the best model registered.",
    "Professionals do not keep results in notebook cells. MLflow records every experiment (settings, scores, model "
    "files) so you can compare, reproduce and safely promote the best model to live use.",
    [
        "Add MLflow to docker-compose and open its UI.",
        "Train XGBoost on the same features. Log parameters, metrics and the model to MLflow.",
        "Add more features one at a time: momentum (runs in the last 12 balls), venue average, team strength. "
        "Keep a feature only if the validation score improves.",
        "Tune with Optuna (about 50 trials). Calibrate the final model.",
        "Evaluate once on the test seasons. Only once: that is your honest score.",
        "Register the best model in MLflow and give it the alias " + M("champion") + ".",
        "Add SHAP to see which features drive predictions.",
    ],
    ["XGBoost beats both baselines on the test seasons",
     "At least 10 experiments are visible in MLflow",
     "A champion model is registered",
     "You can explain why the probability moved after a big over, using SHAP"],
    ["XGBoost docs: 'Get started'", "MLflow docs: 'Tracking quickstart' and 'Model registry'"])

S += week(12, "Live predictions on a dashboard",
    "during a replayed (or real) match, every ball produces a win probability that appears on a live chart within seconds.",
    "This joins everything: streaming data, live state, the trained model and a user-facing app. It is the demo people "
    "will remember.",
    [
        "Write " + M("inference_consumer.py") + ": read each ball, get the match state from Redis, build features with the "
        "<b>same function</b> used in training, load the champion model from MLflow, predict, and send the result to a "
        + M("predictions.win_prob") + " topic and to PostgreSQL.",
        "Write a test that a replayed match produces exactly the same features live as in the training table.",
        "Build a Streamlit app: match picker, live score, and a win-probability line chart that refreshes every few seconds.",
        "Optional: a small FastAPI service with an endpoint " + M("/matches/{id}/win-probability") + ".",
        "Replay a famous last-over finish at 10x speed and record a screen video.",
    ],
    ["A replayed match shows a live, updating win-probability chart",
     "Every prediction is stored in PostgreSQL with the model version",
     "The live/training feature test passes",
     "You have a short screen recording"],
    ["Streamlit docs: 'Get started' and 'Fragments' (for auto-refresh)",
     "FastAPI docs: 'Tutorial - First steps'"])

S += week(13, "Make it trustworthy: automatic tests and monitoring",
    "GitHub runs your tests on every push, and a Grafana dashboard shows whether the pipeline is healthy.",
    "'Production-level' mostly means: you find out something is broken before your users do, and you can change code "
    "without fear. Automated tests and monitoring give you that.",
    [
        "Add " + M("ruff") + " (code style) and " + M("pre-commit") + " so code is checked before each commit.",
        "Create " + M(".github/workflows/ci.yml") + ": install with uv, run ruff, run pytest. Make every push run it.",
        "Turn on branch protection: changes to main must go through a pull request with green CI, even working alone.",
        "Add Prometheus and Grafana to docker-compose. Expose a few numbers from your programs: messages per minute, "
        "consumer lag, prediction latency, API calls left today.",
        "Build one Grafana dashboard and one alert (for example 'no new balls for 5 minutes during a live match').",
        "Write 2 runbooks in " + M("docs/runbooks/") + ": what to do when the API limit runs out, and what to do when "
        "consumer lag grows.",
    ],
    ["CI is green on GitHub and blocks a pull request when a test fails",
     "Grafana shows live pipeline health during a replay",
     "One alert fires when you stop the producer",
     "2 runbooks are written"],
    ["GitHub docs: 'Building and testing Python'", "Grafana docs: 'Get started with Grafana and Prometheus'"])

S += week(14, "Put it online and show it off",
    "the system running on a free cloud server, following a real match, with a README good enough that a stranger "
    "could run it.",
    "A project only helps your career if people can see it and understand it quickly. This week turns your work into "
    "a portfolio piece.",
    [
        "Create an Oracle Cloud Always Free account and an Arm VM (it can have up to 24 GB of RAM for free). Set a billing alert.",
        "Install Docker on the VM, clone your repo, copy your .env securely, and run " + M("docker compose up -d") + ".",
        "Optional stretch: describe the VM with Terraform so you can recreate it with one command.",
        "Deploy the Streamlit dashboard to Streamlit Community Cloud (free) or serve it from the VM.",
        "Follow one real live match end to end.",
        "Write the README: what it does, the architecture diagram, how to run it in 15 minutes, results (model scores), "
        "and lessons learned.",
        "Record a 3-minute demo video. Write a LinkedIn post or blog post about what you learned.",
    ],
    ["The system tracked one real live match from the cloud",
     "A friend followed your README and got it running",
     "Demo video and write-up are published",
     "You picked your next extension from the main guide, chapter 10"],
    ["Oracle Cloud docs: 'Always Free resources'", "Any good data engineering README on GitHub, for inspiration"],
    "Never expose MinIO, Postgres, Kafka or Redis ports to the internet. Open only the dashboard, and protect it.")

# ------------------------------------------------------------------ habits + help
S += [H1("Every session, the same routine")]
S += bullets([
    "<b>Start (5 minutes):</b> read your last journal entry and this week's checklist. Pick one step.",
    "<b>Learn (15-30 minutes):</b> only what that step needs.",
    "<b>Build (most of the time):</b> small changes; run after every few lines; read error messages from the bottom up.",
    "<b>Finish (10 minutes):</b> commit with a clear message (for example " + M("feat: flatten deliveries to parquet")
    + "), push, and write 3 journal lines.",
], numbered=False)
S += [H2("When you get stuck")]
S += bullets([
    "Read the whole error. The last line usually says what went wrong, and the lines above show where.",
    "Make the problem smaller: one match file instead of 1,000, one container instead of five.",
    "Search the exact error message in quotes.",
    "Ask Claude with context: the week and step, what you expected, what happened, and the full error.",
    "If you are still stuck after 30 minutes, write down where you are and move to another step. Come back fresh.",
])
S += [H2("How to use me (Claude) on this project")]
S += [P("Good ways to ask:")]
S += bullets([
    "\"Start week 4 with me. Explain each step before we do it.\"",
    "\"Review my flatten.py. What would a senior data engineer change?\"",
    "\"Explain this Spark UI screenshot to me.\"",
    "\"Quiz me on week 6 concepts.\"",
])
S += [box("Ask me to explain, not just to write the code. If I write a file for you, read every line and make "
          "sure you could explain it in an interview. The goal is that <b>you</b> learn the skills, not only that the "
          "project gets finished.")]
S += [H2("Progress tracker")]
S += [table([["Week", "Topic", "Started", "Done", "Notes"]] +
            [[str(i), t, "", "", ""] for i, t in enumerate(
                ["Python + one match", "Flatten to Parquet", "SQL + layers", "Docker, MinIO, Postgres", "Spark batch",
                 "dbt", "Airflow", "Live API + Kafka", "Spark streaming", "ML part 1", "ML part 2",
                 "Live predictions + dashboard", "CI + monitoring", "Cloud + portfolio"], 1)],
            [14 * mm, 56 * mm, 24 * mm, 24 * mm, 52 * mm])]

out = sys.argv[1] if len(sys.argv) > 1 else "CricPulse_Beginner_Roadmap.pdf"
Doc(out).multiBuild(S)
print("wrote", out)
