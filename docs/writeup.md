# Sardi Safar: find the safest time to leave, before the fog and snow find you

**Team:** Rajai Coders (Anushaa Singh and Aditya)
**Live app:** https://main.d2j6kr5crptzrl.amplifyapp.com
**Code:** https://github.com/Anushaas10/sardi-safar

## The problem

Every winter, families in north India drive to the hills through dense fog on the plains and fresh snow higher up.
Fog and mist were linked to 17,015 road deaths in India in 2025, according to a
[Dynamite News report](https://www.dynamitenews.com/national/india-road-accident-deaths-2025-21-deaths-every-hour)
on the road ministry's data.

A weather app tells you it is foggy in Ambala now. It does not tell you if the fog will still be there when **you**
reach Ambala, or if leaving four hours later would avoid it.

## What we built

Pick two of 48 places and up to 5 days. Sardi Safar checks the forecast every 20 km along the road, for the hour you
would reach each point, and answers in one line.

For Delhi to Manali on 30 December 2025, a real foggy day, it marks 6 AM and 8 AM as **Avoid** and 10 AM as **Safe**.
Same road, same day, four hours later.

You also get a comparison of every departure time, a map coloured by risk, the riskiest stretches and a checklist.
The whole page works in English and Hindi, and it can read the answer aloud in Hindi.

Our rule is: **the code decides, the summary explains, the person chooses.** The risk comes from plain rules based on
the visibility categories of the India Meteorological Department, not from an AI guess. It is an estimate from weather
forecasts, not live road status, and the page says so.

## Where AWS fits

- **AWS Step Functions** runs each trip as a workflow. It fetches the weather in parallel and retries failed steps.
- **AWS Lambda** runs our Python code, and **Amazon API Gateway** is the app's public address.
- **Amazon Location Service** gives the driving route, the place names and the map.
- **Amazon DynamoDB** stores trips and forecasts. Forecasts for a long route can be bigger than the 256 KB that
  Step Functions passes between steps, so we store them and pass only small facts along.
- **Amazon Polly** is the Hindi voice, and **AWS Amplify Hosting** serves the page.
- **AWS SAM**, an AWS open-source tool, describes the whole backend in one file, so one command deploys it.

## Does it work?

We tested the rules on 40 reports of dense fog or heavy snow. They gave a medium or high warning on 38, and a high
warning on 23. On 9 days with no dense fog reported, they gave a warning on 2. It is a small test: only 2 reports are
snow, and the past forecasts were made close to the day. Every row and its source is in the repo. The project also has
198 automatic tests.

## What fought back

- **Amazon Bedrock.** We planned for it to write the summary, but AWS has not enabled it for our new account. So the
  summary is a fixed text filled in with facts from our rules, and the page says that no AI wrote it.
- **Weather history that was not real.** Some old visibility data showed the same 24 km for every hour. We used only
  winters with real values.
- **The wrong Kasol.** The location search first matched a village in another district. We now read every matched name
  before using it.
- **"Best time: Avoid".** On very bad days the app still said "Best time to leave". Now the sign turns red and says
  that every time is risky.

## AI tools we used

- **Claude Code** wrote code and documents with us, explained each step, collected the test rows, and put the demo
  video together.
- **Amazon Polly** is the computer voice in the demo video and the Hindi voice in the app.

Weather data by [Open-Meteo.com](https://open-meteo.com/). Map drawn with MapLibre GL JS.
