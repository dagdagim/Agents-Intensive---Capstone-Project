"""Simple REPL for the EcoSmart agent."""

from __future__ import annotations

import sys

from ecosmart_agent import EcoSmartAgent

INTRO = """EcoSmart Agent
Type anything about your home habits (or 'quit' to exit)."""


def main() -> None:
    agent = EcoSmartAgent()
    print(INTRO)
    while True:
        try:
            prompt = input("you > ").strip()
        except EOFError:
            print("\nbye!")
            break
        if not prompt:
            continue
        if prompt.lower() in {"quit", "exit"}:
            print("bye!")
            break
        try:
            reply = agent.reply(prompt)
        except ValueError as err:
            print(f"agent ! {err}")
            continue
        print("agent > " + reply + "\n")


if __name__ == "__main__":
    main()
