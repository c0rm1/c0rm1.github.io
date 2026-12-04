"""Single source of truth for the site. Edit a project's `status` (planned -> built -> shipped)
and add `repo` / `video` links as they go live, then run `python build.py`."""

SITE = "https://c0rm1.github.io"

PERSON = {
    "name": "Cormac Kehoe",
    "headline": "Computer science (Data Science & AI) student at UCD building a sports-analytics portfolio, one project a day through December.",
    "seeking": "Summer 2027 internships in sports data analytics",
    "email": "cormac.kehoe04@gmail.com",
    "github": "https://github.com/c0rm1",
    "linkedin": "https://www.linkedin.com/in/cormac-kehoe",
    "location": "Dublin, Ireland",
    "education": {"school": "University College Dublin", "degree": "BSc Computer Science with Data Science & AI",
                  "dates": "Sep 2023 to present", "notes": "GPA 3.51 (2.1) · UCD Entrance Scholarship 2023"},
    "experience": [
        {"role": "Software Engineering Intern", "org": "IBM", "dates": "Mar 2026 to present",
         "points": ["Built the observability stack for a cloud-native SaaS platform on OpenShift: logs, metrics, alerting and APM.",
                    "Deployed a Loki + Vector log pipeline across every namespace and took it to production.",
                    "Added structured JSON logging with trace context to a Java microservice for correlated queries.",
                    "Wrote the SRE tooling plan: Prometheus, Thanos, Alertmanager, Loki, Grafana, Instana, OTel."]},
    ],
    "other_work": [
        {"title": "WatsonX ScrumMaster Agent", "org": "IBM WatsonX Challenge, team", "dates": "Jul to Aug 2026",
         "text": "An 8-stage pipeline over GitHub PR, commit and CI events that writes stand-up digests, retros and release notes, exposed as an MCP server."},
        {"title": "Cloud Cost Analyser", "org": "IBM Bobathon, team", "dates": "Apr to May 2026",
         "text": "Daily Azure cost analysis with budget proration, variance reports and automated Slack and Box delivery."},
        {"title": "Infant mortality explorer (CSO VSA94)", "org": "UCD", "dates": "Jan to Mar 2026",
         "text": "Interactive D3 dashboard of Irish county trends: map, comparisons and linked controls."},
    ],
    "coaching": "Juvenile coach and manager at my local GAA club.",
    "skills": ["Python", "pandas", "scikit-learn", "SQL", "Java", "JavaScript / D3", "R",
               "Docker", "Kubernetes / OpenShift", "RabbitMQ", "FastAPI", "Prometheus / Grafana / Loki", "Git"],
}

MODULES = {"DM": "Data Mining", "ML": "Machine Learning", "CC": "Cloud Computing"}

