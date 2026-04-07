"""NPC class with keyword-based dialogue."""
from __future__ import annotations


class NPC:
    def __init__(self, name: str, description: str,
                 dialogue: dict[str, str] | None = None,
                 quest_trigger: str | None = None):
        self.name = name
        self.description = description
        self.dialogue: dict[str, str] = dialogue or {}
        self.quest_trigger = quest_trigger
        self.has_confessed = False

    def describe(self) -> str:
        return self.description

    def talk(self, keyword: str | None = None) -> str:
        if not keyword:
            return f'{self.name} says: "{self.dialogue.get("default", "...")}"'
        keyword = keyword.lower()
        for key, response in self.dialogue.items():
            if key != "default" and key in keyword:
                if self.quest_trigger and key == self.quest_trigger:
                    self.has_confessed = True
                return f'{self.name} says: "{response}"'
        default = self.dialogue.get("default", "I don't know about that.")
        return f'{self.name} shrugs: "{default}"'

    def to_dict(self) -> dict:
        return {"name": self.name, "has_confessed": self.has_confessed}

    def from_dict(self, data: dict):
        self.has_confessed = data.get("has_confessed", False)
