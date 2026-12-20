# Sardi Safar: find the safest time to leave, before the fog and snow find you

**Rajai Coders** (Anushaa Singh and Aditya) · [Demo video](https://youtu.be/LqeycXhh7iw) · [Live app](https://main.d2j6kr5crptzrl.amplifyapp.com) · [Code](https://github.com/Anushaas10/sardi-safar)

![Delhi to Manali on 30 December 2025: 10 AM is Safe, 6 AM and 8 AM are Avoid](https://raw.githubusercontent.com/Anushaas10/sardi-safar/main/docs/images/answer.jpg)

## The question no weather app answers

A family in Delhi is packed for Manali. They want to leave at 6 AM, to beat the traffic. Should they?

A weather app tells them it is foggy in Delhi now. It does not tell them if the fog will still be there when **they**
reach Ambala, or if leaving four hours later would avoid it. That gap matters: fog and mist were linked to 17,015 road
deaths in India in 2025, according to a
[news report](https://www.dynamitenews.com/national/india-road-accident-deaths-2025-21-deaths-every-hour) on the road
ministry's data.

## What we built

Sardi Safar answers in one line: **the best time to leave.** Pick two of 48 places and up to 5 days. It checks the
forecast every 20 km along the road, **for the hour you would reach each point**, and compares every departure time.

On 30 December 2025, a real foggy day, it marks 6 AM and 8 AM as **Avoid** and 10 AM as **Safe**. Same road, same day,
four hours later.

- It plans coming trips on live forecasts, and replays past days so anyone can check it against what happened.
- It shows a map coloured by risk, the riskiest stretches and a checklist.
- The whole page works in Hindi, and it can read the answer aloud, for the parent who would rather listen.
- When every time is dangerous, the sign turns red and says so.

| The risk along the road | The same app in Hindi, on a phone |
| --- | --- |
| <img src="https://raw.githubusercontent.com/Anushaas10/sardi-safar/main/docs/images/map.jpg" alt="Jammu to Srinagar on 23 January 2026, with the road coloured by risk" width="520"> | <img src="https://raw.githubusercontent.com/Anushaas10/sardi-safar/main/docs/images/hindi-phone.jpg" alt="The Delhi to Manali answer in Hindi" width="215"> |

**Try it in 30 seconds:** open the app, choose "A past day", set 30 December 2025, and press the yellow button.

## The code decides, the summary explains, the person chooses

This is a safety tool, so we did not let an AI guess the risk. Plain Python rules decide it, using the visibility
categories of the India Meteorological Department, and every rule has a test. The app then gives its reasons and leaves
the choice to the traveller. It is an estimate from weather forecasts, not live road status, and the page says so.

## How AWS makes it work

Each trip is one **AWS Step Functions** run:

![Diagram: the page calls API Gateway, which starts a Step Functions run with four steps: route, weather, score and summary](https://raw.githubusercontent.com/Anushaas10/sardi-safar/main/docs/images/aws-trip.png)

1. **Amazon Location Service** finds the driving route, and we mark a point every 20 km.
2. **AWS Lambda** functions fetch the weather for groups of points, up to five groups at a time.
3. Each forecast is stored in **Amazon DynamoDB**. A long route can need more than the 256 KB that Step Functions passes
   between steps, so only small facts travel through the workflow.
4. The rules score every departure time, and the answer is saved for the page.

If a step fails, it is tried again. A new trip usually takes 5 to 10 seconds. Around the workflow, **Amazon API Gateway**
is the front door, **Amazon Polly** is the Hindi voice, and **AWS Amplify Hosting** serves the page. The backend is one
file for **AWS SAM**, an AWS open-source tool, so one command deploys it. Nothing runs when nobody is using it.

**A real run from our AWS console.** Every step it needed is green. The two white boxes are only for failed trips.

<img src="https://raw.githubusercontent.com/Anushaas10/sardi-safar/main/docs/images/aws-run.jpg" alt="The Step Functions graph of a real trip, with every step it used in green" width="430">

## Does it work? We checked

| | Days | Any warning (medium or high) | High warning |
| --- | --- | --- | --- |
| Reports of dense fog or heavy snow | 40 | **38** | 23 |
| Days with no dense fog reported | 9 | 2 | 1 |

We fixed the days and the scoring before the first run, and did not change the rules afterwards. It is a small test: only
2 of the reports are snow, and the past forecasts were made close to the day. Every row and its source is in the repo. The
project also has 198 automatic tests.

## What fought back

- **Amazon Bedrock.** We planned for it to write the summary, but AWS has not enabled it for our new account. The summary
  is a fixed text filled in with facts from our rules, and the page says that no AI wrote it.
- **Weather history that was not real.** Some old visibility data showed the same 24 km for every hour. Testing on it
  would have meant nothing, so we used only winters with real values.
- **The wrong Kasol.** The location search matched a village in another district, with no warning. We now read every
  matched name before using it.
- **"Best time: Avoid".** Our rules were right but our words were not. In a safety app, the words matter as much.

## What comes next

Add more snow days to the test, let Bedrock write the summary once it is enabled, and send an email the evening before a
trip if the forecast has changed.

## AI tools we used

**Built by Rajai Coders.** We chose the idea, the features and the design, and tested the app.

**AI tools used:** Claude Code (coding assistant, also used for documents, test data and the demo video) and
Amazon Polly (voices in the video and the app).

Weather data by [Open-Meteo.com](https://open-meteo.com/). Map drawn with MapLibre GL JS.

---

## Short version, if the form has a word limit

Sardi Safar is a winter road-trip planner for north India. A weather app says it is foggy now. It does not say if the fog
will still be there when you arrive. We check the forecast every 20 km along the road, for the hour you would reach each
point, and answer in one line: the best time to leave. On 30 December 2025, a real foggy day, Delhi to Manali at 6 AM is
"Avoid" and at 10 AM is "Safe".

Each trip is one AWS Step Functions run. Amazon Location finds the route, Lambda fetches the weather in parallel, DynamoDB
stores the forecasts, and plain Python rules score every departure. API Gateway, Amplify, Polly (the Hindi voice) and AWS
SAM complete it. On 40 reports of dense fog or heavy snow, it gave a warning on 38. On 9 days with no dense fog reported,
it gave a warning on 2.

What fought back: Amazon Bedrock was not enabled for our account, so a fixed text explains the answer, and the page says
so. AI tools used: Claude Code, and Amazon Polly for the voices.
