"""Player class for The Lost Crown of Eldoria."""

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
        self._score_events: set[str] = set()   # prevent double-scoring

    # ------------------------------------------------------------------
    # Movement
    # ------------------------------------------------------------------

    def move(self, direction: str) -> str:
        direction = direction.lower()
        room = self.current_room

        # Check secret exit
        if room.secret_exit:
            se = room.secret_exit
            if direction == se["direction"]:
                if se.get("locked"):
                    return "The passage is sealed. There must be a way to open it."
                from world import World  # avoid circular at module level
                # destination is resolved by caller (parser)
                return "__secret__"

        if direction not in room.exits:
            return f"You can't go {direction} from here."

        dest_id = room.exits[direction]
        return dest_id   # caller looks up new room

    # ------------------------------------------------------------------
    # Inventory
    # ------------------------------------------------------------------

    def take(self, item: "Item") -> str:
        if not item.takeable:
            return f"You can't take the {item.name}."
        self.current_room.remove_item(item)
        self.inventory.append(item)
        self.add_score(5, f"took_{item.name}")
        return f"You pick up the {item.name}."

    def drop(self, item: "Item") -> str:
        self.inventory = [i for i in self.inventory if i.name != item.name]
        self.current_room.add_item(item)
        return f"You drop the {item.name}."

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
        items = "\n  ".join(i.name for i in self.inventory)
        return f"You are carrying:\n  {items}"

    # ------------------------------------------------------------------
    # Score & Win Condition
    # ------------------------------------------------------------------

    def add_score(self, points: int, event_id: str):
        if event_id not in self._score_events:
            self._score_events.add(event_id)
            self.score += points

    def has_won(self) -> bool:
        return self.has_item("crown of eldoria") and \
               self.current_room.room_id == "great_hall"

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "current_room": self.current_room.room_id,
            "inventory": [i.name for i in self.inventory],
            "health": self.health,
            "score": self.score,
            "score_events": list(self._score_events),
        }

    @classmethod
    def from_dict(cls, data: dict, world: "World") -> "Player":
        room = world.get_room(data["current_room"])
        player = cls(data["name"], room)
        player.health = data.get("health", 100)
        player.score = data.get("score", 0)
        player._score_events = set(data.get("score_events", []))

        # Restore inventory items from world item definitions
        for item_name in data.get("inventory", []):
            item = world.get_item(item_name)
            if item:
                player.inventory.append(item)
        return player
