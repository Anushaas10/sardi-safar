# Interview Prep: Sardi Safar

Questions a judge or an Amazon interviewer might ask, with short model answers.
Practise saying these out loud without notes.

## AWS basics

**Q: Which AWS region does the project use, and why?**
A: ap-south-1 (Mumbai). It is the closest region to north Indian users, so it is fastest, and it has all the services we need. Resources live in one region; the console must be set to Mumbai to see them.

**Q: How does your laptop authenticate to AWS?**
A: With `aws login`, which signs in through the browser and gives the CLI temporary credentials that expire within hours. No long-lived access keys exist, so nothing can leak from the repo.

**Q: How do you avoid a surprise AWS bill?**
A: An AWS Budgets alert at $5/month emails me at 80% of actual spend and when the forecast passes $5. It does not stop spending, so I also tear down the stack with `sam delete` when I am done.

## Git and project hygiene

**Q: How do you make sure no secrets end up on GitHub?**
A: Credentials never go in code or config files. `.gitignore` blocks `.env`, `*.pem`, `*.key` and build folders, and I review `git status` before each commit.

**Q: Why is the virtual environment not in the repo?**
A: It is big and laptop-specific. The repo keeps `requirements.txt` (the recipe), and anyone can rebuild the environment from it.

## Data and outside services

**Q: How did you check your weather data was trustworthy?**
A: I looked at a full month, not one value. Visibility for winter 2023-24 was 24,140 m every hour, which is a placeholder, so I only use last winter for replay and the backtest.

**Q: What does your app do if the AI model is unavailable?**
A: It still gives a full answer. Python computes every risk, and a pre-written English and Hindi template replaces the summary.

**Q: A lookup service returned a confident but wrong place. What did you do?**
A: AWS matched "Solang Valley" to a road in another town with a 0.97 score. I added a search hint near Manali and a check that the matched name contains the city name.

## The risk rules

**Q: How does the app choose the best departure time?**
A: It compares departures every 2 hours. For each one it works out when I reach every 20 km point, grades fog and snow at that hour, and adds up the penalties. The lowest score wins; a tie goes to the earliest time.

**Q: Why does high risk cost 10 but medium only 3?**
A: So a short stretch of dense fog counts more than a longer stretch of moderate fog. One high-risk point costs more than three medium ones.

**Q: Why use a backup fog signal?**
A: Visibility forecasts can miss fog. If the air is damp (temperature within 1 degree of the dew point), calm (10 km/h or less) and it is between 21:00 and 10:00, I treat fog as at least medium.

## Deploying on AWS

**Q: Why Lambda instead of a server?**
A: People plan trips now and then, not all day. Lambda runs only when called, so I pay almost nothing when nobody is using it, and I have no server to maintain.

**Q: How is your infrastructure managed?**
A: Everything is in one AWS SAM template. `sam deploy` turns it into a CloudFormation stack, so I can recreate or remove the whole backend with one command.

**Q: How do you protect a public API with no login?**
A: API Gateway throttles it to 10 requests per second with a burst of 20, and a budget alert emails me if costs rise.

**Q: What does least privilege look like in your project?**
A: Each Lambda function has its own role. The route function may call `geo-routes:CalculateRoutes` and write logs, and nothing else.

**Q: How do you test code that calls AWS?**
A: Unit tests use a fake client, so they are fast, free and can create rare cases such as "no route found". Then I run the real function in the cloud.

## Weather data and DynamoDB

**Q: Why do forecasts go into DynamoDB instead of through the workflow?**
A: Step Functions carries at most 256 KB between steps. A 65-point trip over 5 days is roughly 520 KB of weather, so I store it in DynamoDB and pass only the keys.

**Q: What did caching give you?**
A: For Delhi to Manali, fetching the weather took 2.87 seconds the first time and 0.05 seconds from the cache. It also means fewer requests to a free weather service.

**Q: Why DynamoDB and not a SQL database?**
A: I only ever look up items by key, which is what DynamoDB does best. It has no server to run, no fixed cost, and deletes old items with TTL.

## The workflow

**Q: Walk me through one request.**
A: The page sends the trip to API Gateway. A Lambda checks it, saves it as RUNNING and starts a Step Functions run. The run gets the route, fetches weather for several batches at once, scores every departure and writes a summary. The page asks every 2 seconds until the status is DONE.

**Q: Why Step Functions instead of one big Lambda?**
A: Each step is small, with its own permissions and retries. Batches run at the same time, and the console shows exactly where a run failed.

**Q: Why do you not retry every error?**
A: A network problem may fix itself, so it is worth retrying. Wrong input will not, so a ValueError fails at once with a clear message.

**Q: Tell me about a bug you found.**
A: A result said "dense fog, 12 AM to 11 PM". The code had joined a morning and a night spell into one range. I changed it to report a single spell and added a test.

## The web page

**Q: Why plain HTML, CSS and JavaScript instead of React?**
A: The page has one form and one result. Plain files need no build step, load fast, and I can explain every line.

**Q: How does the page get the result?**
A: It sends the trip, gets an id back, then asks every 2 seconds until the status is DONE. A few failed replies are forgiven, because phone connections drop.

**Q: How did you make the page accessible?**
A: Large text, strong contrast, keyboard focus outlines, screen-reader messages, and a word and symbol next to every colour. It also works fully in Hindi.

**Q: How does the map work, and what if it fails?**
A: Amazon Location supplies the map tiles and MapLibre draws the route on top, coloured by risk. If anything fails, the map hides and the answer still shows.

**Q: Your map key is visible in the browser. Is that a problem?**
A: Web map keys always are. Mine only loads map tiles, checks the page's address, and expires. The address check can be faked, so I also have a budget alert.

## The backtest

**Q: How do you know the app works?**
A: I compare its rules with real IMD fog reports and news reports of snow. I chose the days and the scoring before seeing any result, and I show false alarms next to the hits.

**Q: What did the backtest show?**
A: On 40 reports of dense fog or heavy snow, the rules gave a warning for 38 and high risk for 23. On 9 days with no dense fog reported, they warned on 2. The past forecasts were made close to the day, so planning further ahead will be less accurate.
