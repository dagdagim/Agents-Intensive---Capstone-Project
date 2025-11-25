"""Text heuristics for extracting structured facts from user messages."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

_MI_TO_KM = 1.60934
_GAL_TO_LITER = 3.78541


@dataclass
class CommuteFact:
    distance_km: float
    mode: str
    trips_per_week: int


@dataclass
class ShowerFact:
    duration_min: float
    flow_lpm: float
    showers_per_day: float


@dataclass
class DeviceFact:
    name: str
    watts: float
    hours_per_day: float


def _extract_number(pattern: str, text: str) -> Optional[float]:
    match = re.search(pattern, text)
    if not match:
        return None
    return float(match.group(1))


def detect_commute(message: str) -> Optional[CommuteFact]:
    text = message.lower()
    if not re.search(r"\b(commute|drive|car|bus|train|bike|ride)\b", text):
        return None

    distance = _extract_number(r"(\d+(?:\.\d+)?)\s*(km|kilometers|mi|miles)", text)
    unit_match = re.search(r"(\d+(?:\.\d+)?)\s*(km|kilometers|mi|miles)", text)
    if distance is None or unit_match is None:
        # Default to 20 km round-trip
        distance_km = 20.0
    else:
        unit = unit_match.group(2)
        distance_km = distance * (_MI_TO_KM if unit.startswith("m") else 1.0)

    if "round" in text and "trip" in text:
        pass
    elif re.search(r"\beach way\b|\bone way\b", text):
        distance_km *= 2.0

    mode = "car"
    for keyword, detected_mode in {
        "bus": "bus",
        "train": "train",
        "metro": "train",
        "subway": "train",
        "bike": "bike",
        "scooter": "bike",
        "walk": "walk",
        "ev": "car_electric",
    }.items():
        if keyword in text:
            mode = detected_mode
            break

    trips = 10  # default: 5 days, round-trip
    trips_match = _extract_number(r"(\d+(?:\.\d+)?)\s*(trips|days)\b", text)
    if trips_match:
        trips = int(max(1, round(trips_match))) * 2

    return CommuteFact(distance_km=distance_km, mode=mode, trips_per_week=trips)


def detect_shower(message: str) -> Optional[ShowerFact]:
    text = message.lower()
    if "shower" not in text:
        return None

    duration = _extract_number(r"(\d+(?:\.\d+)?)\s*(minute|min|hour|hr)", text) or 10.0
    unit_match = re.search(r"(\d+(?:\.\d+)?)\s*(minute|min|hour|hr)", text)
    if unit_match and unit_match.group(2).startswith("h"):
        duration *= 60

    flow_match = re.search(r"(\d+(?:\.\d+)?)\s*(lpm|liters per minute|gpm|gallons per minute)", text)
    if not flow_match:
        flow_lpm = 8.0
    else:
        flow_value = float(flow_match.group(1))
        unit = flow_match.group(2)
        if unit.startswith("g"):
            flow_lpm = flow_value * _GAL_TO_LITER
        else:
            flow_lpm = flow_value

    per_day = 1.0
    if "twice" in text or "two" in text:
        per_day = 2.0
    elif "three" in text:
        per_day = 3.0

    return ShowerFact(duration_min=duration, flow_lpm=flow_lpm, showers_per_day=per_day)


def detect_device(message: str) -> Optional[DeviceFact]:
    text = message.lower()
    if not re.search(r"\b(tv|computer|pc|console|heater|fan|light|lamp|device)\b", text):
        return None

    watts = _extract_number(r"(\d+(?:\.\d+)?)\s*(w|watts)", text) or 100.0
    hours = _extract_number(r"(\d+(?:\.\d+)?)\s*(hour|hr)", text) or 4.0

    names = [
        ("tv", "Television"),
        ("computer", "Computer"),
        ("pc", "Computer"),
        ("console", "Game Console"),
        ("heater", "Space Heater"),
        ("fan", "Fan"),
        ("light", "Light"),
        ("lamp", "Lamp"),
        ("device", "Device"),
    ]
    name = "Device"
    for keyword, label in names:
        if keyword in text:
            name = label
            break

    return DeviceFact(name=name, watts=watts, hours_per_day=hours)
