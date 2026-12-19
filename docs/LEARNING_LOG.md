# Learning Log: Sardi Safar

My running study notes, one section per step. Read this before the demo and interviews.

---

## Step 0: Setup check (Thu 17 Dec 2026)

**What was built**
- Installed the tools: Git, Python 3.12, AWS CLI v2, AWS SAM CLI (VS Code was already there).
- Signed the AWS CLI in with `aws login` and set the default region to `ap-south-1` (Mumbai).
- Created a $5/month AWS Budgets alert (email at 80% actual spend and 100% forecast spend).

**New terms**
- **AWS account:** my own space in Amazon's cloud; everything I create lives there and is billed to it.
- **Region:** the place where AWS keeps my resources. Each region is separate: a Lambda in Mumbai is invisible if the console is set to N. Virginia.
- **IAM (Identity and Access Management):** AWS's system for who can do what.
- **Root user:** the all-powerful owner login of the account. Protect it with MFA.
- **MFA (multi-factor authentication):** a second check (a code from my phone) on top of the password.
- **CLI (Command Line Interface):** a program I control by typing commands.
- **Credentials:** proof of who I am. Temporary credentials expire on their own, which makes them safer.
- **ARN (Amazon Resource Name):** AWS's unique address for anything, e.g. `arn:aws:iam::<account>:root`.
- **AWS Budgets:** emails me when spending passes a limit. It warns; it does **not** stop spending.
- **AWS credits:** promotional money on the account that pays for eligible usage automatically.

**Files touched**
- None in the project yet (`~/.aws/config` on my laptop got the region setting).

**Commands used**
- `winget install --id <package> -e`: install a program with Windows' package manager.
- `aws login`: sign the CLI in through the browser and get temporary credentials.
- `aws configure set region ap-south-1`: make Mumbai the default region for every CLI command.
- `aws configure list`: show which credentials and region the CLI is using (keys are masked).
- `aws sts get-caller-identity`: ask AWS "who am I?" Prints account, user ID and ARN. Changes nothing.
- `aws budgets create-budget ...`: create the $5 budget with its email alerts.

**Interview questions**
1. *Why did you choose ap-south-1?*: It is the closest AWS region to users in north India, so requests are faster; it also has every service the project needs.
2. *Why `aws login` instead of access keys?*: Access keys are permanent until deleted, so a leak is dangerous for a long time. `aws login` gives temporary credentials that expire within hours.
3. *Does an AWS Budget cap your spending?*: No. It is an alarm, not a brake. It emails me so I can find and delete whatever is costing money.

---

## Step 1: Project skeleton (Thu 17 Dec 2026)

**What was built**
- The folder layout from CLAUDE.md, a `.gitignore`, a README stub and these two docs files.
- A Python 3.12 virtual environment in `.venv/`.
- A Git repository with a first commit, pushed to a public GitHub repo.

**New terms**
- **Git:** saves snapshots (commits) of the project so I can see history and undo mistakes.
- **Repository (repo):** a project folder that Git tracks.
- **Commit:** one saved snapshot with a message describing what changed.
- **GitHub:** a website that keeps an online copy of the repo that others can see.
- **Remote / push:** the remote is the GitHub copy; `git push` uploads my new commits to it.
- **`.gitignore`:** a list of files Git must never save (secrets, build output, my venv).
- **Virtual environment (venv):** a private Python install for one project, so packages do not mix.
- **`.gitkeep`:** an empty placeholder file so Git saves an otherwise empty folder.

**Files touched**
- `.gitignore`: keeps secrets, build output and `.venv/` out of Git.
- `README.md`: project pitch, disclaimer, AI tools used, status (stub for now).
- `docs/LEARNING_LOG.md`: this study notebook.
- `docs/INTERVIEW_PREP.md`: questions and model answers for judges and interviews.
- `<folder>/.gitkeep`: placeholders so the empty folders appear on GitHub.

**Commands used**
- `python -m venv .venv`: create the virtual environment (run with the Python 3.12 path).
- `.\.venv\Scripts\Activate.ps1`: switch this PowerShell window to the project's Python 3.12.
- `git init`: turn the folder into a Git repository.
- `git add .`: choose all changed files (except ignored ones) for the next commit.
- `git commit -m "..."`: save the snapshot with a message.
- `git push`: upload commits to GitHub.

