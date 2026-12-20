# Sardi Safar (सर्दी सफ़र)

**A winter road-trip planner for north India: find the safest time to leave, before the fog and snow find you.**

### [Try it live](https://main.d2j6kr5crptzrl.amplifyapp.com) · [Watch the 3-minute demo](https://youtu.be/LqeycXhh7iw)

Built by **Rajai Coders** for the WeMakeDevs × AWS **Winter Hacks** hackathon, December 2026.

> ⚠️ Sardi Safar gives a *risk estimate from weather forecasts*. It is **not** live road status.
> Always check police, NHAI and IMD advisories before you travel.

![Delhi to Manali on 30 December 2025: leaving at 10 AM is Safe, leaving at 6 or 8 AM is Avoid](docs/images/answer.jpg)

## Try it in one minute

1. Open the [live page](https://main.d2j6kr5crptzrl.amplifyapp.com) and choose **A past day**.
2. Keep Delhi to Manali, set the date to **30 December 2025**, and press the yellow button.
3. Compare 6 AM with 10 AM, then press **Listen in Hindi**.

## The problem

Fog and mist were linked to **37,513 road accidents and 17,015 deaths** in India in 2025, according to a
[news report](https://www.dynamitenews.com/national/india-road-accident-deaths-2025-21-deaths-every-hour)
on the road ministry's *Road Accidents in India 2025*.

A weather app can tell you it will be foggy in Ambala. It does not tell a family driving from Delhi to
Manali whether the fog will be there **when they reach Ambala**, or whether leaving at 10 AM instead of
6 AM would avoid it.

## What it does

Choose two of 48 cities and up to 5 possible days. Sardi Safar checks the forecast every 20 km along the
road, for the hour you would reach each point, and answers in one line.

**Example, from a real past day:** for Delhi to Manali on 30 December 2025, the app marks leaving at
6 or 8 AM as **Avoid** because of dense fog near New Delhi. Leaving at **10 AM** is **Safe**.

You also get:

- a grid that compares every departure time: Safe, Careful or Avoid
- a map and a route strip coloured by risk
- the riskiest stretches, and a checklist for the trip
- everything in English and Hindi, and a button that **reads the Hindi summary aloud**
- **Replay**, to see what the app would have advised on a past day

| Risk on the map and along the road | Hindi, on a phone |
| --- | --- |
| <img src="docs/images/map.jpg" alt="Jammu to Srinagar on 23 January 2026, with the road coloured from green to red" width="560"> | <img src="docs/images/hindi-phone.jpg" alt="The same Delhi to Manali answer in Hindi on a phone" width="230"> |

**Our rule: the code decides, the summary explains, the person chooses.**

## How it works

```mermaid
flowchart LR
    page["Web page<br/>Amplify Hosting"] --> api["API Gateway<br/>and Lambda"]
    api --> flow
    subgraph flow["Step Functions workflow"]
        direction LR
        route["Route<br/>a point every 20 km"] --> weather["Weather<br/>groups in parallel"]
        weather --> score["Score<br/>risk rules"] --> text["Summary<br/>English and Hindi"]
    end
    route --- location["Amazon Location"]
    weather --- meteo["Open-Meteo"]
    weather --- db[("DynamoDB")]
    score --- db
    api --- polly["Amazon Polly"]
```

A new trip usually takes 5 to 10 seconds, and a repeated one 2 to 4. The full diagrams and the reasons
behind each choice are in [docs/architecture.md](docs/architecture.md).

## AWS services, and why

| Service | What it does here |
| --- | --- |
| **AWS Step Functions** | Runs the planning steps in order, fetches weather in parallel and retries failed steps |
| **AWS Lambda** | Runs our Python code, with no server to look after |
| **Amazon API Gateway** | The public address of the app, with request limits |
| **Amazon DynamoDB** | Stores trips for 7 days, and forecasts for 1 hour (30 days for replays) |
| **Amazon Location Service** | Driving routes, city locations, place names and the background map |
| **Amazon Polly** | Reads the Hindi summary aloud with the voice Kajal |
| **AWS Amplify Hosting** | Hosts the web page |
| **AWS SAM** (open source) | Describes the backend in one file, so it can be deployed or deleted with one command |

Also used: Python 3.12, plain HTML, CSS and JavaScript, [Open-Meteo](https://open-meteo.com/) for weather,
and [MapLibre GL JS](https://maplibre.org/) (open source) to draw the map.

## The risk rules

Each point gets a level from 0 to 3. Fog levels follow the visibility categories of the India
Meteorological Department (IMD).

| Level | Fog | Snow |
| --- | --- | --- |
| 3, high | Visibility under 200 m | 0.5 cm or more in the hour |
| 2, medium | 200 to 499 m, or damp, calm air between 9 PM and 10 AM | Any lighter snowfall, or rain or snow at 0 °C or below |
| 1, low | 500 to 999 m | Dry and 0 °C or below, above 1,500 m |

A departure time is **Avoid** if any point is high, **Careful** if any point is medium, and **Safe**
otherwise. The app suggests the safest label first, and then the time with the lowest total risk, so a
**Careful** time always beats an **Avoid** one.

## Tested on real past days

We compared the rules with IMD fog reports and news reports of snow, from December 2025 to December 2026.
The days and the scoring were fixed before the first run, and the rules were not changed afterwards.

| | Days | High risk shown | Any warning (medium or high) |
| --- | --- | --- | --- |
| Reports of dense fog or heavy snow | 40 | 23 | **38** |
| Days with no dense fog reported | 9 | 1 | 2 |

**Please read these with the limits in mind:** the past forecasts were made close to the day, only 2
reports are snow, and all 9 clear days are in Delhi. The rows were collected with Claude Code and checked
by hand against their sources. Each row and its source is in [backtest/events.csv](backtest/events.csv).

## What fought back

- **The wrong Kasol.** The location search first matched a village in another district, and gave no warning. We
  now search near Kullu, and we read every matched name before using it.
- **Weather history that was not real.** Older visibility data for Delhi and Amritsar showed the same 24 km for
  every hour. Testing on it would have meant nothing, so we used only winters with real values.
- **Too much data for one message.** Step Functions passes at most 256 KB between steps, and weather for a long
  route can be bigger. We store it in DynamoDB and pass only small facts along.
- **Ten functions at once.** Planning six trips together hit our account's Lambda limit. The page and the
  workflow now wait and try again.
- **"Best time: Avoid".** On very bad days the app still said "Best time to leave". Now the sign turns red and
  says that every time we checked is risky.

## Limits

- A forecast can be wrong, and is less certain several days ahead.
- Driving times do not include stops or traffic. A long stop changes when you reach each point.
- It does not know about closed roads, accidents, landslides or black ice.
- If several people plan trips at the same moment it can slow down, because our new AWS account has a
  small Lambda limit. We have asked AWS to raise it.

### Not working yet

We planned for **Amazon Bedrock** to write the summary. AWS has not enabled it for our new account, and our
support case is open. Until then the summary is a fixed text filled in with the computed facts, and the page
says so.

## Run it yourself

You need an AWS account, the AWS CLI, the AWS SAM CLI and Python 3.12. The commands are for Windows PowerShell.

**Set up and run the tests**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements-dev.txt
cd backend
pytest
```

**Deploy the backend**, still in the `backend` folder:

```powershell
sam build
sam deploy
```

**Publish the page**

1. Put the `ApiUrl` printed by the deploy into `frontend/config.js`.
2. From the project folder, run `python scripts/publish_frontend.py`. It prints your page's address.
3. In `backend/template.yaml`, replace our page's address with yours in `AllowOrigins` and
   `AllowReferers`. Then run `sam build` and `sam deploy` again.

**Run the backtest again** from the project folder: `python backtest/run_backtest.py`

**Remove everything**

1. In `backend`, run `sam delete`.
2. Delete the `sardi-safar` app in the AWS Amplify console, because the script creates it separately.

**Cost:** nothing runs all the time, so you pay only for what is used. Prices can change, so check the AWS
pricing pages and set a budget alert before you share your own copy.

## Project folders

| Folder | What is inside |
| --- | --- |
| `backend/src/core/` | The risk rules and trip planner, with no AWS code |
| `backend/src/handlers/` | One file for each Lambda function |
| `backend/statemachine/` | The Step Functions workflow |
| `backend/tests/` | Automatic tests |
| `frontend/` | The web page |
| `backtest/` | The past days, their sources and the test script |
| `docs/` | Architecture, learning log and notes |
| `spikes/` | Small scripts that checked each outside service first |

## AI tools used

**Built by Rajai Coders.** We chose the idea, the features and the design, and tested the app.

**AI tools used:** [Claude Code](https://claude.com/claude-code) (coding assistant, also used for documents, test data and the demo video) and
[Amazon Polly](https://aws.amazon.com/polly/) (voices in the video and the app).

## Credits

Weather data by [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0). Fog reports by the India Meteorological
Department. The code is under the [MIT License](LICENSE).