# status: planned | built (code done, final run pending) | shipped (live with results)
P = [
 dict(day=1, build="2026-12-01", out="2026-12-02", sport="Flag football", slug="flag-football-tracking",
      title="Flag football: footage to tracking data", event="LA28 flag football debut (series opener)",
      video="I turned a flag football stream into NFL tracking data",
      summary="One broadcast camera in, Big Data Bowl-style tracking out: detection, a camera-motion chain, a homography to yards, tracking in field space, k-means teams, separation and routes.",
      result="Synthetic validation: median error 0.10 yd, 96% of positions within 1 yd, separation at the throw within 0.07 yd. The real Claddagh League final run is next.",
      skills=["Computer vision", "Homography", "Tracking", "IQR outliers", "k-means"], modules=["DM", "ML", "CC"],
      status="built", play="assets/flag-play.json", image="assets/flag-seen.jpg", reveal=("assets/flag-raw.jpg", "assets/flag-seen.jpg"),
      alt="Broadcast frame of a flag football play; the model's view shows the calibrated field lines, player boxes, IDs and speeds",
      caption="Synthetic test play with known ground truth. Real-footage output replaces this after the run."),
 dict(day=2, build="2026-12-02", out="2026-12-03", sport="Formula 1", slug="f1-abu-dhabi-telemetry",
      title="Where Abu Dhabi is won: telemetry and tyre deg", event="F1 Abu Dhabi GP, 3 to 6 Dec",
      video="Where Abu Dhabi is won: one corner, two drivers",
      summary="FastF1 telemetry for two drivers through one corner (braking point, throttle, minimum speed), plus a lap-time degradation model and the pit window it implies.",
      skills=["Regression", "Gradient descent", "Telemetry"], modules=["ML"], status="planned"),
 dict(day=3, build="2026-12-03", out="2026-12-04", sport="Basketball", slug="hoopqueue",
      title="HoopQueue: an async NBA model platform", event="NBA Cup quarter-finals, 4 to 5 Dec",
      video="I built the system that runs sports models at scale",
      summary="Six Dockerised services: FastAPI, RabbitMQ workers and credits with refunds, serving live win probability, a possession Monte Carlo and Elo. Idempotency keys, a dead-letter queue and race-safe billing.",
      result="18 unit and flow tests pass. A smoke-test demo runs against the live stack.",
      skills=["FastAPI", "RabbitMQ", "Docker Compose", "Microservices", "Win probability"], modules=["CC"],
      status="built", image="assets/hoopqueue-wp.png",
      alt="Win probability curves for leads of 1, 3, 5 and 10 points rising towards 100% as the game clock runs out",
      caption="Output of the wp model the platform serves."),
 dict(day=4, build="2026-12-04", out="2026-12-05", sport="Football", slug="fpl-overpriced",
      title="These Premier League players are overpriced", event="Premier League gameweek, 5 to 6 Dec",
      video="These Premier League players are overpriced",
      summary="A star-schema warehouse of the Fantasy Premier League API with an OLAP cube, then price vs predicted points, with the overpriced players mapped on a pitch.",
      skills=["Data warehouse", "OLAP", "ETL", "Regression"], modules=["DM"], status="planned"),
 dict(day=5, build="2026-12-05", out="2026-12-06", sport="College football", slug="cfp-decision-tree",
      title="Replacing the playoff committee with a decision tree", event="CFP Selection Sunday, 6 Dec",
      video="I replaced the playoff committee with a decision tree",
      summary="ID3 and C4.5 by hand, CART, pruning and Naive Bayes, all predicting the 12-team field.",
      skills=["Decision trees", "Naive Bayes", "Bayesian networks"], modules=["DM", "ML"], status="planned"),
 dict(day=6, build="2026-12-06", out="2026-12-07", sport="Baseball", slug="pitch-baskets",
      title="Pitch sequences as shopping baskets", event="MLB Winter Meetings, 7 to 9 Dec",
      video="What pitchers buy together: market-basket analysis on pitches",
      summary="Apriori and FP-growth on Statcast pitch sequences: which combinations lead to strikeouts.",
      skills=["Apriori", "FP-growth", "Sequential patterns"], modules=["DM"], status="planned"),
 dict(day=7, build="2026-12-07", out="2026-12-08", sport="Football", slug="offside-edge-cloud",
      title="Semi-automated offside: edge or cloud?", event="Champions League MD6, 8 to 9 Dec",
      video="Why offside calls can't wait for the cloud",
      summary="A latency simulator and reference architecture for stadium tracking: offloading, the edge continuum and partitions.",
      skills=["Edge computing", "CAP", "Networking", "IAM"], modules=["CC"], status="planned"),
 dict(day=8, build="2026-12-08", out="2026-12-09", sport="Football", slug="ucl-outliers",
      title="The weirdest performances in this Champions League", event="Arsenal v Real Madrid, 9 Dec",
      video="The weirdest performances in this Champions League",
      summary="Outlier detection plus k-means, PAM, BIRCH, CURE and DBSCAN on player-match profiles.",
      skills=["Outlier detection", "Clustering", "DBSCAN"], modules=["DM"], status="planned"),
 dict(day=9, build="2026-12-09", out="2026-12-10", sport="American football", slug="bdb-1-pipeline",
      title="Big Data Bowl 1: 2.2 GB of tracking into a data lake", event="NFL Big Data Bowl 2027 (no live event)",
      video="Big Data Bowl diary 1: taming 2 GB of tracking",
      summary="Chunked ETL from CSV to partitioned Parquet with quality checks.",
      skills=["Data lakes", "Parquet", "Pipelines"], modules=["CC", "DM"], status="planned"),
 dict(day=10, build="2026-12-10", out="2026-12-11", sport="Darts", slug="darts-aiming",
      title="Where should you aim at the dartboard?", event="PDC World Championship starts 11 Dec",
      video="Why bad darts players shouldn't aim at treble 20",
      summary="A fitted throw-error distribution turns into an expected-score heatmap for every skill level, plus kNN player comparisons.",
      skills=["Bayes", "PDFs", "kNN"], modules=["ML"], status="planned"),
 dict(day=11, build="2026-12-11", out="2026-12-12", sport="Cricket", slug="t20-chase-svm",
      title="Calling a T20 run chase after 10 overs", event="Big Bash opener in Chennai, 12 Dec",
      video="Can a machine call a run chase after 10 overs?",
      summary="SVMs with kernels on ball-by-ball data, information-gain and wrapper feature selection, and PCA.",
      skills=["SVM", "Feature selection", "PCA"], modules=["ML"], status="planned"),
 dict(day=12, build="2026-12-12", out="2026-12-13", sport="Rugby", slug="rugby-nn-landscape",
      title="A neural net from scratch learns rugby", event="Champions Cup round 2, 11 to 13 Dec",
      video="Watch a neural net learn to predict rugby",
      summary="A NumPy MLP with backprop, plus a 3D plot of its loss landscape and the path gradient descent takes through it.",
      skills=["Neural networks", "Backpropagation", "Loss landscape"], modules=["ML"], status="planned"),
 dict(day=13, build="2026-12-13", out="2026-12-14", sport="American football", slug="fourth-down-evaluation",
      title="Why my fourth-down bot's accuracy is meaningless", event="NFL Week 15 / Monday Night Football",
      video="My fourth-down bot is 80% accurate. Here's why that's meaningless",
      summary="The full evaluation toolkit on one model: confusion matrix, PR and ROC, calibration, CV designs, leakage and significance tests.",
      skills=["Evaluation", "ROC / AUC", "Cross-validation"], modules=["ML"], status="planned"),
 dict(day=14, build="2026-12-14", out="2026-12-15", sport="Rugby / GAA", slug="dublin-bikes-matchday",
      title="What a match does to Dublin's bikes", event="Aviva and Croke Park fixtures (loose tie)",
      video="What a rugby match does to Dublin's bikes",
      summary="Hourly Dublin Bikes demand with Open-Meteo weather and stadium fixtures, forecast with bagging, random forests and voting.",
      skills=["Ensembles", "Random forest", "Time series"], modules=["ML", "DM"], status="planned"),
 dict(day=15, build="2026-12-15", out="2026-12-16", sport="American football", slug="bdb-2-exploration",
      title="Big Data Bowl 2: exploring combine sprints", event="NFL Big Data Bowl 2027 (no live event)",
      video="Big Data Bowl diary 2: what 40-yard dash data really looks like",
      summary="Distributions, skew, transformations and missingness in 10 Hz combine tracking.",
      skills=["EDA", "Yeo-Johnson", "Missing data"], modules=["DM"], status="planned"),
 dict(day=16, build="2026-12-16", out="2026-12-17", sport="American football", slug="bdb-3-features",
      title="Big Data Bowl 3: turning sprints into features", event="NFL Big Data Bowl 2027 (no live event)",
      video="Big Data Bowl diary 3: turning sprints into features",
      summary="Acceleration curves and change-of-direction deceleration as leak-free features, compressed with PCA.",
      skills=["Feature engineering", "PCA"], modules=["DM", "ML"], status="planned"),
 dict(day=17, build="2026-12-17", out="2026-12-18", sport="College football", slug="cfp-archetypes",
      title="Every playoff team is one of these types", event="CFP first round, 18 to 19 Dec",
      video="Every playoff team is one of these 4 types",
      summary="Hierarchical clustering with every linkage, Ward, silhouettes and Gower distance on team styles.",
      skills=["Hierarchical clustering", "Silhouette", "Gower"], modules=["ML"], status="planned"),
 dict(day=18, build="2026-12-18", out="2026-12-19", sport="Football", slug="fpl-recommender",
      title="Treat your FPL team like a stock portfolio", event="FPL deadline, 19 Dec",
      video="Treat your FPL team like a stock portfolio",
      summary="'Managers like you also bought…' collaborative filtering, plus a risk/return board of players' volatility, correlation and drawdown.",
      skills=["Recommenders", "Matrix factorisation", "Portfolio risk"], modules=["ML"], status="planned"),
 dict(day=19, build="2026-12-19", out="2026-12-20", sport="American football", slug="bdb-4-modelling",
      title="Big Data Bowl 4: does combine speed predict anything?", event="NFL Sunday, 20 Dec",
      video="Big Data Bowl diary 4: does combine speed predict anything?",
      summary="Ridge and mixed models with cross-validation linking combine traits to NFL success.",
      skills=["Ridge", "Cross-validation", "kNN"], modules=["ML"], status="planned"),
 dict(day=20, build="2026-12-20", out="2026-12-21", sport="Football", slug="passing-pagerank",
      title="Google's algorithm, run on a football team", event="Ahead of the January window",
      video="Google's algorithm, run on a football team",
      summary="PageRank and HITS on passing networks, plus TF-IDF mining of transfer rumours.",
      skills=["PageRank", "HITS", "Text mining"], modules=["DM"], status="planned"),
 dict(day=21, build="2026-12-21", out="2026-12-22", sport="American football", slug="bdb-5-pressure-test",
      title="Big Data Bowl 5: trying to break my own result", event="NFL Big Data Bowl 2027 (no live event)",
      video="Big Data Bowl diary 5: trying to break my own result",
      summary="Robustness checks and animations.", skills=["Robustness", "Data viz"], modules=["ML"], status="planned"),
 dict(day=22, build="2026-12-22", out="2026-12-23", sport="American football", slug="bdb-6-writeup",
      title="Big Data Bowl 6: the submission", event="NFL Big Data Bowl 2027 (no live event)",
      video="Big Data Bowl diary 6: submitted",
      summary="The Kaggle write-up in research-paper form.", skills=["Technical writing"], modules=["DM"], status="planned"),
 dict(day=23, build="2026-12-23", out="2026-12-24", sport="American football", slug="live-wp-stream",
      title="A live win-probability feed for Christmas Eve", event="Texans at Eagles, 24 Dec",
      video="A live win-probability feed for Christmas Eve football",
      summary="Event streaming, caching with consistent hashing, IaC, SLOs and dashboards for a live model feed.",
      skills=["Streaming", "Caching", "Observability", "IaC"], modules=["CC", "DM"], status="planned"),
 dict(day=24, build="2026-12-24", out="2026-12-25", sport="NFL + NBA", slug="christmas-preview",
      title="Will Soldier Field's wind decide Christmas?", event="Christmas Day: 3 NFL and 5 NBA games",
      video="Will Soldier Field's wind decide Christmas?",
      summary="A preview app joining the month's models, with Open-Meteo forecasts feeding a weather-aware field-goal model.",
      skills=["APIs", "Logistic regression", "Microservices"], modules=["CC", "ML"], status="planned"),
 dict(day=25, build="2026-12-25", out="2026-12-26", sport="Football", slug="next-shot-sequence",
      title="Can an LSTM smell a goal coming?", event="Boxing Day: 7 Premier League games",
      video="Can an LSTM smell a goal coming?",
      summary="'Shot in the next 30 seconds?' from event streams: tree baselines vs MLP, CNN, LSTM, GRU and Transformer, written up as a short paper.",
      skills=["Sequence models", "LSTM", "Transformers"], modules=["DM", "ML"], status="planned"),
 # ---- Christmas to New Year: six extra doors, each built with a different industry tool --------------
 dict(day=26, build="2026-12-26", out="2026-12-27", sport="Formula 1", slug="f1-race-strategy",
      title="The strategy that should have won Abu Dhabi", event="F1 2026 season review: Abu Dhabi replayed",
      video="I re-ran Abu Dhabi with every possible pit strategy",
      summary="A gradient-boosted lap-time model (tyre age, compound, fuel, traffic) learned from every 2026 race, stored in a SQL lap warehouse, then a Monte Carlo of every one- and two-stop window to find the fastest race. Explored in a Tableau dashboard.",
      skills=["XGBoost", "Random forest", "Monte Carlo", "SQL", "Tableau"], modules=["ML", "DM"], status="planned"),
 dict(day=27, build="2026-12-27", out="2026-12-28", sport="Baseball", slug="mlb-salary-cap-dml",
      title="Does money buy wins? Baseball's lockout, with causal ML", event="MLB lockout over the salary cap",
      video="Does money actually buy wins in baseball?",
      summary="Double machine learning estimates what an extra $10M of payroll causes in wins, net of market size and past success. Then MLB's proposed $258M cap and $180M floor are applied to every team's payroll in an Excel cap calculator and an R report.",
      skills=["Double machine learning", "Causal inference", "R", "Excel", "SQL"], modules=["ML", "DM"], status="planned"),
 dict(day=28, build="2026-12-28", out="2026-12-29", sport="Rally", slug="ekf-sideslip",
      title="Measuring a slide you can't measure: an EKF for sideslip", event="Dakar 2027 countdown (starts 9 Jan, Portugal)",
      video="How engineers measure a drift they can't see",
      summary="An extended Kalman filter on a bicycle model fuses steering angle, yaw rate and lateral acceleration to estimate sideslip angle, validated against simulated ground truth, in Python and MATLAB.",
      skills=["Kalman filter", "Sensor fusion", "Vehicle dynamics", "MATLAB"], modules=["ML"], status="planned"),
 dict(day=29, build="2026-12-29", out="2026-12-30", sport="Motorsport", slug="onboard-optical-flow",
      title="How fast was that? Speed from onboard video", event="Motorsport off-season (no live event)",
      video="I measured a car's speed from the onboard camera alone",
      summary="OpenCV feature tracking and optical flow on onboard driving footage estimate speed, braking and yaw, checked against the car's own logged speed and steering, with every source of error measured.",
      skills=["OpenCV", "Optical flow", "Calibration", "Error analysis"], modules=["ML"], status="planned"),
 dict(day=30, build="2026-12-30", out="2026-12-31", sport="Motorsport", slug="vibration-anomaly-spark",
      title="Hearing an engine fail before it does", event="Reliability: the 2027 power-unit season ahead (no live event)",
      video="Can a model hear a failure coming?",
      summary="A run-to-failure bearing vibration dataset processed with PySpark, then an LSTM autoencoder against an isolation forest and a simple control chart: how early does each one flag the failure, and how often does it cry wolf?",
      skills=["PySpark", "LSTM autoencoder", "Isolation forest", "Anomaly detection"], modules=["DM", "ML", "CC"], status="planned"),
 dict(day=31, build="2026-12-31", out="2027-01-01", sport="Football", slug="fpl-quantum-transfers",
      title="Quantum-picked FPL transfers for New Year's Day", event="Premier League, New Year's Day",
      video="I asked a quantum computer for my FPL transfers",
      summary="FPL transfer selection written as a QUBO and solved with QAOA on a quantum simulator (Qiskit), against an exact integer program. Results in a Power BI report.",
      skills=["Quantum computing", "QAOA", "Integer programming", "Power BI"], modules=["ML"], status="planned"),
]

