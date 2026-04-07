"""Command parser — translates free-text input into game actions."""
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from player import Player
    from world import World

DIR_ALIASES = {"n": "north", "s": "south", "e": "east",
               "w": "west", "u": "up", "d": "down"}
DIRECTIONS = set(DIR_ALIASES) | set(DIR_ALIASES.values())


class CommandParser:
    def __init__(self, player: "Player", world: "World"):
        self.player = player
        self.world = world

    def parse(self, text: str) -> str:
        tokens = text.lower().split()
        if not tokens:
            return ""
        verb, rest = tokens[0], tokens[1:]

        if verb in DIRECTIONS:
            return self._go(DIR_ALIASES.get(verb, verb))

        dispatch = {
            "go": lambda: self._go(DIR_ALIASES.get(" ".join(rest), " ".join(rest))),
            "move": lambda: self._go(DIR_ALIASES.get(" ".join(rest), " ".join(rest))),
            "walk": lambda: self._go(DIR_ALIASES.get(" ".join(rest), " ".join(rest))),
            "look": lambda: self._look(rest),
            "examine": lambda: self._look(rest),
            "read": lambda: self._look(rest),
            "x": lambda: self._look(rest),
            "take": lambda: self._take(" ".join(rest)),
            "get": lambda: self._take(" ".join(rest)),
            "grab": lambda: self._take(" ".join(rest)),
            "pick": lambda: self._take_pick(rest),
            "drop": lambda: self._drop(" ".join(rest)),
            "put": lambda: self._drop(" ".join(rest)),
            "use": lambda: self._use(rest),
            "pull": lambda: self._use(rest),
            "push": lambda: self._use(rest),
            "open": lambda: self._use(rest),
            "talk": lambda: self._talk(rest),
            "speak": lambda: self._talk(rest),
            "ask": lambda: self._talk(rest),
            "inventory": lambda: self.player.show_inventory(),
            "i": lambda: self.player.show_inventory(),
            "clues": lambda: self.player.show_clues(),
            "score": lambda: (f"Score: \033[33m{self.player.score}\033[0m  "
                              f"Health: \033[32m{self.player.health}\033[0m"),
            "wait": lambda: "Time passes…",
        }

        handler = dispatch.get(verb)
        if handler:
            return handler()
        return (f'I don\'t understand "\033[31m{text}\033[0m". '
                f'Type \033[36mhelp\033[0m for a list of commands.')

    # ── Go ────────────────────────────────────────────────────────────
    def _go(self, direction: str) -> str:
        direction = direction.strip()
        result = self.player.move(direction)

        if result == "__secret__":
            se = self.player.current_room.secret_exit
            new_room = self.world.get_room(se["destination"])
            self.player.current_room = new_room
            self.player.add_score(20, "entered_secret_passage")
            return new_room.describe()

        if result.startswith("You can't") or result.startswith("The passage"):
            return result

        new_room = self.world.get_room(result)
        if new_room.locked:
            return "That way is blocked."
        self.player.current_room = new_room
        return new_room.describe()

    # ── Look ──────────────────────────────────────────────────────────
    def _look(self, args: list[str]) -> str:
        if not args or args[0] in ("around", "here"):
            return self.player.current_room.describe(brief=False)
        if args[0] in ("at", "the", "in", "inside"):
            args = args[1:]
        target = " ".join(args)
        item = (self.player.current_room.get_item(target)
                or self.player.get_item(target))
        if item:
            return item.describe()
        npc = self.player.current_room.get_npc(target)
        if npc:
            return npc.describe()
        return f"You don't see any {target} here."

    # ── Take ──────────────────────────────────────────────────────────
    def _take(self, target: str) -> str:
        target = target.strip().removeprefix("the ").strip()
        if not target:
            return "Take what?"
        item = self.player.current_room.get_item(target)
        if not item:
            return f"There's no {target} here to take."
        result = self.player.take(item)
        # Wolf's tooth reveals iron key
        if "tooth" in target:
            key = self.world.get_item("iron key")
            if key and not self.player.has_item("iron key"):
                self.player.inventory.append(key)
                self.player.add_score(15, "found_key")
                self.player.add_clue("Found iron key hidden in the wolf statue's tooth.")
                result += "\nInside the cavity you find an \033[32miron key\033[0m!"
        return result

    def _take_pick(self, args: list[str]) -> str:
        if args and args[0] == "up":
            args = args[1:]
        return self._take(" ".join(args))

    # ── Drop ──────────────────────────────────────────────────────────
    def _drop(self, target: str) -> str:
        target = target.strip().removeprefix("the ").strip()
        if not target:
            return "Drop what?"
        item = self.player.get_item(target)
        if not item:
            return f"You're not carrying any {target}."
        return self.player.drop(item)

    # ── Use ───────────────────────────────────────────────────────────
    def _use(self, args: list[str]) -> str:
        if not args:
            return "Use what?"
        on_idx = next((i for i, t in enumerate(args) if t == "on"), None)
        if on_idx is not None:
            item_name = " ".join(args[:on_idx]).removeprefix("the ").strip()
            target_name = " ".join(args[on_idx + 1:]).strip()
        else:
            item_name = " ".join(args).removeprefix("the ").strip()
            target_name = None

        item = self.player.get_item(item_name) or self.player.current_room.get_item(item_name)
        if not item:
            return f"You don't have a {item_name}."
        return self._resolve_use(item, target_name)

    def _resolve_use(self, item, target_name) -> str:
        room = self.player.current_room
        iname = item.name.lower()

        # Pull the hidden lever → open secret passage
        if "lever" in iname and room.room_id == "library":
            if room.secret_exit and room.secret_exit.get("locked"):
                room.secret_exit["locked"] = False
                self.player.add_score(25, "opened_secret_passage")
                self.player.add_clue("Pulled hidden lever; secret passage to vault now open.")
                return ((item.use_message or "You pull the lever.") +
                        "\nA hidden door in the floor swings open, "
                        "revealing a stone staircase going down!")

        # Iron key — flavour only (vault is already reachable via passage)
        if "key" in iname:
            return "The key might be used to open the outer vault door."

        # Search behind the tapestry
        if "tapestry" in iname and room.room_id == "throne_room":
            harwick = self.world.get_npc("lord harwick")
            crown = self.world.get_item("crown of eldoria")
            if harwick and harwick.has_confessed and crown and not self.player.has_item("crown of eldoria"):
                self.player.inventory.append(crown)
                self.player.add_score(50, "found_crown_tapestry")
                self.player.add_clue("Recovered the Crown of Eldoria from behind the tapestry.")
                return ("You pull the tapestry aside. A shallow alcove is revealed.\n"
                        "Inside, wrapped in velvet: the \033[33mCrown of Eldoria\033[0m!\n"
                        "You take it. Now return to the Great Hall!")
            if harwick and not harwick.has_confessed:
                return ("You look behind the tapestry. There is a shallow alcove — "
                        "but it's empty. Perhaps someone knows more about what's hidden here.")
            return "The tapestry is beautiful. It hangs slightly away from the wall."

        # Torch
        if "torch" in iname:
            return item.use_message or "You hold the torch aloft."

        # Poison vial — show to vault keeper for bonus clue
        if "poison" in iname:
            if any(n.name == "vault keeper" for n in room.npcs):
                self.player.add_score(10, "showed_poison_keeper")
                return ('You show the vial to the vault keeper. His eyes widen.\n'
                        '"So that\'s why I fell asleep! I was drugged!"')

        if item.use_message:
            return item.use_message
        return f"You use the {item.name}, but nothing obvious happens."

    # ── Talk ──────────────────────────────────────────────────────────
    def _talk(self, args: list[str]) -> str:
        clean = [t for t in args if t not in ("to", "with", "the")]
        if not clean:
            return "Talk to whom?"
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
        response = npc.talk(keyword)
        # Award clue points for key revelations
        if keyword:
            bonus = {
                "harwick":  ("clue_guard_harwick", 5,
                             "Guard mentioned Harwick acted suspiciously."),
                "vault":    ("clue_keeper_vault", 5,
                             "Vault keeper described the hidden lever mechanism."),
                "tapestry": ("clue_harwick_tapestry", 30,
                             "Lord Harwick confessed to hiding the crown behind the tapestry."),
                "poison":   ("clue_poison", 10,
                             "Discovered the vault keeper was drugged."),
            }
            for kw, (eid, pts, clue) in bonus.items():
                if kw in keyword:
                    self.player.add_score(pts, eid)
                    self.player.add_clue(clue)
        return response
