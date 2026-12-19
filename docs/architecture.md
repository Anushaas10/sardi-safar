# Architecture

How one trip travels through Sardi Safar, and why each part is there.
Every AWS resource except the website is described in `backend/template.yaml`.

## The whole system

```mermaid
flowchart TD
    user["Traveller's browser"]
    site["AWS Amplify Hosting<br/>web page"]
    api["Amazon API Gateway<br/>HTTP API"]
    start["start_trip Lambda"]
    get["get_trip Lambda"]
    speak["speak Lambda"]
    flow["AWS Step Functions<br/>TripPlanner workflow"]
    trips[("DynamoDB<br/>Trips table")]
    cache[("DynamoDB<br/>ForecastCache table")]
    location["Amazon Location Service<br/>routes, place names, map"]
    meteo["Open-Meteo<br/>weather forecasts"]
    polly["Amazon Polly<br/>Hindi voice"]

    user -->|opens the page| site
    user -->|map pictures| location
    user -->|plan, check, listen| api
    api --> start
    api --> get
    api --> speak
    start -->|status RUNNING| trips
    start -->|starts| flow
    flow -->|route and place names| location
    flow -->|hourly weather| meteo
    flow -->|saves forecasts| cache
    flow -->|result, status DONE| trips
    get --> trips
    speak --> trips
    speak --> polly
```

## The workflow

```mermaid
flowchart LR
    A["GetRoute<br/>road, one point every 20 km"] --> B["FetchForecasts<br/>groups of 10 points,<br/>up to 5 groups at once"]
    B --> C["ScoreTrip<br/>risk rules, best time"]
    C --> D["Summarize<br/>English and Hindi text"]
    D --> E["MarkDone"]
    A -.->|error| F["MarkFailed"]
    B -.->|error| F
    C -.->|error| F
    D -.->|error| F
```

Steps retry by themselves after a short wait. If a step still fails, `MarkFailed` saves the reason,
so the page can stop waiting and show a message.

## One trip, step by step

1. The page sends the trip to `POST /trips`. `start_trip` checks it, saves it as `RUNNING`, starts the
   workflow and replies at once with a trip id.
2. `GetRoute` asks Amazon Location Service for the driving route and keeps a point every 20 km.
3. `FetchForecasts` gets the hourly weather for each group of points. It looks in the ForecastCache
   table first, and calls Open-Meteo only for what is missing.
4. `ScoreTrip` works out when the traveller would reach each point, applies the risk rules, and scores
   every departure time. It also looks up names for the riskiest stretches.
5. `Summarize` fills in a fixed English and Hindi text from those facts.
6. `MarkDone` sets the status to `DONE`. The page asks `GET /trips/{id}` every 2 seconds, so it then
   shows the answer.
7. If the traveller taps "Listen in Hindi", `speak` sends the saved summary to Amazon Polly.

## Design choices

| Choice | Why |
| --- | --- |
| The page gets a trip id first, then keeps checking | Planning takes several seconds. The first request can finish quickly, and a lost connection does not lose the trip. |
| Step Functions instead of one long Lambda | Each step retries alone, weather is fetched in parallel, and every run can be seen in the console. |
| Forecasts are stored in DynamoDB, not passed between steps | Step Functions allows 256 KB between steps, and hourly weather for a long route can be bigger. |
| Saved forecasts expire | Live ones last 1 hour and replays 30 days. Repeated trips are faster and call Open-Meteo less. |
| Risk rules are plain Python with no AWS code | They are easy to test and to explain. The backtest uses the same rules as the live app. |
| `speak` reads only our own saved summary | If visitors could send any text, strangers could use our Polly account. |

## Security

- Each Lambda function has its own role with only the permissions it needs.
- Only our own page can call the API from a browser (CORS). Scripts can still call it, so requests
  are limited too: 10 a second in general, and 1 a second for planning a trip or using the voice.
- The map key can be seen in the browser, so it works only for map tiles and only for our own page.
- No passwords or AWS keys are stored in the code.

## Known limits

- This AWS account can run only 10 Lambda functions at the same moment, so several people planning at
  once can make it slower. The page and the workflow both try again. We have asked AWS for a higher limit.
- The summary is not written by AI yet. See "Not working yet" in the README.
