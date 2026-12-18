"""Risk rules: how dangerous are the fog and snow at one place in one hour?

Levels: 0 = none, 1 = low, 2 = medium, 3 = high.
A missing weather value is None, and never raises the risk by itself.
"""


def fog_level(visibility, temperature, dew_point, wind_speed, hour):
    """Grade the fog, using the India Meteorological Department's categories.

    In: visibility (m), temperature and dew point (deg C), wind (km/h), hour (0 to 23).
    Out: a level from 0 to 3.
    Why: dense fog is the main winter danger on the plains.
    """
    if visibility is None or visibility >= 1000:
        level = 0
    elif visibility >= 500:
        level = 1
    elif visibility >= 200:
        level = 2
    else:
        level = 3

    if fog_is_likely(temperature, dew_point, wind_speed, hour):
        level = max(level, 2)
    return level


def fog_is_likely(temperature, dew_point, wind_speed, hour):
    """Backup signal: is the air damp, calm and cold-hour enough for fog?

    In: temperature and dew point (deg C), wind (km/h), hour (0 to 23).
    Out: True or False.
    Why: visibility forecasts can miss fog, but damp, still night air is a strong hint.
    """
    if temperature is None or dew_point is None or wind_speed is None:
        return False
    # Rounding avoids computer decimals such as 1.0000000000000009.
    air_is_damp = round(temperature - dew_point, 2) <= 1.0
    air_is_calm = wind_speed <= 10
    is_foggy_time = hour >= 21 or hour <= 10
    return air_is_damp and air_is_calm and is_foggy_time


def snow_level(snowfall, temperature, precipitation, elevation):
    """Grade the snow and ice.

    In: snowfall (cm in the hour), temperature (deg C), precipitation (mm), elevation (m).
    Out: a level from 0 to 3.
    Why: fresh snow and ice are the main winter danger in the hills.
    """
    snowfall = snowfall or 0
    precipitation = precipitation or 0
    is_freezing = temperature is not None and temperature <= 0

    if snowfall >= 0.5:
        return 3
    if snowfall > 0:
        return 2
    if is_freezing and precipitation > 0:
        return 2
    if is_freezing and elevation is not None and elevation >= 1500:
        return 1
    return 0


def point_risk(weather, elevation, hour):
    """Combine fog and snow into one risk for one place and hour.

    In: one hour of weather (Open-Meteo names), elevation (m), hour (0 to 23).
    Out: {"level": 0 to 3, "kind": "fog", "snow" or "none", "fog": level, "snow": level}.
    Why: the traveller cares about the worst danger at each place.
    """
    fog = fog_level(
        weather.get("visibility"),
        weather.get("temperature_2m"),
        weather.get("dew_point_2m"),
        weather.get("wind_speed_10m"),
        hour,
    )
    snow = snow_level(
        weather.get("snowfall"),
        weather.get("temperature_2m"),
        weather.get("precipitation"),
        elevation,
    )
    level = max(fog, snow)
    if level == 0:
        kind = "none"
    elif fog >= snow:  # fog wins ties
        kind = "fog"
    else:
        kind = "snow"
    return {"level": level, "kind": kind, "fog": fog, "snow": snow}
