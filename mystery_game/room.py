"""Room class for The Lost Crown of Eldoria."""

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
        self.secret_exit: dict | None = None   # optional hidden exit

    # ------------------------------------------------------------------
    # Mutators
    # ------------------------------------------------------------------

    def add_item(self, item: "Item"):
        self.items.append(item)

    def remove_item(self, item: "Item"):
        self.items = [i for i in self.items if i.name != item.name]

    def add_npc(self, npc: "NPC"):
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

    # ------------------------------------------------------------------
    # Description
    # ------------------------------------------------------------------

    def describe(self, brief: bool = False) -> str:
        lines = [f"\n--- {self.name} ---"]
        if not brief or not self.visited:
            lines.append(self.description)
        if self.items:
            item_names = ", ".join(i.name for i in self.items)
            lines.append(f"You can see: {item_names}.")
        if self.npcs:
            npc_names = ", ".join(n.name for n in self.npcs)
            lines.append(f"Also here: {npc_names}.")
        if self.exits:
            exit_list = ", ".join(self.exits.keys())
            lines.append(f"Exits: {exit_list}.")
        self.visited = True
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict:
        return {
            "visited": self.visited,
            "locked": self.locked,
            "items": [i.name for i in self.items],
            "secret_exit_locked": (
                self.secret_exit.get("locked") if self.secret_exit else None
            ),
        }

    def from_dict(self, data: dict):
        self.visited = data.get("visited", False)
        self.locked = data.get("locked", False)
        if self.secret_exit and data.get("secret_exit_locked") is not None:
            self.secret_exit["locked"] = data["secret_exit_locked"]
        # Items removed during play are tracked by name
        saved_items = set(data.get("items", []))
        self.items = [i for i in self.items if i.name in saved_items]
