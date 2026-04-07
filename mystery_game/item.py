"""Item class for The Lost Crown of Eldoria."""

from __future__ import annotations


class Item:
    def __init__(self, name: str, description: str,
                 takeable: bool = True,
                 use_message: str | None = None):
        self.name = name
        self.description = description
        self.takeable = takeable
        self.use_message = use_message

    def describe(self) -> str:
        return self.description

    def to_dict(self) -> dict:
        return {"name": self.name}
