"""What to pack and check, based on the weather along the chosen trip."""


def build_checklist(min_temperature, max_fog, max_snow):
    """Choose the advice that fits the trip.

    In: lowest temperature on the route (deg C, or None), highest fog and snow levels (0 to 3).
    Out: a list of short sentences.
    Why: fixed rules keep the safety advice predictable; the AI does not invent it.
    """
    items = []
    if min_temperature is not None and min_temperature < 0:
        items.append("Warm layers: below 0 °C on the route")
        items.append("Check for ice on the road")
    elif min_temperature is not None and min_temperature < 5:
        items.append("Warm layers: below 5 °C on the route")
    if max_snow >= 2:
        items.append("Snow chains or a 4x4 for the hill stretch, full tank before the hills")
    if max_fog >= 2:
        items.append("Working fog lamps, low beam, extra time")
    items.append("Check police / NHAI advisories before leaving")
    return items