**Interview questions**
1. *Why is `.venv/` in `.gitignore`?*: It is large and specific to my laptop. Anyone can rebuild it from `requirements.txt`, so only the recipe goes in Git, not the result.
2. *Why commit small and often?*: Each commit is easy to understand and undo, and the history proves the work was done during the hackathon.
3. *How do you keep secrets out of a public repo?*: Credentials stay in `~/.aws` on my laptop (via `aws login`), never in code. `.gitignore` blocks `.env`, `*.pem` and `*.key`, and I check `git status` before every commit.

---

## Step 2: Day-1 checks (Fri 18 Dec 2026)

**What was built**
- Six small scripts that test every outside service before we build on it.
- `cities.json`: coordinates for 21 preset places, looked up with AWS.
- Results: route, cities, live weather and Polly work; past weather works for last winter only; Bedrock is blocked.

**New terms**
- **Spike:** a quick experiment that answers one question; not part of the final app.
- **API:** a way for one program to ask another for something.
- **boto3:** the official Python package for talking to AWS.
- **Client:** the boto3 object for one AWS service, e.g. `boto3.client("polly")`.
- **Geocoding:** turning a place name into coordinates.
- **LineString:** a list of points that draws the road on a map.
- **Amazon Bedrock:** AWS's service for using AI models without running them.
- **Amazon Polly:** AWS's service that turns text into speech.
- **Quota:** a limit AWS sets on how much of a service an account can use.
- **Timeout:** how long to wait before giving up.

**Files touched**
- `backend/src/requirements.txt`: packages Lambda needs (boto3).
- `backend/requirements-dev.txt`: extra packages for my laptop only.
- `spikes/check_bedrock.py`: asks the AI model for one sentence.
- `spikes/check_route.py`: gets the Delhi to Manali route.
- `spikes/make_cities.py`: looks up the preset cities and saves them.
- `spikes/check_forecast.py`: checks the live forecast has the values we need.
- `spikes/check_history.py`: checks past forecasts for replay mode.
- `spikes/check_polly.py`: saves one spoken Hindi sentence.
- `backend/src/core/cities.json`, `frontend/cities.json`: the saved cities.
- `docs/day1-checks.md`: results and decisions.

**Commands used**
- `pip install -r backend/requirements-dev.txt`: install every package on the list.
- `python spikes/<name>.py`: run one check.

**Interview questions**
1. *Why write spikes before the app?*: They show early what is blocked or wrong. Mine found a blocked Bedrock account and a whole winter of placeholder visibility data.
2. *How did you know the old visibility data was not real?*: It was 24,140 m for every hour of a month. Real visibility changes from hour to hour.
3. *What happens if Bedrock stays blocked?*: The app still works. Python computes the risk, and a pre-written English and Hindi template replaces the AI summary.

---

## Step 3: The brain (Fri 18 Dec 2026)

**What was built**
- Plain Python rules that grade fog and snow, score every departure time and pick the best one.
- 84 tests that check every rule, including the exact edges (such as 199 m and 200 m visibility).
- Tried on real data: for a Delhi to Manali trip on 30 Dec 2025, it says avoid 6 and 8 AM (dense fog) and leave at 10 AM.

**New terms**
- **Pure function:** its answer depends only on its inputs, so it is easy to test.
- **Unit test:** a small piece of code that checks one rule gives the right answer.
- **pytest:** the tool that finds and runs all the tests.
- **Haversine:** the formula for distance between two points on a round Earth.
- **Dew point:** the temperature at which air becomes full of water. Close to the air temperature means damp air and likely fog.
- **ETA:** estimated time of arrival.
- **Edge case:** an unusual or borderline input where bugs often hide.

**Files touched**
- `backend/src/core/geo.py`: measures distance and keeps one road point every 20 km.
- `backend/src/core/risk.py`: grades fog and snow from 0 to 3.
- `backend/src/core/checklist.py`: chooses packing and safety advice.
- `backend/src/core/planner.py`: scores every departure and builds the result.
- `backend/tests/test_*.py`: tests for each of those files.
- `backend/pytest.ini`: tells pytest where the code and tests are.

**Commands used**
- `cd backend` then `..\.venv\Scripts\python.exe -m pytest -q`: run every test.

