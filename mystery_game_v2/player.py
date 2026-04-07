"""Player state, inventory, and win condition."""
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from room import Room
    from item import Item
    from world import World


class Player:
    def __init__(self, name: str, starting_room: "Room"):
        self.name = name
        self.current_room: "Room" = starting_room
        self.inventory: list["Item"] = []
        self.health: int = 100
        self.score: int = 0
        self._scored: set[str] = set()
        self.clues_found: list[str] = []

    # ── Movement ──────────────────────────────────────────────────────
    def move(self, direction: str) -> str:
        direction = direction.lower()
        room = self.current_room
        if room.secret_exit and direction == room.secret_exit["direction"]:
            if room.secret_exit.get("locked"):
                return "The passage is sealed. There must be a way to open it."
            return "__secret__"
        if direction not in room.exits:
            return f"You can't go {direction} from here."
        return room.exits[direction]

    # ── Inventory ─────────────────────────────────────────────────────
    def take(self, item: "Item") -> str:
        if not item.takeable:
            return f"You can't take the {item.name}."
        self.current_room.remove_item(item)
        self.inventory.append(item)
        self.add_score(5, f"took_{item.name}")
        return f"You pick up the \033[32m{item.name}\033[0m."

    def drop(self, item: "Item") -> str:
        self.inventory = [i for i in self.inventory if i.name != item.name]
        self.current_room.add_item(item)
        return f"You set down the {item.name}."

    def has_item(self, name: str) -> bool:
        name = name.lower()
        return any(name in i.name.lower() for i in self.inventory)

    def get_item(self, name: str) -> "Item | None":
        name = name.lower()
        for item in self.inventory:
            if name in item.name.lower():
                return item
        return None

    def show_inventory(self) -> str:
        if not self.inventory:
            return "You are carrying nothing."
        lines = ["You are carrying:"]
        for item in self.inventory:
            lines.append(f"  \033[32m{item.name}\033[0m")
        return "\n".join(lines)

    def add_clue(self, clue: str):
        if clue not in self.clues_found:
            self.clues_found.append(clue)

    def show_clues(self) -> str:
        if not self.clues_found:
            return "You have found no clues yet."
        lines = ["Clues gathered:"]
        for clue in self.clues_found:
            lines.append(f"  • {clue}")
        return "\n".join(lines)

    # ── Score & Win ───────────────────────────────────────────────────
    def add_score(self, pts: int, event_id: str):
        if event_id not in self._scored:
            self._scored.add(event_id)
            self.score += pts

    def has_won(self) -> bool:
        return self.has_item("crown of eldoria") and \
               self.current_room.room_id == "great_hall"

    # ── Serialisation ────────────────────────────────────────────────
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "current_room": self.current_room.room_id,
            "inventory": [i.name for i in self.inventory],
            "health": self.health,
            "score": self.score,
            "scored": list(self._scored),
            "clues_found": self.clues_found,
        }

    @classmethod
    def from_dict(cls, data: dict, world: "World") -> "Player":
        room = world.get_room(data["current_room"])
        p = cls(data["name"], room)
        p.health = data.get("health", 100)
        p.score = data.get("score", 0)
        p._scored = set(data.get("scored", []))
        p.clues_found = data.get("clues_found", [])
        for iname in data.get("inventory", []):
            item = world.get_item(iname)
            if item:
                p.inventory.append(item)
        return p
