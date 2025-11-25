"""Deterministic sustainability calculations used by the agent."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

COMMUTE_FACTORS = {
    "car": 0.192,  # kg CO2 per km (average gasoline sedan)
    "car_electric": 0.060,
    "bus": 0.089,
    "train": 0.041,
    "bike": 0.0,
    "walk": 0.0,
}

AVERAGE_FUEL_COST_PER_LITER = 1.35  # USD equivalent
AVERAGE_CARBON_PRICE = 0.05  # proxy for social cost of carbon per kg

WATER_COST_PER_LITER = 0.0005
SHOWER_BASELINE_LPM = 8.0

POWER_COST_PER_KWH = 0.14


@dataclass
class MetricBundle:
    metrics: Dict[str, float]
    suggestions: List[str]

    def as_dict(self) -> Dict[str, object]:
        return {"metrics": self.metrics, "suggestions": self.suggestions}


def estimate_commute_emissions(distance_km: float, mode: str, trips_per_week: int) -> MetricBundle:
    factor = COMMUTE_FACTORS.get(mode, COMMUTE_FACTORS["car"])
    weekly_km = distance_km * trips_per_week
    weekly_co2 = weekly_km * factor
    monthly_co2 = weekly_co2 * 4.345

    fuel_liters = weekly_km / 12.0  # assume 12 km per liter
    monthly_cost = fuel_liters * AVERAGE_FUEL_COST_PER_LITER * 4.345

    suggestions = [
        "Carpool once a week to immediately cut emissions",
        "Batch errands to eliminate one round trip per week",
    ]
    if mode.startswith("car"):
        suggestions.append("Try one remote-work day or switch a trip to transit for variety")
    elif mode == "bus":
        suggestions.append("Look into monthly transit passes for additional savings")

    return MetricBundle(
        metrics={
            "weekly_co2_kg": round(weekly_co2, 2),
            "monthly_co2_kg": round(monthly_co2, 2),
            "monthly_fuel_cost": round(monthly_cost, 2),
            "implied_carbon_price": round(monthly_co2 * AVERAGE_CARBON_PRICE, 2),
        },
        suggestions=suggestions,
    )


def estimate_shower_usage(duration_min: float, flow_lpm: float, showers_per_day: float) -> MetricBundle:
    liters_per_shower = duration_min * flow_lpm
    monthly_liters = liters_per_shower * showers_per_day * 30
    monthly_cost = monthly_liters * WATER_COST_PER_LITER

    savings_percent = max(0, (flow_lpm - 6) / flow_lpm) * 100

    suggestions = [
        "Install a 6 LPM showerhead to save water instantly",
        "Set a playlist timer to keep showers under your target length",
    ]
    if duration_min > 12:
        suggestions.append("Try turning off water while shampooing to cut heated water use")

    return MetricBundle(
        metrics={
            "monthly_water_liters": round(monthly_liters, 1),
            "monthly_water_cost": round(monthly_cost, 2),
            "liters_per_shower": round(liters_per_shower, 1),
            "potential_savings_percent": round(savings_percent, 1),
        },
        suggestions=suggestions,
    )


def estimate_device_energy(name: str, watts: float, hours_per_day: float) -> MetricBundle:
    daily_kwh = (watts * hours_per_day) / 1000
    monthly_kwh = daily_kwh * 30
    monthly_cost = monthly_kwh * POWER_COST_PER_KWH
    monthly_co2 = monthly_kwh * 0.36  # kg/kWh US grid average

    suggestions = [
        f"Put the {name.lower()} on a smart plug to cut standby draw",
        "Enable auto-sleep so it idles after 15 minutes",
    ]
    if watts > 500:
        suggestions.append("Shift usage to off-peak hours or lower the brightness/temperature setting")

    return MetricBundle(
        metrics={
            "monthly_kwh": round(monthly_kwh, 2),
            "monthly_energy_cost": round(monthly_cost, 2),
            "monthly_co2_kg": round(monthly_co2, 2),
        },
        suggestions=suggestions,
    )