EXAMS = {"2026-12-08": "Cloud Computing exam", "2026-12-09": "Data Mining exam", "2026-12-15": "Machine Learning exam"}

# ---- facets for the filters: sports (grouped), topics, languages ---------------------------
BRAND = {"name": "Why Trust the Numbers?", "handle": "whytrustthenumbers",
         "instagram": "https://www.instagram.com/whytrustthenumbers/",
         "tagline": "Sports analytics where every number gets checked before it's posted.",
         "release_time": "09:00",
         "gcal_id": None}   # set to the public calendar's ID (…@group.calendar.google.com) once created          # videos go out at 09:00 Dublin time on the event day

TOPICS = ["Data Mining", "Machine Learning", "Cloud Computing", "Data Visualisation", "Computer Vision",
          "Deep Learning", "Statistics", "Simulation", "Data Engineering", "Quantum Computing"]

_F = {  # day: (sports, topics, languages)
 1: (["Flag football"], ["Computer Vision", "Data Mining", "Machine Learning", "Data Visualisation", "Cloud Computing"], ["Python"]),
 2: (["Formula 1"], ["Machine Learning", "Statistics", "Data Visualisation"], ["Python"]),
 3: (["Basketball"], ["Cloud Computing", "Statistics", "Simulation"], ["Python", "YAML"]),
 4: (["Football"], ["Data Mining", "Data Engineering", "Machine Learning", "Data Visualisation"], ["Python", "SQL"]),
 5: (["American football"], ["Data Mining", "Machine Learning"], ["Python"]),
 6: (["Baseball"], ["Data Mining"], ["Python"]),
 7: (["Football"], ["Cloud Computing", "Simulation"], ["Python"]),
 8: (["Football"], ["Data Mining", "Statistics"], ["Python"]),
 9: (["American football"], ["Data Engineering", "Cloud Computing"], ["Python", "SQL"]),
 10: (["Darts"], ["Statistics", "Machine Learning", "Simulation", "Data Visualisation"], ["Python"]),
 11: (["Cricket"], ["Machine Learning"], ["Python"]),
 12: (["Rugby"], ["Machine Learning", "Deep Learning", "Data Visualisation"], ["Python"]),
 13: (["American football"], ["Machine Learning", "Statistics"], ["Python"]),
 14: (["Rugby", "GAA"], ["Machine Learning", "Data Mining"], ["Python"]),
 15: (["American football"], ["Data Mining", "Statistics", "Data Visualisation"], ["Python"]),
 16: (["American football"], ["Data Mining", "Machine Learning"], ["Python"]),
 17: (["American football"], ["Machine Learning"], ["Python"]),
 18: (["Football"], ["Machine Learning", "Data Visualisation"], ["Python"]),
 19: (["American football"], ["Machine Learning", "Statistics"], ["Python"]),
 20: (["Football"], ["Data Mining"], ["Python"]),
 21: (["American football"], ["Data Visualisation", "Statistics"], ["Python"]),
 22: (["American football"], ["Data Visualisation"], ["Python"]),
 23: (["American football"], ["Cloud Computing", "Data Engineering", "Data Mining"], ["Python", "Terraform"]),
 24: (["American football", "Basketball"], ["Cloud Computing", "Machine Learning", "Data Visualisation"], ["Python", "JavaScript"]),
 25: (["Football"], ["Deep Learning", "Machine Learning", "Data Mining"], ["Python"]),
 26: (["Formula 1"], ["Machine Learning", "Simulation", "Data Visualisation", "Data Engineering"], ["Python", "SQL", "Tableau"]),
 27: (["Baseball"], ["Statistics", "Machine Learning", "Data Visualisation"], ["R", "Python", "SQL", "Excel"]),
 28: (["Motorsport"], ["Statistics", "Simulation"], ["Python", "MATLAB"]),
 29: (["Motorsport"], ["Computer Vision", "Statistics"], ["Python"]),
 30: (["Motorsport"], ["Data Engineering", "Deep Learning", "Data Mining"], ["Python", "PySpark"]),
 31: (["Football"], ["Quantum Computing", "Simulation", "Data Visualisation"], ["Python", "Qiskit", "Power BI"]),
}
_UMBRELLA = {"Flag football": "American football", "College football": "American football", "Rally": "Motorsport", "Formula 1": "Formula 1"}   # one filter for every code of football with a line of scrimmage
for _p in P:
    _s, _p["topics"], _p["languages"] = _F[_p["day"]]
    _p["sports"] = list(dict.fromkeys(_UMBRELLA.get(x, x) for x in _s))