**Interview questions**
1. *How is a departure time scored?*: Each road point gets a risk level at the hour I would reach it. Levels 0 to 3 cost 0, 1, 3 and 10, times 20 km. The lowest total wins, and a tie goes to the earliest departure.
2. *Why keep this code free of AWS?*: It can be tested in under a second on a laptop, and the same code runs in Lambda, replay mode and the backtest.
3. *What happens if the forecast is missing for part of the drive?*: That departure is dropped. Calling it "Safe" without data would be dangerous.

---

## Step 4: First deploy (Fri 18 Dec 2026)

**What was built**
- A `/health` address on the internet that replies "ok", running on AWS Lambda.
- One template file that describes every AWS resource, and saved deploy settings.
- Checked live: status 200, throttling at 10 requests per second, and logs in CloudWatch.

**New terms**
- **Lambda function:** a small piece of code AWS runs when something calls it; no server to manage.
- **API Gateway:** the front door that gives my code a web address.
- **SAM (Serverless Application Model):** AWS's open-source tool that builds and deploys from one file.
- **CloudFormation:** the AWS service that creates everything in the template as one group.
- **Stack:** that group of resources. I can update or delete it as one thing.
- **Output:** a value the stack prints after a deploy, such as the API address.
- **IAM role:** the permissions a Lambda function has. This one can only write logs.
- **CloudWatch Logs:** where AWS keeps what my code prints.
- **Cold start:** the extra time when AWS prepares a function that has not run recently.
- **CORS:** the rule for which websites may call my API from a browser.
- **Throttling:** a limit on requests per second.
- **S3 bucket:** file storage; SAM uploads my packaged code there.

**Files touched**
- `backend/src/handlers/health.py`: replies "ok".
- `backend/template.yaml`: describes every AWS resource.
- `backend/samconfig.toml`: saved deploy settings.
- `backend/tests/test_health.py`: tests the reply.

**Commands used**
- `sam validate --lint`: check the template for mistakes.
- `sam build`: package the code and its Python packages.
- `sam deploy`: create or update everything in AWS.
- `sam logs --stack-name sardi-safar`: read the logs.
- `sam delete`: remove the stack (do not run this before the judging is over).

**Interview questions**
1. *What happens when someone opens /health?*: API Gateway receives the request and calls the Lambda function. The function returns JSON, and API Gateway sends it back.
2. *Why describe resources in a template instead of clicking in the console?*: It is repeatable, saved in Git, and can be deployed or deleted with one command.
3. *What is a cold start?*: If a function has not run recently, AWS first has to prepare it. My first call took about 0.9 seconds in total and the second about 0.1.

---

## Step 5: Route function (Fri 18 Dec 2026)

**What was built**
- A Lambda that gets the driving route from Amazon Location Service and cuts it into 20 km points, in batches of 10.
- Its own IAM role with one AWS permission: `geo-routes:CalculateRoutes` (plus writing logs).
- Run in the cloud: Delhi to Manali gives 519 km and 27 points; an unknown city gives a clear error.

**New terms**
- **Amazon Location Service:** AWS's maps service, for routes and place names.
- **IAM policy:** a list of exactly what a function may do.
- **Least privilege:** give only the permissions that are needed.
- **Invoke:** to run a Lambda function.
- **Mock (or fake):** a stand-in for a real service, so tests are fast, free and offline.
- **Batch:** a small group of items handled together.

**Files touched**
- `backend/src/core/cities.py`: finds a preset city by its id.
- `backend/src/handlers/get_route.py`: the route Lambda.
- `backend/tests/test_get_route.py`: tests it with a fake map service.
- `backend/template.yaml`: adds the function and its permission.

**Commands used**
- `sam build` then `sam deploy`: package and update the stack. Only changed resources are touched.
- `aws lambda invoke --function-name <name> --payload <json> out.json`: run a function in the cloud.

**Interview questions**
1. *Why does each function have its own role?*: If one function is misused, it can only do its own small job. The route function cannot read data or send email.
2. *Why create the boto3 client outside the handler?*: Lambda keeps the program in memory between calls, so the client and its connection are reused and later calls are faster.
3. *Why split the points into batches?*: The workflow can fetch weather for several batches at the same time, which makes the app faster.

---

