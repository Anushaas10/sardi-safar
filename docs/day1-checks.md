# Day-1 checks: results and decisions

Run on Friday 18 Dec 2026. Scripts are in `spikes/`.

| Check | Result | Decision |
| --- | --- | --- |
| Route (`check_route.py`) | Works. Delhi to Manali: 519.1 km, 8.2 hours, 1 leg, 8,723 points | Use Amazon Location Service live; no saved route needed |
| Cities (`make_cities.py`) | 21 of 21 found | Saved to both `cities.json` files |
| Live forecast (`check_forecast.py`) | Works. All 6 variables filled for all 384 hours (16 days) in Delhi, Ambala and Manali | Send several places in one request |
| Past forecast (`check_history.py`) | Works for last winter, **not** for winter 2023-24 (see below) | Use dates from 20 Dec 2025 to 20 Jan 2026 |
| Bedrock (`check_bedrock.py`) | **Blocked**: "Operation not allowed" | Open an AWS Support case; use the fallback summary until fixed |
| Polly (`check_polly.py`) | Works. Kajal (neural) spoke Hindi in ap-south-1 | Use Polly in Mumbai |

## Things to remember

- **Coordinates order:** AWS uses `[longitude, latitude]`. Open-Meteo takes latitude and longitude separately.
- **Wrong match:** AWS first matched "Solang Valley" to a road in Barog with a 0.97 score. The script now
  searches near Manali and refuses to save a match whose name does not contain the city name.
- **Old visibility data is a placeholder.** Amritsar and Delhi, 20 Dec 2023 to 20 Jan 2024, show 24,140 m for
  every hour. Winter 2024-25 has almost no low values (Amritsar: 2 hours under 1 km). Winter 2025-26 has real
  variation (Amritsar: 278 of 768 hours under 1 km, 235 under 200 m).
- **Drive time may be optimistic.** 8.2 hours assumes a car with no stops. A late arrival estimate moves the
  traveller into a different forecast hour, so we should tell users that stops are not included.
- **Polly voices:** Kajal is listed under `en-IN`. It only appears for `hi-IN` with
  `IncludeAdditionalLanguageCodes=True`.

## Bedrock attempts

1. First try: `AccessDeniedException`, "Your account is currently being verified".
2. Later tries the same afternoon: `ValidationException`, "Operation not allowed".