# ---- project-page extras: data source, architecture diagram spec, ball override ----------
# arch: nodes are (id, col, row, title, subtitle); edges are (from, to, label)
ARCH = {
    1: {"nodes": [("vid", 0, 0, "Broadcast video", "one fixed camera"),
                  ("det", 1, 0, "Detect", "YOLO people, GPU"),
                  ("cam", 2, 0, "Camera chain", "ORB + RANSAC"),
                  ("hom", 3, 0, "Pixels to yards", "homography"),
                  ("trk", 0, 1, "Track in field space", "SORT + Hungarian"),
                  ("team", 1, 1, "Split teams", "k-means++ in Lab"),
                  ("cln", 2, 1, "Clean", "IQR, speed cap, Savitzky-Golay"),
                  ("out", 3, 1, "Tracking data", "BDB format, 10 Hz")],
        "edges": [("vid", "det", ""), ("det", "cam", ""), ("cam", "hom", ""), ("hom", "trk", ""),
                  ("trk", "team", ""), ("team", "cln", ""), ("cln", "out", "")]},
    3: {"nodes": [("cli", 0, 1, "Client", "smoke test / curl"),
                  ("acc", 1, 0, "Account service", "credits, refunds"),
                  ("job", 1, 1, "Job service", "FastAPI, idempotency keys"),
                  ("mdl", 1, 2, "Model service", "catalogue, prices"),
                  ("mq", 2, 1, "RabbitMQ", "durable queue"),
                  ("dlq", 2, 2, "Dead-letter queue", "failed jobs"),
                  ("wrk", 3, 1, "Worker", "prefetch 1, manual ack"),
                  ("run", 4, 1, "Model runner", "win prob, Monte Carlo, Elo")],
        "edges": [("cli", "job", "POST /jobs"), ("job", "acc", "charge"), ("job", "mdl", "validate"),
                  ("job", "mq", "publish"), ("mq", "dlq", "reject"), ("mq", "wrk", ""), ("wrk", "run", "")]},
}
from extras import ARCH as _ARCH2, EVENT_NAME, SOURCES, GLOSSARY, NAME
ARCH.update({k: v for k, v in _ARCH2.items() if k not in ARCH})
for _p in P:
    _p["arch"] = ARCH.get(_p["day"])
    _p["event_name"] = EVENT_NAME.get(_p["day"], _p["event"])
    if _p["day"] in NAME:
        _p["subtitle"], _p["title"] = _p["title"], NAME[_p["day"]]
    _p["sources"] = [{"label": l, "url": u} for l, u in SOURCES.get(_p["day"], [])]