## Step 6: Weather function and ForecastCache table (Fri 18 Dec 2026)

**What was built**
- A Lambda that gets hourly weather for up to 10 points from Open-Meteo, live or from the past.
- A DynamoDB table that keeps live forecasts for 1 hour and replay forecasts for 30 days.
- Measured in the cloud for Delhi to Manali (27 points, 3 batches at once): 2.87 s the first time, 0.05 s from the cache.

**New terms**
- **DynamoDB:** AWS's fast key-value database. I look up an item by its key.
- **Partition key:** the key that finds an item. Ours is `pk`, e.g. `live#28.63,77.22#2026-12-19#2026-12-22`.
- **Cache:** a saved copy, so we do not have to ask again.
- **TTL (time to live):** the time after which DynamoDB deletes an item by itself. It can be late, so my code checks the time too.
- **BatchGetItem:** reads up to 100 items in one request.
- **Consistent read:** a read that always sees the newest saved data.
- **On-demand (PAY_PER_REQUEST):** pay per read and write, with no fixed cost.

**Files touched**
- `backend/src/core/weather.py`: asks Open-Meteo for the weather.
- `backend/src/forecast_cache.py`: reads and saves forecasts in DynamoDB.
- `backend/src/handlers/fetch_forecast.py`: the Lambda that joins the two.
- `backend/tests/test_weather.py`, `backend/tests/test_fetch_forecast.py`: tests with fake weather and a fake database.
- `backend/template.yaml`: adds the table, the function and its permissions.

**Commands used**
- `sam build` then `sam deploy`: package and update the stack.

**Interview questions**
1. *Why store forecasts in DynamoDB instead of passing them through the workflow?*: Step Functions carries at most 256 KB between steps. Lucknow to Srinagar has 65 points at about 8 KB each for 5 days, roughly 520 KB. So only the keys travel.
2. *Why check the expiry time in code when TTL exists?*: DynamoDB can delete expired items days late. The check makes sure I never use an old forecast.
3. *Why keep live forecasts for only 1 hour?*: Forecasts are updated during the day. Past weather does not change, so replay data can stay for 30 days.

---

## Step 7: The workflow (Fri 18 Dec 2026)

**What was built**
- A Step Functions workflow that gets the route, fetches weather for several batches at once, scores every departure and writes a summary.
- `POST /trips` starts a trip and replies at once; `GET /trips/{id}` says whether it is ready.
- Measured from my laptop: Delhi to Manali took 2.4 to 2.5 s, and Lucknow to Srinagar (65 points, 5 days) took 3.5 s, when the functions were already warm. Just after a deploy (cold start) they took 8 to 9 s.

**New terms**
- **Step Functions:** AWS's service for running steps in order, with retries and a live diagram.
- **State machine:** the workflow's definition: each step and what comes next.
- **Execution:** one run of the workflow. Ours is named after the trip id.
- **Map state:** does the same job for many items at the same time (up to 5 batches for us).
- **Retry / Catch:** try again after a temporary problem / where to go if it still fails.
- **Polling:** asking again every couple of seconds until the answer is ready.
- **Asynchronous:** reply now, do the work in the background.
- **Status codes:** 202 = accepted and working on it, 400 = wrong input, 404 = not found.

**Files touched**
- `backend/statemachine/trip.asl.json`: the workflow.
- `backend/src/handlers/start_trip.py`: checks the request and starts the workflow.
- `backend/src/handlers/score_trip.py`: runs the planner on the saved weather and saves the result.
- `backend/src/handlers/summarize.py`: writes the summary (pre-written text for now).
- `backend/src/handlers/get_trip.py`: returns the status and result.
- `backend/src/core/trip_request.py`: checks what visitors send.
- `backend/src/core/fallback.py`: English and Hindi template summaries.
- `backend/src/trip_store.py`: saves and reads trips in DynamoDB.
- `backend/src/place_names.py`: turns coordinates into place names.
- `backend/src/web.py`: builds web replies.
- `backend/src/core/planner.py`: fixed the hours of risky stretches.

**What went wrong and how it was fixed**
- A result said "dense fog, 12 AM-11 PM", because two separate foggy spells were joined. `hours_around()` now keeps only one spell.

