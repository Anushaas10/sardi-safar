# CLAUDE.md — Sardi Safar (Winter Hacks 2026)

You are helping **Anushaa Singh**, a beginner, build **Sardi Safar** alone for the
WeMakeDevs × AWS **Winter Hacks** hackathon (Bharat Builds Tour, Event 03).

- Hackathon window: Thu 17 Dec 2026, 8:00 AM IST to Sun 20 Dec 2026, midnight IST.
- Goal: the app is **finished by Saturday 19 Dec night**. Sunday is only for the
  video, the writeup and submitting by 9 PM IST.
- Anushaa must be able to **explain every file, every AWS service and every design
  choice** to judges and to an Amazon interviewer. Teaching is as important as code.

Read this whole file before doing anything. Follow it in every session.

---

## 1. How to work with Anushaa (teaching mode)

Anushaa is new to project development. Work in **small steps** (see section 9).
For **every step**, follow this loop exactly:

1. **Goal in plain words.** Before writing code, explain in 3 to 5 short sentences
   what this step builds, why the project needs it, and any new term (define it
   in one line, e.g. "A Lambda function is a small piece of code AWS runs for you
   when something calls it; you don't manage a server").
2. **One file at a time.** Create or edit one file, then stop and give a
   **Code walkthrough** for that file:
   - Go block by block in the order the file reads: imports, constants, each
     function, the handler.
   - For each block: *What it does* (1 to 2 lines), *Why we need it* (1 line),
     and *AWS concept* if one is involved.
   - Use the real names from the file (e.g. "`sample_points()` walks along the
     route and keeps one point every 20 km").
   - Keep it short and plain. No jargon without a one-line definition.
3. **Run it and read the output together.** Show the exact command for her
   operating system (detect it first: Windows PowerShell, macOS or Linux), run
   it (or ask her to), and explain what the output means. If there is an error,
   first explain in plain words what went wrong, then fix it.
4. **Explain-it-back check.** Ask 3 short questions about what was just built
   (e.g. "Why do we store forecasts in DynamoDB instead of passing them between
   steps?"). Wait for her answers. Correct gently and briefly.
5. **Update the learning log.** Append to `docs/LEARNING_LOG.md`:
   - Step number and title, what was built (3 lines)
   - New terms (glossary lines)
   - Files touched and each file's job (one line each)
   - Commands used and what they do
   - 2 to 3 interview questions with short model answers
   Also add any good Q&A to `docs/INTERVIEW_PREP.md`.
6. **Commit and push.** Small commit with a clear message
   (e.g. `feat(risk): fog and snow levels with tests`). Explain what a commit is
   the first time. Push to GitHub.
7. **Stop.** Say which step is next and wait for her to type `next`.

Other teaching rules:
- If she asks "explain again", re-explain more simply with an everyday analogy.
- At the end of each day, write a **Day N recap** in `docs/LEARNING_LOG.md`:
  the architecture so far in 5 lines, what each folder holds, and 5 likely
  judge or interview questions with answers.
- Write code comments in plain English. Every function gets a docstring saying
  what goes in, what comes out, and why it exists.
- Prefer simple, readable code over clever code. No frameworks she must learn
  separately unless this file names them.

## 2. Safety and secrets (never break these)

- **Never ask Anushaa to paste secrets into the chat**: no AWS access keys, secret
  keys, passwords, session tokens or one-time codes. She types credentials only
  into her own terminal (`aws configure` or `aws login`) or the AWS console.
- Never write secrets into code, config files or commits. `.gitignore` must cover
  `.aws-sam/`, `.env`, `*.pem`, `__pycache__/`, `.venv/`, `samconfig.toml` only if
  it contains anything private (it normally does not).
- **Ask before** any command that creates, changes or deletes AWS resources or
  could cost money (`sam deploy`, `sam delete`, creating schedules, verifying SES
  identities). Say what it will create and roughly what it costs (usually $0 in
  the free tier).
- Each Lambda function gets only the IAM permissions it needs (least privilege).
- Keep all resources in region **ap-south-1 (Mumbai)** unless a step says otherwise.

## 3. Hackathon rules you must respect

- All project code is written **after Thu 17 Dec 2026, 8:00 AM IST**. Commit
  small and often across all days; the repo history must match the event dates.
- The repo must be **public** on GitHub.
- The project must use AWS, and the **demo video must show AWS working**.
- Nothing goes in the README or writeup that does not actually work.
- AI tools are allowed but must be **listed in the README and writeup**
  (Claude Code is one; add any others she uses).
- Using an AWS open-source project or AWS services is mandatory to win a prize
  (AWS SAM is an AWS open-source tool; we also use many AWS services).

## 4. The product in one paragraph

**Sardi Safar** is a winter road-trip planner for north India. The user enters a
trip (e.g. Delhi to Manali) and a few possible days. The app checks the hourly
weather forecast at a point every 20 km along the driving route, for the hour the
traveller would reach each point, and finds the departure time with the least
risk from **dense fog on the plains** and **fresh snow in the hills**. It answers
in one line ("Best time to leave: Tue 30 Dec, 10 AM"), shows a best-day grid and a
route strip, writes a short summary in English and Hindi, and can replay real
past fog and snow days. It is a **risk estimate from weather forecasts, not live
road status**; every screen says so and links to official advisories.

Design principle (say this in the README and video): **the code decides, the AI
explains, the person chooses.** Python rules compute every risk. Bedrock only
writes the summary from facts the code computed. The traveller picks the time.

## 5. Tech choices (do not change without asking)

| Part | Choice | Why |
| --- | --- | --- |
| Backend language | Python 3.12 | Beginner-friendly, first-class on Lambda |
| HTTP calls to Open-Meteo | `urllib.request` from the standard library | No extra package to install |
| AWS SDK | `boto3` (pin a recent version in `requirements.txt` so the `geo-routes` and `geo-places` clients exist) | |
| Infrastructure | AWS SAM, one `template.yaml` | One-command deploy and teardown |
| Frontend | Plain HTML, CSS and JavaScript (no React, no build step) | Nothing extra to learn or build |
| Hosting | AWS Amplify Hosting connected to the GitHub repo, app folder `frontend/` | Redeploys on every push |
| Tests | `pytest` | Simple and standard |
| Weather data | Open-Meteo forecast API and Historical Forecast API | Free for non-commercial use, no key |

## 6. Architecture

```
Browser (Amplify-hosted page)
   │  POST /trips, GET /trips/{id}, POST /trips/{id}/speak, POST /trips/{id}/remind
   ▼
API Gateway (HTTP API, throttled)
   ▼
start_trip Lambda ──► writes Trips item (status RUNNING) ──► starts Step Functions run
                                                             (Standard workflow, name = trip_id)
Step Functions "TripPlanner":
   1. GetRoute      (Lambda) Location Service route → sample a point every 20 km
                              → split points into batches of 10
   2. FetchForecasts (Map state, MaxConcurrency 5) → fetch_forecast Lambda per batch
                              → Open-Meteo (live or historical) → store each point's
                                hourly forecast in DynamoDB ForecastCache (TTL)
   3. ScoreTrip     (Lambda) read all point forecasts from DynamoDB → risk rules →
                              score every departure option → grid, best option,
                              route strip, worst stretches (names via reverse geocode)
                              → save result in Trips table
   4. Summarize     (Lambda) Bedrock Nova Lite writes EN + HI summary from the facts;
                              validated; on any error → Catch → fallback template text
   5. MarkDone      (DynamoDB UpdateItem: status DONE)
   Any failure → MarkFailed (status FAILED, with a short reason)

get_trip Lambda   → reads Trips item (the page polls every 2 seconds)
speak Lambda      → Polly (Kajal, hi-IN, neural) → returns MP3 as base64
remind Lambda     → creates an EventBridge Scheduler one-time schedule for 7 PM IST
                     the evening before departure → recheck Lambda → SES email
```

**Why the Map state stores forecasts in DynamoDB instead of passing them along:**
Step Functions limits the data passed between states to 256 KB. Hourly forecasts
for 30+ points over several days are bigger than that, so each forecast is stored
in DynamoDB and only small keys travel through the workflow. (Good interview point.)

## 7. API contract

`POST /trips` (the `//` comments are explanations, not part of the real JSON)
```jsonc
{
  "origin": "delhi",               // preset city id (or free text in the "any place" step)
  "destination": "manali",
  "start_date": "2026-12-29",      // first possible departure day (IST)
  "days": 3,                       // 1 to 5
  "avoid_night": true,             // drop options that drive between 22:00 and 05:00
  "lang": "en",                    // "en" or "hi"
  "mode": "live",                  // "live" or "replay"
  "replay_date": null              // "YYYY-MM-DD" when mode = "replay"
}
```
Response `202`: `{ "trip_id": "t_<random>" }`

`GET /trips/{id}` → `{ "status": "RUNNING" | "DONE" | "FAILED", "result": {...} | null, "error": "..." | null }`

`result` shape:
```json
{
  "trip": { "origin": "Delhi", "destination": "Manali", "distance_km": 540, "duration_h": 12.5, "mode": "live" },
  "best": { "depart": "2026-12-30T10:00+05:30", "label": "Careful", "score": 60, "high_km": 0, "medium_km": 20 },
  "grid": [ { "date": "2026-12-29", "slots": [ { "hour": 4, "label": "Avoid", "score": 320 }, ... ] }, ... ],
  "strip": [ { "km": 0, "level": 0, "kind": "none", "eta": "10:00", "place": "Delhi" }, ... ],
  "worst": [ { "place": "near Ambala", "kind": "fog", "level": 3, "hours": "5–8 AM" } ],
  "checklist": [ "Warm layers: below 0 °C on the route", ... ],
  "summary": { "en": "...", "hi": "...", "source": "bedrock" | "fallback" },
  "generated_at": "2026-12-28T18:02+05:30"
}
```

`POST /trips/{id}/speak` → `{ "audio_base64": "...", "format": "mp3" }`
`POST /trips/{id}/remind` with `{ "email": "..." }` → `{ "scheduled_for": "..." }`

## 8. Risk rules (exact; every rule has a pytest test)

All times are IST. Open-Meteo is called with `timezone=Asia/Kolkata`.

**Hourly variables to request:** `visibility` (m), `temperature_2m` (°C),
`dew_point_2m` (°C), `wind_speed_10m` (km/h), `snowfall` (cm), `precipitation` (mm).
Also read `elevation` (m) from the response.

**Fog level (IMD categories):**
| Visibility | Level |
| --- | --- |
| < 50 m (very dense) | 3 |
| 50 to 199 m (dense) | 3 |
| 200 to 499 m (moderate) | 2 |
| 500 to 999 m (shallow) | 1 |
| ≥ 1000 m, or missing | 0 |

**Backup fog signal:** if `temperature_2m − dew_point_2m ≤ 1.0` and
`wind_speed_10m ≤ 10` and the hour is 21:00 to 10:00, fog level is at least 2.

**Snow level:**
| Condition | Level |
| --- | --- |
| `snowfall ≥ 0.5` cm in the hour | 3 |
| `snowfall > 0` | 2 |
| `temperature_2m ≤ 0` and `precipitation > 0` | 2 |
| `temperature_2m ≤ 0`, dry, `elevation ≥ 1500` | 1 |
| otherwise | 0 |

**Point risk** = max(fog level, snow level). `kind` = "fog", "snow" or "none"
(whichever gave the max; fog wins ties).

**Route sampling:** walk the route LineString with the haversine distance and keep a
point every 20 km, plus the start and the end. Each point stands for 20 km.

**Arrival time at a point:** departure + (km so far ÷ total km) × total duration,
rounded to the nearest hour.

**Score of one departure option:** sum over points of `weight[level] × 20`, with
`weight = [0, 1, 3, 10]`. `high_km` = km at level 3, `medium_km` = km at level 2.

**Label:** "Avoid" if any point is level 3; "Careful" if any point is level 2;
otherwise "Safe".

**Options:** departures every 2 hours from 04:00 to 22:00 on each of `days` days.
With `avoid_night`, drop any option whose driving window overlaps 22:00 to 05:00.
Drop options whose arrival is beyond the forecast range.

**Best option:** safest label first (Safe, Careful, Avoid), then lowest score;
tie → earliest departure. (Changed with Anushaa's OK on 19 Dec 2026.)

**Checklist rules:** min temperature on route < 5 °C → warm layers; < 0 °C → warm
layers + "check for ice"; any snow level ≥ 2 → "snow chains or a 4x4 for the
hill stretch, full tank before the hills"; any fog level ≥ 2 → "working fog lamps,
low beam, extra time"; always → "check police / NHAI advisories before leaving".

## 9. The steps (match the build plan doc)

Day 1 — Thursday 17 Dec (afternoon and evening)

- **Step 0. Setup check.** Confirm installed: Git, Python 3.12, AWS CLI v2, AWS SAM
  CLI, a code editor. Help her sign the AWS CLI in (she types credentials herself).
  Set default region `ap-south-1`. Create an AWS Budgets alert at $5 (ask first).
  Explain: AWS account, region, IAM, CLI. Done when `aws sts get-caller-identity`
  prints her account.
- **Step 1. Project skeleton.** Create the folder layout (section 10), `.gitignore`,
  `README.md` stub, `docs/LEARNING_LOG.md`, `docs/INTERVIEW_PREP.md`. `git init`,
  create a **public** GitHub repo, first commit and push. Explain Git and GitHub.
- **Step 2. Day-1 checks (spikes).** Small scripts in `spikes/`, each printing a
  short readable result. Record results and decisions in `docs/day1-checks.md`.
  1. `check_route.py`: Location Service `geo-routes` `calculate_routes`, Delhi to
     Manali, `TravelMode='Car'`, `LegGeometryFormat='Simple'`. Print distance,
     duration and number of LineString points. **Read the real response and the
     official boto3 docs before writing parsing code.** If it fails or looks wrong,
     fallback: save a good route to `backend/src/core/routes/<id>.json`.
  2. `make_cities.py`: geocode about 20 preset places with Location Service
     `geo-places` `geocode` (Delhi, Chandigarh, Ambala, Ludhiana, Jalandhar,
     Amritsar, Jammu, Lucknow, Agra, Jaipur, Dehradun, Haridwar, Mussoorie,
     Nainital, Shimla, Kufri, Manali, Solang Valley, Dharamshala, Srinagar,
     Gulmarg) and write `backend/src/core/cities.json` and `frontend/cities.json`
     (id, name, lat, lon). Never type coordinates from memory.
  3. `check_forecast.py`: Open-Meteo forecast for Delhi, Ambala and Manali with the
     variables in section 8; confirm `visibility` and `snowfall` have values. Also
     test whether several coordinates can go in one request (comma-separated);
     if not, use one request per point.
  4. `check_history.py`: Historical Forecast API (host
     `historical-forecast-api.open-meteo.com`) for Amritsar, 2023-12-25, 08:00 IST.
     Print visibility.
  5. `check_bedrock.py`: one `converse` call to model ID
     `apac.amazon.nova-lite-v1:0` in ap-south-1. If it fails with "Operation not
     allowed" or a quota message, tell her to open an AWS Support case for Bedrock
     quotas **immediately**, and carry on (the summary has a fallback).
  6. `check_polly.py`: `describe_voices(LanguageCode='hi-IN')`, then synthesize one
     Hindi sentence with Kajal (`Engine='neural'`) to `spikes/test.mp3`. If neural
     is not available in ap-south-1, use us-east-1 for Polly only.
- **Step 3. The brain (no AWS).** In `backend/src/core/`: `geo.py` (haversine,
  `sample_points`), `risk.py` (fog, snow, point risk), `planner.py` (departure
  options, arrival hours, scoring, labels, best option, strip, worst stretches),
  `checklist.py`. Tests in `backend/tests/` for every rule in section 8, including
  edge cases (missing visibility, exactly 200 m, avoid_night filter, ties).
  Done when `pytest` passes. Explain each rule with a small worked example.

Day 2 — Friday 18 Dec

- **Step 4. First deploy.** `backend/template.yaml` with an HTTP API (CORS `*` for
  now, throttling 10 requests/second, burst 20) and a `health` function. `sam build`,
  `sam deploy --guided` (ask first), call `/health`. Explain SAM, CloudFormation,
  stacks, outputs, CloudWatch logs.
- **Step 5. GetRoute function.** Location Service route → `sample_points` → batches
  of 10. IAM: only `geo-routes:CalculateRoutes` (and `geo-places:ReverseGeocode`
  later). Test it in the cloud with `sam remote invoke` or a test event.
- **Step 6. FetchForecast function + ForecastCache table.** DynamoDB table with
  partition key `pk` (e.g. `live#30.73,76.78#2026-12-29T18` or `replay#...#2023-12-25`),
  TTL attribute `expires_at` (1 hour for live, 30 days for replay). Check the cache
  before calling Open-Meteo. Explain DynamoDB, keys, TTL, BatchGetItem.
- **Step 7. ScoreTrip, Summarize stub, Step Functions, start_trip, get_trip, Trips
  table.** State machine in `backend/statemachine/trip.asl.json` (Standard type)
  with `DefinitionSubstitutions` for function ARNs, a Map state with
  `MaxConcurrency: 5`, `Retry` on Lambda errors, and `Catch` → `MarkFailed`.
  Trips table: partition key `trip_id`, TTL 7 days. Summarize returns the fallback
  text for now. Done when `POST /trips` then `GET /trips/{id}` returns a full result
  **and** she has opened the run in the Step Functions console and seen the graph.
  Explain the 256 KB payload limit and why forecasts live in DynamoDB.
- **Step 8. Web page v1.** `frontend/index.html`, `styles.css`, `app.js`,
  `config.js` (API URL only; no secrets). Trip form (preset cities, start date,
  days, avoid-night toggle, EN/HI), polling with a friendly waiting message,
  **answer card first**, best-day grid (words *and* colours: Safe / Careful /
  Avoid), route strip (a horizontal bar of coloured segments with place names),
  checklist, disclaimer footer. Phone-first layout, large text, high contrast,
  keyboard accessible. Connect Amplify Hosting to the GitHub repo with app folder
  `frontend/`. Done when the live link works on her phone.

Day 3 — Saturday 19 Dec

- **Step 9. Bedrock summary.** Summarize function sends only computed facts
  (best time, label, worst stretches, checklist) to `converse` on
  `apac.amazon.nova-lite-v1:0`, temperature 0.2, asking for JSON `{"en": "...",
  "hi": "..."}`, 3 to 4 sentences each, no new facts. Validate: valid JSON, both
  keys, under 600 characters each, the English text contains the recommended day
  and time, no words like "guaranteed" or "100% safe". On any failure use the
  fallback template (pre-written English and Hindi). Store `source`. Test the
  fallback by forcing an error. IAM: `bedrock:InvokeModel` scoped to the inference
  profile and the Nova Lite foundation model ARNs (check the docs for the exact ARNs).
- **Step 10. Replay mode and backtest.** `mode: "replay"` switches FetchForecast to
  the Historical Forecast API. `backtest/events.csv` columns: `date,hour,place,lat,
  lon,type,observed,source_url,is_control`. **Anushaa fills real rows from IMD press
  releases and news; never invent rows.** `backtest/run_backtest.py` reuses
  `core/risk.py`, computes hit rate and false-alarm rate, and writes
  `frontend/backtest.json`. The page shows the results and a "Replay a past day"
  picker. Done when real measured numbers show on the page.
- **Step 11. Checklist polish and "Listen in Hindi".** `speak` function: Polly
  Kajal, `hi-IN`, neural, MP3, returned as base64; the page plays it. IAM:
  `polly:SynthesizeSpeech` only.
- **Step 12. Evening-before email (cut first if late).** `remind` function creates
  an EventBridge Scheduler one-time schedule (`at(...)`, timezone Asia/Kolkata,
  7 PM the day before departure, `ActionAfterCompletion: DELETE`) targeting
  `recheck`, which re-runs the core pipeline and sends an SES email. SES is in
  sandbox: only verified addresses. Ask before verifying addresses.
- **Step 13. Polish and outside test.** Loading, empty and error states; Hindi
  labels; pin CORS to the Amplify domain; check on a phone; have one person who
  has never seen it plan a trip without help; fix what confused them.
- **Step 14. README and docs.** README: one-line pitch, problem with sources, how
  it works, architecture diagram (Mermaid), AWS services and why, risk rules,
  backtest results (measured), limits, deploy steps (`sam build`, `sam deploy`),
  teardown (`sam delete`), cost note, **AI tools used**, license. Feature freeze
  at 10 PM.

Sunday 20 Dec

- **Step 15. Video, writeup, submit.** Help with the 3-minute script and the
  writeup text (problem, stack, what fought back). Do not add features.

If Anushaa falls behind, propose cuts in this order: Step 12, then the Polly part
of Step 11, then the "any place" search. Never cut tests, replay mode or the
Bedrock fallback.

## 10. Folder layout

```
sardi-safar/
├── CLAUDE.md
├── README.md
├── .gitignore
├── docs/
│   ├── LEARNING_LOG.md        # running study notes, one section per step
│   ├── INTERVIEW_PREP.md      # questions and model answers
│   ├── day1-checks.md         # results of the Step 2 spikes
│   └── architecture.md        # Mermaid diagram + explanation
├── spikes/                    # throwaway check scripts from Step 2
├── backend/
│   ├── template.yaml          # AWS SAM: every AWS resource
│   ├── statemachine/
│   │   └── trip.asl.json      # Step Functions workflow definition
│   ├── src/
│   │   ├── requirements.txt   # boto3 (recent)
│   │   ├── core/              # pure Python, no AWS: the "brain"
│   │   │   ├── geo.py
│   │   │   ├── risk.py
│   │   │   ├── planner.py
│   │   │   ├── checklist.py
│   │   │   ├── weather.py     # Open-Meteo calls (live + historical)
│   │   │   ├── fallback.py    # EN/HI template summaries
│   │   │   └── cities.json
│   │   └── handlers/          # one file per Lambda function
│   │       ├── health.py
│   │       ├── start_trip.py
│   │       ├── get_trip.py
│   │       ├── get_route.py
│   │       ├── fetch_forecast.py
│   │       ├── score_trip.py
│   │       ├── summarize.py
│   │       ├── speak.py
│   │       ├── remind.py
│   │       └── recheck.py
│   └── tests/
│       ├── test_geo.py
│       ├── test_risk.py
│       └── test_planner.py
├── frontend/
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   ├── config.js              # API base URL only
│   ├── cities.json
│   └── backtest.json
└── backtest/
    ├── events.csv
    └── run_backtest.py
```

All functions share one `CodeUri: src/` with different `Handler:` values
(e.g. `handlers/get_route.handler`), so every function can import `core`.

## 11. Definition of done for the whole project

- Live page on Amplify; a Delhi→Manali trip returns a result in under ~15 seconds.
- Step Functions run visible in the console with the Map state fanned out.
- Bedrock summary working live (or the support case documented and the fallback
  shown honestly).
- Replay mode works; backtest numbers on the page are measured, with sources.
- `pytest` passes; README complete; AI tools listed; no secrets in the repo.
- Anushaa can explain every box in the architecture and answer the questions in
  `docs/INTERVIEW_PREP.md` without notes.
