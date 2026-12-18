# Sardi Safar

**A winter road-trip planner for north India: find the safest time to leave, before the fog and snow find you.**

> 🚧 Work in progress for the WeMakeDevs × AWS **Winter Hacks** hackathon (17–20 Dec 2026).
> This README will be completed as features are built. Nothing is listed here until it actually works.

**Team:** Rajai Coders

**Try it live:** https://main.d2j6kr5crptzrl.amplifyapp.com

## What it will do

You enter a trip (for example Delhi to Manali) and a few possible travel days.
Sardi Safar checks the hourly weather forecast every 20 km along the driving route,
for the hour you would reach each point, and suggests the departure time with the
least risk from **dense fog on the plains** and **fresh snow in the hills**.

**The code decides, the AI explains, the person chooses.**

⚠️ Sardi Safar gives a *risk estimate from weather forecasts*. It is **not** live road
status. Always check official police, NHAI and IMD advisories before you travel.

## Tested on real past days

We compared the risk rules with IMD fog reports and news reports of snow (Dec 2025 to Dec 2026).
The days and the scoring were fixed before the first run.

| | Days | High risk shown | Any warning (medium or high) |
| --- | --- | --- | --- |
| Reports of dense fog or heavy snow | 40 | 23 | 38 |
| Days with no dense fog reported | 9 | 1 | 2 |

Limits: the past forecasts were made close to the day, only 2 reports are snow, and all the clear
days are in Delhi. The rows were collected with Claude Code and checked by hand against
their sources. Every row and its source is in `backtest/events.csv`; run it again with
`python backtest/run_backtest.py`.

## Built with

- AWS Lambda, Amazon API Gateway, Amazon Location Service, Amazon DynamoDB, AWS Step Functions, Amazon Polly and AWS Amplify Hosting (more services listed as each one is added and working)
- AWS SAM (Serverless Application Model) for infrastructure
- Python 3.12
- Weather data: [Open-Meteo](https://open-meteo.com/)
- Map drawing: [MapLibre GL JS](https://maplibre.org/) (open source)

## AI tools used

- [Claude Code](https://claude.com/claude-code): coding assistant and tutor

## Status

- [x] Step 0: Setup
- [x] Step 1: Project skeleton
- [x] Step 2: Checks on outside services
- [x] Step 3: Risk rules and trip planner, with tests
- [x] Step 4: First deploy (API Gateway and Lambda)
- [x] Step 5: Driving route in 20 km points
- [x] Step 6: Hourly weather with a DynamoDB cache
- [x] Step 7: Step Functions workflow that plans a full trip
- [x] Step 8: Web page in English and Hindi, live on AWS Amplify
- [x] Step 10: Replay of past days, and a backtest on real reports
- [x] Step 11: Listen to the Hindi summary
- [x] Extra: Route map coloured by risk, and links for travellers