**Interview questions**
1. *Why reply before the trip is ready?*: Planning takes a few seconds and depends on other services. Replying at once keeps the page responsive, and the workflow can retry in the background.
2. *Why Step Functions instead of one big Lambda?*: Each step is small, has its own permissions and retries, batches run at the same time, and I can see exactly where a run failed.
3. *What happens if Open-Meteo is down?*: The step is retried up to 3 times. If it still fails, the trip is marked FAILED and the page shows a friendly message.

---

## Step 8: Web page v1 (Fri 18 Dec 2026)

**What was built**
- A phone-first page in English and Hindi: trip form, answer card, departure times, road strip, riskiest stretches, checklist and disclaimer.
- It calls the live API, asks every 2 seconds until the plan is ready, and shows clear messages when something fails.
- The page is online with AWS Amplify Hosting: https://main.d2j6kr5crptzrl.amplifyapp.com

**New terms**
- **HTML / CSS / JavaScript:** what is on the page / how it looks / what it does.
- **`fetch`:** how JavaScript calls an API from the browser.
- **`async` / `await`:** wait for a slow job without freezing the page.
- **DOM:** the browser's live version of the page, which JavaScript can change.
- **Phone-first (responsive):** designed for a small screen, then stretched for bigger ones.
- **Accessibility:** making the page work for everyone, including people who use a keyboard or a screen reader.
- **Amplify Hosting:** AWS's service for publishing websites. It can follow a GitHub repo, or take a direct upload as we do.

**Files touched**
- `frontend/index.html`: the parts of the page.
- `frontend/styles.css`: colours, sizes and layout.
- `frontend/strings.js`: every word in English and Hindi.
- `frontend/app.js`: sends the trip, waits, and shows the result.
- `frontend/config.js`: the address of the API.
- `scripts/publish_frontend.py`: uploads the page to Amplify.

**Commands used**
- `python -m http.server 5500 --directory frontend`: open the page on my laptop at http://localhost:5500.
- `python scripts/publish_frontend.py`: put the newest page online.

**Interview questions**
1. *How does the page know when the plan is ready?*: It asks `GET /trips/{id}` every 2 seconds until the status is DONE or FAILED. It forgives a few bad replies and gives up after 90 seconds.
2. *Why show words as well as colours?*: Some people cannot tell red from green, and sunlight washes out colours. Every result has a word and a symbol too.
3. *Why use textContent instead of innerHTML?*: Text from an API could contain code. `textContent` always shows it as plain text, so it can never run.

---

## Extra: Route map and traveller links (Fri 18 Dec 2026)

**What was built**
- A map of the road, coloured by fog and snow risk. Tapping a dot shows the arrival hour, risk and temperature.
- Links to Google Maps, hotels, places to visit and WhatsApp, plus emergency numbers.
- If the map cannot load, it hides and the rest of the page still works.

**New terms**
- **Map tile:** a small square piece of a map. The browser loads only the squares on screen.
- **MapLibre:** a free, open-source JavaScript library that draws interactive maps.
- **API key:** a code that lets a page use a service. Ours is visible to visitors, so it only allows map tiles, only for our page's address.
- **Referer:** the address of the page a request came from. It can be faked, so it is a limit and not a lock.

**Files touched**
- `frontend/map.js`: loads and draws the map.
- `backend/src/core/geo.py`: `outline()` cuts the road to at most 500 points for drawing.
- `backend/template.yaml`: creates the map key.
- `scripts/publish_frontend.py`: fetches the key into `frontend/map-key.js`, which Git ignores.

**Commands used**
- `sam build` and `sam deploy`: update AWS. `python scripts/publish_frontend.py`: update the page.

**Interview questions**
1. *Is it safe that visitors can see the map key?*: Web map keys are always visible. Ours can only load map tiles, refuses requests from other sites' addresses, and expires on 31 March 2027.
2. *Why send 500 road points and not all of them?*: The full road has thousands. 500 looks the same on a phone and loads faster.
3. *What happens if the map service is down?*: The map section hides. The answer does not depend on it.

---

## Day 2 recap (covers Thu 17 and Fri 18 Dec 2026)

