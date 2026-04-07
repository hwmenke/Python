"""Room class."""
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from item import Item
    from npc import NPC


class Room:
    def __init__(self, room_id: str, name: str, description: str,
                 exits: dict[str, str] | None = None):
        self.room_id = room_id
        self.name = name
        self.description = description
        self.exits: dict[str, str] = exits or {}
        self.items: list[Item] = []
        self.npcs: list[NPC] = []
        self.visited = False
        self.locked = False
        self.secret_exit: dict | None = None

    def add_item(self, item: "Item"):
        if item not in self.items:
            self.items.append(item)

    def remove_item(self, item: "Item"):
        self.items = [i for i in self.items if i.name != item.name]

    def add_npc(self, npc: "NPC"):
        if npc not in self.npcs:
            self.npcs.append(npc)

    def get_item(self, name: str) -> "Item | None":
        name = name.lower()
        for item in self.items:
            if item.name.lower() == name or name in item.name.lower():
                return item
        return None

    def get_npc(self, name: str) -> "NPC | None":
        name = name.lower()
        for npc in self.npcs:
            if npc.name.lower() == name or name in npc.name.lower():
                return npc
        return None

    def describe(self, brief: bool = False) -> str:
        lines = [f"\n\033[33m{'─' * 50}\033[0m",
                 f"\033[33m  {self.name}\033[0m",
                 f"\033[33m{'─' * 50}\033[0m"]
        if not brief or not self.visited:
            lines.append(self.description)
        if self.items:
            names = ", ".join(f"\033[32m{i.name}\033[0m" for i in self.items)
            lines.append(f"You can see: {names}.")
        if self.npcs:
            names = ", ".join(f"\033[35m{n.name}\033[0m" for n in self.npcs)
            lines.append(f"Also here: {names}.")
        if self.exits:
            exits = ", ".join(self.exits)
            lines.append(f"\033[36mExits: {exits}.\033[0m")
        self.visited = True
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "visited": self.visited,
            "locked": self.locked,
            "items": [i.name for i in self.items],
            "secret_exit_locked": (
                self.secret_exit["locked"] if self.secret_exit else None
            ),
        }

    def from_dict(self, data: dict):
        self.visited = data.get("visited", False)
        self.locked = data.get("locked", False)
        if self.secret_exit and data.get("secret_exit_locked") is not None:
            self.secret_exit["locked"] = data["secret_exit_locked"]
        saved = set(data.get("items", []))
        self.items = [i for i in self.items if i.name in saved]
