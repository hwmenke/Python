"""
Command parser for The Lost Crown of Eldoria.
Translates free-text player input into game actions.
"""

from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from player import Player
    from world import World


class CommandParser:
    DIRECTIONS = {"north", "south", "east", "west", "up", "down",
                  "n", "s", "e", "w", "u", "d"}
    DIR_ALIASES = {"n": "north", "s": "south", "e": "east", "w": "west",
                   "u": "up", "d": "down"}

    def __init__(self, player: "Player", world: "World"):
        self.player = player
        self.world = world

    # ------------------------------------------------------------------
    # Entry point
    # ------------------------------------------------------------------

    def parse(self, text: str) -> str:
        tokens = text.lower().split()
        if not tokens:
            return ""

        verb = tokens[0]
        rest = tokens[1:]

        # Single-word direction shortcuts
        if verb in self.DIRECTIONS:
            return self._go(self.DIR_ALIASES.get(verb, verb))

        handlers = {
            "go":       lambda: self._go(" ".join(rest)),
            "move":     lambda: self._go(" ".join(rest)),
            "walk":     lambda: self._go(" ".join(rest)),
            "look":     lambda: self._look(rest),
            "examine":  lambda: self._look(rest),
            "x":        lambda: self._look(rest),
            "take":     lambda: self._take(" ".join(rest)),
            "get":      lambda: self._take(" ".join(rest)),
            "pick":     lambda: self._take_pick(rest),
            "drop":     lambda: self._drop(" ".join(rest)),
            "use":      lambda: self._use(rest),
            "pull":     lambda: self._use(rest),
            "push":     lambda: self._use(rest),
            "talk":     lambda: self._talk(rest),
            "speak":    lambda: self._talk(rest),
            "ask":      lambda: self._talk(rest),
            "inventory":lambda: self.player.show_inventory(),
            "i":        lambda: self.player.show_inventory(),
            "score":    lambda: f"Score: {self.player.score}  Health: {self.player.health}",
            "wait":     lambda: "Time passes...",
        }

        handler = handlers.get(verb)
        if handler:
            return handler()
        return f'I don\'t understand "{text}". Type HELP for a list of commands.'

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def _go(self, direction: str) -> str:
        direction = direction.strip()
        direction = self.DIR_ALIASES.get(direction, direction)

        result = self.player.move(direction)

        if result == "__secret__":
            se = self.player.current_room.secret_exit
            new_room = self.world.get_room(se["destination"])
            self.player.current_room = new_room
            self.player.add_score(20, "entered_secret_passage")
            return new_room.describe()

        if result.startswith("You can't") or result.startswith("The passage"):
            return result

        # result is a room_id
        new_room = self.world.get_room(result)
        if new_room.locked:
            return "That way is blocked."
        self.player.current_room = new_room
        return new_room.describe()

    def _look(self, args: list[str]) -> str:
        if not args or args == ["around"] or args == ["here"]:
            return self.player.current_room.describe(brief=False)

        # strip leading prepositions
        if args[0] in ("at", "the", "in", "inside"):
            args = args[1:]
        target = " ".join(args)

        # Check room items
        item = self.player.current_room.get_item(target)
        if item:
            return item.describe()

        # Check inventory items
        item = self.player.get_item(target)
        if item:
            return item.describe()

        # Check NPCs
        npc = self.player.current_room.get_npc(target)
        if npc:
            return npc.describe()

        return f"You don't see any {target} here."

    def _take(self, target: str) -> str:
        target = target.strip().lstrip("the ")
        if not target:
            return "Take what?"

        item = self.player.current_room.get_item(target)
        if not item:
            return f"There's no {target} here to take."

        result = self.player.take(item)

        # Special: taking wolf's tooth reveals the key
        if "tooth" in target:
            key = self.world.get_item("iron key")
            if key and key not in self.player.inventory:
                self.player.inventory.append(key)
                self.player.add_score(15, "found_key")
                result += "\nInside the cavity you find an iron key!"

        return result

    def _take_pick(self, args: list[str]) -> str:
        if args and args[0] == "up":
            args = args[1:]
        return self._take(" ".join(args))

    def _drop(self, target: str) -> str:
        target = target.strip().lstrip("the ")
        if not target:
            return "Drop what?"

        item = self.player.get_item(target)
        if not item:
            return f"You're not carrying any {target}."
        return self.player.drop(item)

    def _use(self, args: list[str]) -> str:
        if not args:
            return "Use what?"

        # Parse "use X on Y"
        on_idx = None
        for i, t in enumerate(args):
            if t == "on":
                on_idx = i
                break

        if on_idx is not None:
            item_name = " ".join(args[:on_idx]).strip()
            target_name = " ".join(args[on_idx + 1:]).strip()
        else:
            item_name = " ".join(args).strip()
            target_name = None

        item_name = item_name.lstrip("the ")

        # Find item in inventory or room
        item = self.player.get_item(item_name)
        if not item:
            item = self.player.current_room.get_item(item_name)
        if not item:
            return f"You don't have a {item_name}."

        return self._resolve_use(item, target_name)

    def _resolve_use(self, item, target_name: str | None) -> str:
        room = self.player.current_room
        iname = item.name.lower()

        # -- Hidden lever: open secret passage --
        if "lever" in iname and room.room_id == "library":
            if room.secret_exit and room.secret_exit.get("locked"):
                room.secret_exit["locked"] = False
                self.player.add_score(25, "opened_secret_passage")
                return (item.use_message or "You pull the lever.") + \
                       "\nA hidden door in the floor swings open, revealing a stone staircase!"

        # -- Iron key: unlock secret passage entrance if already open --
        if "key" in iname:
            if target_name and "door" in target_name:
                return "The key fits but there's nothing to unlock here."
            return "You hold up the key. It might open something important."

        # -- Torch: light up dark areas --
        if "torch" in iname:
            return item.use_message or "You hold the torch aloft."

        # -- Tapestry: search behind it --
        if "tapestry" in iname:
            if self.player.current_room.room_id == "throne_room":
                crown = self.world.get_item("crown of eldoria")
                # Crown should already be in vault, this is a dead end unless Harwick confessed
                harwick = self.world.get_npc("lord harwick")
                if harwick and harwick.has_confessed:
                    # Crown was moved here as part of confession reveal
                    if crown and crown not in self.player.inventory:
                        self.player.inventory.append(crown)
                        self.player.add_score(50, "found_crown_tapestry")
                        return ("You pull the tapestry aside. A small alcove is revealed.\n"
                                "Inside, wrapped in velvet: the Crown of Eldoria!\n"
                                "You take it. Now return to the Great Hall!")
                return ("You look behind the tapestry. There is a shallow alcove — "
                        "but it is empty. Perhaps you need more information first.")
            return "You reach out and touch the tapestry. It's beautiful."

        # -- Rope: use in various rooms --
        if "rope" in iname:
            return "You coil the rope — it might be useful somewhere."

        # -- Crown in great hall: win condition --
        if "crown" in iname and room.room_id == "great_hall":
            return ("You hold up the Crown of Eldoria in the Great Hall!\n"
                    "The assembled courtiers gasp in amazement.")

        # Generic fallback
        if item.use_message:
            return item.use_message
        return f"You use the {item.name}, but nothing obvious happens."

    def _talk(self, args: list[str]) -> str:
        # Strip leading "to / with / the"
        clean = [t for t in args if t not in ("to", "with", "the")]
        if not clean:
            return "Talk to whom?"

        # Last token might be a keyword after "about"
        keyword = None
        if "about" in clean:
            idx = clean.index("about")
            keyword = " ".join(clean[idx + 1:])
            clean = clean[:idx]

        npc_name = " ".join(clean)
        npc = self.player.current_room.get_npc(npc_name)
        if not npc:
            return f"There is no {npc_name} here."

        self.player.add_score(2, f"talked_{npc.name}")

        if keyword:
            response = npc.talk(keyword)
        else:
            response = npc.talk()

        # Score bonus for extracting key clues
        clue_events = {
            "harwick": ("talked_guard_harwick", 5),
            "vault":   ("talked_keeper_vault", 5),
            "tapestry":("talked_harwick_tapestry", 30),
        }
        if keyword:
            for clue_key, (event_id, pts) in clue_events.items():
                if clue_key in (keyword or ""):
                    self.player.add_score(pts, event_id)

        return response