**The architecture in 5 lines**
1. The page on Amplify sends a trip to API Gateway, and `start_trip` starts a Step Functions run.
2. `get_route` asks Amazon Location for the road and cuts it into 20 km points.
3. A Map state runs `fetch_forecast` for up to 5 batches at a time, and caches the weather in DynamoDB.
4. `score_trip` applies the risk rules to every departure time and saves the result. `summarize` adds the English and Hindi text (a fixed template for now).
5. The page asks `get_trip` every 2 seconds until the status is DONE, then shows the answer and the map.

**What each folder holds**
- `backend/src/core/`: the rules, mostly plain Python. `backend/src/handlers/`: one file per Lambda function.
- `backend/statemachine/`: the workflow. `backend/tests/`: 180 tests.
- `frontend/`: the page. `scripts/`: the publish script. `spikes/`: early checks. `docs/`: these notes.

**Likely questions**
1. *Why store forecasts in DynamoDB?*: Step Functions passes at most 256 KB between steps, and it also gives us a cache.
2. *Does AI decide the best time?*: No. Python rules compute every risk. AI will only word the summary.
3. *Why check the weather at the arrival hour?*: Fog at 6 AM does not matter at a place you reach at noon.
4. *How do you limit cost and abuse?*: The API is throttled, data expires, and there is a budget alert.
5. *What is the biggest limit?*: It is an estimate from forecasts, not live road status, and the page says so.

---

## Extra: New page design and backtest sources (Fri 18 Dec 2026)

**What was built**
- A new look: a title over foggy hills, matching cards, and two columns on a laptop.
- A "How it works" section in three steps, for people who have never seen the app.
- `backtest/candidates.csv`: 49 sourced days (38 fog, 2 snow, 9 clear) to check by hand before the backtest.

**New terms**
- **CSS grid:** a way to lay out a page in rows and columns.
- **Media query:** a CSS rule that applies only at some screen sizes, such as two columns on a laptop.
- **Control day:** a day without the problem. It shows whether the app raises false alarms.

**Files touched**
- `frontend/index.html`, `styles.css`, `app.js`, `strings.js`: the new design and its words.
- `backtest/candidates.csv`: the days to check. Rows move to `events.csv` only after they are checked.

**What went wrong and how it was fixed**
- A script that edited the stylesheet cut out its middle, and the page lost its styling. The browser check caught it, and the missing part came back from Git.

**Interview questions**
1. *How did you choose the backtest days?*: I took every matching reading for our cities from a set of IMD reports, before looking at what the app says. That avoids picking only the days where it does well.
2. *What are the limits of this data?*: IMD's daily reports cover the 24 hours up to 8:30 AM, not one exact hour. The clear days are all in Delhi and mean "no dense fog was listed".
3. *How does one page fit phones and laptops?*: The cards stack in one column, and a media query switches to two columns on wider screens.

---

## Step 10, part 1: Replay mode and the backtest tools (Fri 18 Dec 2026)

Step 9 (Bedrock) is waiting: AWS still answers "Operation not allowed". The fixed summary is used meanwhile.

**What was built**
- The page can replay a past day, with a yellow note saying it is not for planning a trip now.
- `backtest/run_backtest.py` compares our risk rules with checked reports of real fog and snow.
- The page has a place for the measured results.

**New terms**
- **Backtest:** testing rules on past days where we already know what happened.
- **Hit rate:** out of the days with real danger, how many we warned about.
- **False alarm:** a warning on a day with no danger.

**Scoring rules, fixed before the first run**
- Only rows checked against their source are used.
- IMD's daily reports count the 24 hours up to 8:30 AM. Other sources count the whole day.
- We take the highest level in that time. "High" is level 3, and "any warning" is level 2 or 3. Both are shown.

**Files touched**
- `backtest/run_backtest.py`: scores the days. `backend/tests/test_backtest.py`: 9 tests for it.
- `frontend/index.html`, `app.js`, `strings.js`, `styles.css`: the replay choice and the results box.
- `frontend/backtest.json`: the results. Empty for now.

**Commands used**
- `python backtest/run_backtest.py`: score the checked days.
- `pytest`: run all 189 tests.

**Interview questions**
1. *Why reuse `risk.py` in the backtest?*: It tests the same rules the app uses. A copy could drift and prove nothing.
2. *Why fix the scoring rules first?*: If I changed them after seeing the results, I could make any number look good.
3. *Is this a perfect test?*: No. It uses past forecasts from one weather service and a small number of days, and the reports do not give an exact hour.

