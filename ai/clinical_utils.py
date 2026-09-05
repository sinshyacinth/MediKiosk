def calculate_bmi(height_cm, weight_kg):
    """
    Calculate BMI from height in centimeters and weight in kilograms.

    BMI = weight (kg) / height (m)^2
    """

    if height_cm is None or weight_kg is None:
        return None

    try:
        height_cm = float(height_cm)
        weight_kg = float(weight_kg)
    except (TypeError, ValueError):
        return None

    if height_cm <= 0 or weight_kg <= 0:
        return None

    height_m = height_cm / 100

    bmi = weight_kg / (height_m ** 2)

    return round(bmi, 2)


def fahrenheit_to_celsius(temperature_f):
    """
    Convert Fahrenheit to Celsius.
    """

    if temperature_f is None:
        return None

    try:
        temperature_f = float(temperature_f)
    except (TypeError, ValueError):
        return None

    temperature_c = (temperature_f - 32) * 5 / 9

    return round(temperature_c, 1)


def celsius_to_celsius(temperature_c):
    """
    Normalize Celsius temperature.
    """

    if temperature_c is None:
        return None

    try:
        temperature_c = float(temperature_c)
    except (TypeError, ValueError):
        return None

    return round(temperature_c, 1)


def normalize_temperature(value, unit):
    """
    Convert a reported temperature into Celsius.

    Supported units:
    - F
    - Fahrenheit
    - C
    - Celsius

    Returns None if the unit is unknown.
    """

    if value is None or unit is None:
        return None

    unit = str(unit).strip().lower()

    if unit in ["f", "fahrenheit", "°f"]:
        return fahrenheit_to_celsius(value)

    if unit in ["c", "celsius", "°c"]:
        return celsius_to_celsius(value)

    return None