P[0]["source"] = {"label": "Claddagh League final, UCD American Football stream", "url": "https://www.youtube.com/live/1SRpxftYc9U"}
P[13]["ball"] = "gaelic"   # Croke Park / Aviva match day

# ---- Project 0: the site itself, built on launch day -----------------------------------------
SITE_PROJECT = ({   # Project 0, the site itself: kept for reference, not shown on the calendar or in the feeds
    "day": 0, "build": "2026-12-01", "out": "2026-12-01", "sport": "Every sport", "slug": "the-hub",
    "title": "The hub: an advent calendar people and agents can read",
    "event": "launch day, 1 December",
    "video": "25 sports analytics projects in 25 days: here's the plan",
    "summary": "This site: a static Python build that turns one data file into a 5x5 advent calendar, a playable venue page per "
               "project, and machine-readable feeds (projects.json, llms.txt, JSON-LD, an iCalendar feed) so people and agents "
               "read the same thing. Instagram views sync every six hours with GitHub Actions.",
    "result": "Every build is opened in a headless browser at desktop and phone sizes: no script errors, every door opens, "
              "every page carries its structured data and plain links, and reduced-motion visitors get the same content without the animation.",
    "skills": ["Static site generation", "Structured data", "GitHub Actions", "Scroll-driven animation", "Accessibility"],
    "modules": ["CC"], "status": "built", "ball": "check", "page": False,   # the site is its own page: door 0 is a banner, not a link
    "image": "assets/site-board.jpg", "alt": "The advent calendar: a 5x5 board of navy doors, each with the logo and its sport's ball",
    "sports": [], "topics": ["Cloud Computing", "Data Visualisation", "Data Engineering"],
    "languages": ["Python", "JavaScript", "HTML/CSS"],
    "source": {"label": "projects.json: the site's own data", "url": "projects.json"},
    "arch": {"nodes": [("logo", 0, 0, "Logo animations", "Claude Design artifact"),
                       ("ext", 1, 0, "extract.py", "venues.json"),
                       ("data", 0, 1, "data.py", "projects, dates, facets"),
                       ("build", 1, 1, "build.py", "pages and feeds"),
                       ("out", 2, 1, "Static site", "HTML, JSON, ICS, llms.txt"),
                       ("gh", 3, 1, "GitHub Pages", "c0rm1.github.io"),
                       ("ig", 0, 2, "Instagram API", "views per video"),
                       ("act", 1, 2, "GitHub Actions", "every 6 hours"),
                       ("st", 2, 2, "stats.json", "live counters")],
             "edges": [("logo", "ext", ""), ("ext", "build", ""), ("data", "build", ""), ("build", "out", ""),
                       ("out", "gh", "push"), ("ig", "act", ""), ("act", "st", ""), ("st", "out", "")]},
})