---

## Step 10, part 2: The backtest results (Fri 18 Dec 2026)

Claude Code collected the 49 rows and checked them against the source text before the run. Afterwards Anushaa checked 6 of the 10 sources by hand and Aditya checked the other 4 (see `checked_by`). No row, rule or scoring was changed after the results.

| | Days | High risk shown | Any warning (medium or high) |
| --- | --- | --- | --- |
| Reports of dense fog or heavy snow | 40 | 23 (58%) | 38 (95%) |
| Days with no dense fog reported | 9 | 1 | 2 |

**What this means**
- The app gave some warning for 38 of 40 reports, but called only 23 of them high risk. It often says "Careful" when the fog turns out to be dense.
- It missed two: Delhi on 24 Dec 2025 and Ambala on 4 Dec 2026.

**Limits**
- The past forecasts were made close to the day. Forecasts several days ahead are less certain.
- Only 2 of the 40 reports are snow, and all 9 clear days are in Delhi.
- IMD's daily reports do not give an exact hour, and many rows come from the same foggy spells.

**Interview questions**
1. *Is 95% your accuracy?*: No. It is the share of danger reports where we gave at least a medium warning. High risk was shown for 58%, and false alarms are counted separately.
2. *Why not tune the rules to score higher?*: I would be fitting them to the same days I test on. The number would look better and mean less.

---

## Step 11: Listen in Hindi (Fri 18 Dec 2026)

**What was built**
- A button that reads the trip's Hindi summary aloud with Amazon Polly.
- Places along the road, such as Karnal and Mandi, now appear in Hindi in the summary.

**New terms**
- **Amazon Polly:** AWS's service that turns text into speech. We use the neural voice Kajal.
- **Base64:** a way to write sound or pictures as plain letters, so they fit inside JSON.

**Files touched**
- `backend/src/handlers/speak.py`: finds the trip, sends its summary to Polly and returns the sound.
- `backend/tests/test_speak.py`: 6 tests with a fake Polly.
- `backend/template.yaml`: the new function, its address and its two permissions.
- `backend/src/core/fallback.py`: more Hindi place names.
- `frontend/`: the button, the player and their words.

**Interview questions**
1. *Why does the page send only the trip id, and not the text?*: If anyone could send text, strangers could use our Polly account for free. We only read summaries we saved ourselves.
2. *What if Polly fails?*: The visitor sees a short message and can still read the summary. The technical reason goes to the logs.
3. *Why show a player after loading?*: Some phones block sound that starts by itself, so there must be a play button.

---

## Step 13, part 1: More cities and a safer API (Sat 19 Dec 2026)

**What was built**
- 27 more cities, so the form now has 48. They are grouped into Plains and Hills.
- Browsers now let only our own page use the API.

**New terms**
- **Geocoding:** turning a place name into map coordinates. Amazon Location does this for us.
- **CORS:** the rule that tells browsers which websites may call an API. It does not stop scripts, so we also limit the number of requests.

**Files touched**
- `spikes/make_cities.py`: the list of cities, and which ones are in the hills.
- `backend/src/core/cities.json` and `frontend/cities.json`: the saved locations.
- `frontend/app.js` and `frontend/strings.js`: the grouped menu and the Hindi names.
- `backend/src/core/fallback.py`: Hindi names for the summary.
- `backend/template.yaml`: the websites allowed by CORS.

**What fought back**
- "Kasol" first matched a village in Bilaspur district, not the one near Kullu. We now search for it close to Kullu. A wrong match would have given the weather for the wrong valley.

**Interview questions**
1. *How do you know the city locations are right?*: They come from Amazon Location. We read every matched name, which is how we found the wrong Kasol, and tested a driving route from Delhi to each new city.
2. *Does CORS make the API private?*: No. Only browsers follow it. A script can still call the API, so we use request limits as well.

### Testing the live site with many trips at once

- **What happened:** 6 trips started together, and some requests got a 503 ("Service Unavailable").
- **Why:** this new AWS account can run only 10 Lambda functions at the same moment. One trip can use several at once, because weather for different points is fetched in parallel.
- **What we did:** the page now tries up to 4 times to start a trip when AWS is busy. Step Functions was already retrying its own steps.
- **New term, concurrency:** how many copies of your functions run at the same moment.
- **Interview question:** *What happens if many people use the app together?* It slows down and retries first. To serve more people we would ask AWS for a higher Lambda limit.

