"""
Traffic AI Decision Engine.
Calculates optimal green light duration based on vehicle counts.
"""

# Constraints
MIN_GREEN_TIME = 10  # seconds
MAX_GREEN_TIME = 120  # seconds
SECONDS_PER_VEHICLE = 2  # seconds per vehicle


def calculate_green_time(vehicle_count: int) -> int:
    """
    Calculate the green light duration based on the number of vehicles.

    Formula: green_time = vehicle_count * 2 seconds
    Constraints: minimum 10s, maximum 120s

    Args:
        vehicle_count: Total number of vehicles for the active phase directions.

    Returns:
        Green light duration in seconds.
    """
    green_time = vehicle_count * SECONDS_PER_VEHICLE
    green_time = max(MIN_GREEN_TIME, min(MAX_GREEN_TIME, green_time))
    return green_time


def decide_phase(vehicles: dict) -> dict:
    """
    Decide the next traffic phase and green time.

    Phase 1: A + C green
    Phase 2: B + D green

    The phase with more waiting vehicles goes first.

    Args:
        vehicles: dict with keys A, B, C, D and integer vehicle counts.

    Returns:
        dict with phase info and green times for both phases.
    """
    count_ac = vehicles.get("A", 0) + vehicles.get("C", 0)
    count_bd = vehicles.get("B", 0) + vehicles.get("D", 0)

    green_time_ac = calculate_green_time(count_ac)
    green_time_bd = calculate_green_time(count_bd)

    # Phase with more vehicles gets priority (goes first)
    if count_ac >= count_bd:
        phases = [
            {"phase": "A_C", "green_time": green_time_ac, "vehicle_count": count_ac},
            {"phase": "B_D", "green_time": green_time_bd, "vehicle_count": count_bd},
        ]
    else:
        phases = [
            {"phase": "B_D", "green_time": green_time_bd, "vehicle_count": count_bd},
            {"phase": "A_C", "green_time": green_time_ac, "vehicle_count": count_ac},
        ]

    return {
        "phases": phases,
        "total_cycle_time": green_time_ac + green_time_bd,
        "vehicles": vehicles,
    }
