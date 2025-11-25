from ecosmart_agent import EcoSmartAgent


def test_agent_handles_commute_analysis():
    agent = EcoSmartAgent()
    payload = agent.analyze("I drive 18 miles to work and back every weekday.")

    assert payload["insights"], "Expected at least one insight"
    commute = next(ins for ins in payload["insights"] if ins["category"] == "carbon")
    assert commute["metrics"]["weekly_co2_kg"] > 0
    assert "commute" in commute["headline"].lower()


def test_agent_handles_water_and_energy_combo():
    agent = EcoSmartAgent()
    payload = agent.analyze("My showers are 20 minutes and my PC uses 400w for 5 hours.")

    categories = {ins["category"] for ins in payload["insights"]}
    assert {"water", "energy"}.issubset(categories)
    assert payload["history_length"] == 1


def test_agent_offers_guidance_when_no_fact_found():
    agent = EcoSmartAgent()
    payload = agent.analyze("vague description")
    assert payload["insights"][0]["category"] == "general"
    assert "detail" in payload["insights"][0]["headline"].lower()


def test_conversational_agent_handles_greetings():
    agent = EcoSmartAgent()
    payload = agent.analyze("Hey coach, how are you?")

    categories = {ins["category"] for ins in payload["insights"]}
    assert "conversation" in categories
    conversation = next(ins for ins in payload["insights"] if ins["category"] == "conversation")
    assert conversation["metrics"]["tone"] in {"greeting", "inquiry"}


def test_conversational_agent_prompts_for_habit_on_repeat():
    agent = EcoSmartAgent()
    agent.analyze("hi there")
    payload = agent.analyze("hello again")

    conversation = next(ins for ins in payload["insights"] if ins["category"] == "conversation")
    assert conversation["metrics"]["streak"] == 2
    assert "habit" in conversation["headline"].lower()


def test_conversational_agent_pauses_after_many_greetings():
    agent = EcoSmartAgent()
    for _ in range(4):
        payload = agent.analyze("hi there")

    conversation = next(ins for ins in payload["insights"] if ins["category"] == "conversation")
    assert conversation["metrics"]["streak"] == 4
    assert conversation["metrics"]["tone"] == "pause"
    assert "pause" in conversation["headline"].lower()