---

## Step 14: README and architecture (Sat 19 Dec 2026)

**What was built**
- A full README: the problem, how the app works, the AWS services, test results, limits and setup steps.
- `docs/architecture.md`: two diagrams, one trip step by step, and the reason for each design choice.
- `LICENSE`: the MIT License, which lets others reuse the code if they keep our notice.

**New terms**
- **Mermaid:** a way to write a diagram as text. GitHub draws it as a picture.
- **Open-source license:** tells people what they may do with our code.

**Interview questions**
1. *Why does the README say Bedrock is not working?* Because it is not. The page also tells visitors that no AI wrote the summary.
2. *Where does the accident figure come from?* From a news report on the road ministry's 2025 report. We say so, because we could not open the ministry's own document.

---

## Day 3 recap (Sat 19 Dec 2026)

**The app in 5 lines**
1. The page sends a trip to API Gateway, and a Lambda function starts a Step Functions run.
2. The run gets the route from Amazon Location and keeps a point every 20 km.
3. It gets the hourly weather from Open-Meteo and stores it in DynamoDB.
4. Plain Python rules score every departure time and choose the one with the lowest risk.
5. The page shows the answer in English or Hindi, and Amazon Polly can read the Hindi aloud.

**What each folder holds**
- `backend/`: the rules, the Lambda functions, the workflow and the tests.
- `frontend/`: the web page. `backtest/`: the past days and their sources. `docs/`: notes and architecture.

**5 likely questions**
1. *Why Step Functions?* Steps retry alone, weather is fetched in parallel, and I can see every run.
2. *Why DynamoDB for forecasts?* Step Functions passes at most 256 KB between steps, and forecasts can be bigger.
3. *How do you know it works?* It warned on 38 of 40 reported fog or snow days, but also on 2 of 9 clear ones. The sample is small.
4. *What breaks if 100 people use it?* This new account runs 10 Lambda functions at once. The app retries, and we asked AWS for more.
5. *Where is the AI?* Claude Code helped us build it. The app itself uses rules, because a safety answer should be easy to check.

---

## Step 13, part 2: Fixes after reviewing it like a judge (Sat 19 Dec 2026)

- **Map:** the road now shows almost at once. Before, it waited for every background picture.
- **Heading:** when every time is "Avoid", the sign turns red and says "Least risky", not "Best time".
- **Hindi:** many more places along the road now have Hindi names, and a test checks that the page and the summary use the same list.
- **README:** real screenshots, a one-minute way to try the app, and what fought back.

**Interview question:** *Tell me about a problem you found by testing.* The app called 10 AM the "Best time" on a day when every time was dangerous. The rules were right but the words were not, and in a safety app the words matter as much.

### A change to how the best time is chosen

- **Before:** the lowest score won. 20 km of dense fog scores 200 and 80 km of moderate fog scores 240, so the app could pick an "Avoid" time over a "Careful" one.
- **Now:** the safest label wins first, then the lowest score, then the earliest time.
- **Backtest:** not affected, because it tests the fog and snow levels and not how a time is chosen.
- **Interview question:** *Why compare labels before scores?* A short dangerous stretch is worse than a longer mild one, and adding up numbers can hide that.

---

## Step 15, part 1: Video script (Sat 19 Dec 2026)

- `docs/video-script.md` has what to say, what to show, and checklists for recording and uploading.
- Judges count only what the video shows, so every AWS service we use is shown or named in it.
- Bedrock: every Amazon model we tried, in four regions, was refused for this account. We finish with the fixed summary text, and the page says so.

---

## Step 15, part 2: The demo video (Sun 20 Dec 2026)

- The voice was made first, sentence by sentence. Then each picture was timed to fit the sentence it belongs to.
- The app, the workflow run and the tables in the video are all real. The AWS account number is covered.
- **Generative voice:** a newer kind of Polly voice that sounds more like a person talking. It is not offered in Mumbai, so the video's voice was made in us-east-1. The app itself still uses the neural voice in Mumbai.

**Interview question:** *Why was one service used in another region?* Not every AWS region has every feature. Making the video's voice is a one-time job, so the longer distance does not matter.
