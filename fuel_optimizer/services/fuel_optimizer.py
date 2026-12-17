
import math
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import lil_matrix

VEHICLE_RANGE = 500
MPG = 10
TANK_CAPACITY = VEHICLE_RANGE / MPG
EPSILON = 0.000001


def optimize_fuel_stops(route, stations):

    total_distance = float(route["distance_miles"])

    if not math.isfinite(total_distance) or total_distance < 0:
        raise ValueError("Invalid route distance.")

    candidates = []

    for station in stations:
        position = float(station["distance_along_route"])
        price = float(station["price_per_gallon"])
        detour = float(station["distance_from_route"])

        if (
            all(math.isfinite(v) for v in
                (position, price, detour))
            and 0 <= position < total_distance
            and price > 0
            and 0 <= detour < VEHICLE_RANGE / 2
        ):
            candidates.append({
                **station,
                "distance_along_route": position,
                "price_per_gallon": price,
                "distance_from_route": detour
            })

    candidates.sort(
        key=lambda s: s["distance_along_route"]
    )

    n = len(candidates)

    # Variables:
    # q = gallons purchased at each station
    # y = whether the station is visited

    objective = np.array(
        [s["price_per_gallon"] for s in candidates]
        + [0.00001] * n
    )

    if n == 0:
        if total_distance > VEHICLE_RANGE:
            raise ValueError("No reachable fuel stations.")

        purchases = []
        visits = []

    else:
        rows = []
        lower = []
        upper = []

        # Fuel must remain sufficient throughout the trip.
        for i, station in enumerate(candidates):

            position = station["distance_along_route"]
            detour = station["distance_from_route"]

            # Fuel available before entering station.
            row = {}

            for j in range(i):
                row[j] = 1
                row[n + j] = (
                    -2 * candidates[j]["distance_from_route"]
                    / MPG
                )

            row[n + i] = -detour / MPG

            rows.append(row)
            lower.append(position / MPG - TANK_CAPACITY)
            upper.append(np.inf)

            # Purchases require a station visit.
            rows.append({
                i: 1,
                n + i: -TANK_CAPACITY
            })
            lower.append(-np.inf)
            upper.append(0)

            # Fuel after purchasing cannot exceed capacity.
            row = {}

            for j in range(i + 1):
                row[j] = 1

            for j in range(i):
                row[n + j] = (
                    -2 * candidates[j]["distance_from_route"]
                    / MPG
                )

            row[n + i] = -detour / MPG

            rows.append(row)
            lower.append(-np.inf)
            upper.append(position / MPG)

            # Enough fuel to return to the main route.
            row = {}

            for j in range(i + 1):
                row[j] = 1
                row[n + j] = (
                    -2 * candidates[j]["distance_from_route"]
                    / MPG
                )

            rows.append(row)
            lower.append(position / MPG - TANK_CAPACITY)
            upper.append(np.inf)

        # Enough fuel to reach the destination.
        row = {}

        for j in range(n):
            row[j] = 1
            row[n + j] = (
                -2 * candidates[j]["distance_from_route"]
                / MPG
            )

        rows.append(row)
        lower.append(total_distance / MPG - TANK_CAPACITY)
        upper.append(np.inf)

        matrix = lil_matrix((len(rows), 2 * n))

        for i, row in enumerate(rows):
            for j, value in row.items():
                matrix[i, j] = value

        solution = milp(
            c=objective,
            integrality=[0] * n + [1] * n,
            bounds=Bounds(
                [0] * (2 * n),
                [TANK_CAPACITY] * n + [1] * n
            ),
            constraints=LinearConstraint(
                matrix.tocsr(), lower, upper
            ),
            options={"time_limit": 60}
        )

        if not solution.success:
            raise ValueError(
                "Unable to find an optimal fuel plan: "
                + solution.message
            )

        purchases = solution.x[:n]
        visits = solution.x[n:]

    remaining_fuel = TANK_CAPACITY
    current_position = 0.0
    total_cost = 0.0
    total_purchased = 0.0
    total_detour = 0.0
    fuel_stops = []

    for i, station in enumerate(candidates):

        if visits[i] < 0.5:
            continue

        position = station["distance_along_route"]
        detour = station["distance_from_route"]
        price = station["price_per_gallon"]

        distance = position - current_position + detour

        remaining_fuel -= distance / MPG

        if remaining_fuel < -EPSILON:
            raise ValueError("Insufficient fuel before stop.")

        remaining_fuel = max(0.0, remaining_fuel)

        fuel_before = remaining_fuel
        gallons_to_buy = max(0.0, float(purchases[i]))

        remaining_fuel += gallons_to_buy

        if remaining_fuel > TANK_CAPACITY + EPSILON:
            raise ValueError("Tank capacity exceeded.")

        stop_cost = gallons_to_buy * price

        total_cost += stop_cost
        total_purchased += gallons_to_buy
        total_detour += 2 * detour

        fuel_stops.append({
            **station,
            "stop_number": len(fuel_stops) + 1,
            "gallons_to_buy": round(gallons_to_buy, 3),
            "stop_cost": round(stop_cost, 2),
            "fuel_before_stop": round(fuel_before, 3),
            "fuel_after_stop": round(remaining_fuel, 3),
            "estimated_detour_miles": round(2 * detour, 2)
        })

        # Return from station to the main route.
        remaining_fuel -= detour / MPG

        if remaining_fuel < -EPSILON:
            raise ValueError("Insufficient fuel after stop.")

        current_position = position

    remaining_fuel -= (
        total_distance - current_position
    ) / MPG

    if remaining_fuel < -EPSILON:
        raise ValueError("Insufficient fuel to destination.")

    actual_distance = total_distance + total_detour

    return {
        "total_distance_miles": round(total_distance, 2),
        "estimated_detour_miles": round(total_detour, 2),
        "estimated_travel_distance_miles": round(
            actual_distance, 2
        ),
        "vehicle_range_miles": VEHICLE_RANGE,
        "fuel_efficiency_mpg": MPG,
        "tank_capacity_gallons": TANK_CAPACITY,
        "initial_fuel_gallons": TANK_CAPACITY,
        "total_fuel_required_gallons": round(
            actual_distance / MPG, 3
        ),
        "total_fuel_purchased_gallons": round(
            total_purchased, 3
        ),
        "total_refueling_cost": round(total_cost, 2),
        "remaining_fuel_gallons": round(
            max(0.0, remaining_fuel), 3
        ),
        "number_of_stops": len(fuel_stops),
        "fuel_stops": fuel_stops
    }
