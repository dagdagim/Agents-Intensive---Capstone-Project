from ecosmart_agent.detectors import detect_commute, detect_device, detect_shower


def test_detect_commute_handles_miles_and_mode():
    fact = detect_commute("I bike 5 miles to the train and back every weekday")
    assert fact is not None
    assert fact.mode in {"bike", "train", "car", "car_electric", "bus", "walk"}
    assert fact.distance_km > 0


def test_detect_shower_defaults_when_missing_flow():
    fact = detect_shower("My showers are 12 minutes, twice per day")
    assert fact is not None
    assert fact.flow_lpm == 8.0
    assert fact.showers_per_day == 2.0


def test_detect_device_reads_power_and_hours():
    fact = detect_device("Computer runs at 250W for 6 hours")
    assert fact is not None
    assert fact.watts == 250
    assert fact.hours_per_day == 6