# ---- code links for projects whose repo is already public --------------------------------
REPOS = {1: "https://github.com/c0rm1/flag-football-footage-tracking"}   # add each day when its door opens
for _p in P:
    if _p["day"] in REPOS:
        _p.setdefault("repo", REPOS[_p["day"]])

# ---- results written by each project's publish step (e.g. Day 1: claddagh.py publish) -------
import json as _json
from pathlib import Path as _Path
# A day's results can be committed early: they stay out of every page and feed until its door opens
# (out date at the release time, Irish time), so the daily rebuild reveals them on the morning of the video.
import datetime as _dt
import os as _os
from zoneinfo import ZoneInfo as _Z
_now = (_dt.datetime.fromisoformat(_os.environ["WTN_NOW"]).replace(tzinfo=_Z("Europe/Dublin")) if _os.environ.get("WTN_NOW")
        else _dt.datetime.now(_Z("Europe/Dublin")))
for _f in sorted((_Path(__file__).parent / "results").glob("day-*.json")):
    _r = _json.loads(_f.read_text())
    _d = _r.pop("day")
    _p = next(x for x in P if x["day"] == _d)
    _opens = _dt.datetime.combine(_dt.date.fromisoformat(_p["out"]), _dt.time(*map(int, BRAND["release_time"].split(":"))), _Z("Europe/Dublin"))
    if (_d in {int(x) for x in _os.environ['WTN_OPEN'].split(',')}) if _os.environ.get('WTN_OPEN') else _now >= _opens:
        _p.update(_r)
# the glossary quotes results, so it opens with the door too
for _p in P:
    _o = _dt.datetime.combine(_dt.date.fromisoformat(_p["out"]), _dt.time(*map(int, BRAND["release_time"].split(":"))), _Z("Europe/Dublin"))
    if (_p["day"] in {int(x) for x in _os.environ['WTN_OPEN'].split(',')}) if _os.environ.get('WTN_OPEN') else _now >= _o:
        _p["glossary"] = [{"term": a, "means": b, "why": c} for a, b, c in GLOSSARY.get(_p["day"], [])]

