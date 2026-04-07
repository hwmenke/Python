"""NPC class for The Lost Crown of Eldoria."""

from __future__ import annotations


class NPC:
    def __init__(self, name: str, description: str,
                 dialogue: dict[str, str] | None = None,
                 quest_trigger: str | None = None):
        self.name = name
        self.description = description
        self.dialogue: dict[str, str] = dialogue or {}
        self.quest_trigger = quest_trigger   # keyword that unlocks confession / event
        self.has_confessed = False

    def describe(self) -> str:
        return self.description

    def talk(self, keyword: str | None = None) -> str:
        if not keyword:
            return self.dialogue.get("default", f"{self.name} has nothing to say.")

        keyword = keyword.lower()

        # Check every dialogue key for a match
        for key, response in self.dialogue.items():
            if key != "default" and key in keyword:
                if self.quest_trigger and key == self.quest_trigger:
                    self.has_confessed = True
                return f'{self.name} says: "{response}"'

        return self.dialogue.get("default",
                                 f'{self.name} shrugs. "I don\'t know about that."')

    def to_dict(self) -> dict:
        return {"name": self.name, "has_confessed": self.has_confessed}

    def from_dict(self, data: dict):
        self.has_confessed = data.get("has_confessed", False)
