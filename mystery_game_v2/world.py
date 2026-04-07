"""World: rooms, items, and NPCs for The Lost Crown of Eldoria."""

from room import Room
from item import Item
from npc import NPC


class World:
    def __init__(self):
        self.rooms: dict[str, Room] = {}
        self.items: dict[str, Item] = {}
        self.npcs: dict[str, NPC] = {}
        self._build()

    # ------------------------------------------------------------------
    def _build(self):
        # ── Items ──────────────────────────────────────────────────────
        items = [
            Item("torch",
                 "A lit torch that casts a warm orange glow.",
                 takeable=True,
                 use_message="You hold the torch aloft, illuminating the darkness."),
            Item("iron key",
                 "A heavy iron key with a crown etched on its bow.",
                 takeable=True,
                 use_message="You insert the key — it fits perfectly."),
            Item("crumpled note",
                 "A hastily written note:\n"
                 "  \"The old wolf's tooth hides what the crown desires.\n"
                 "   Seek the vault behind the tapestry of stars.\"",
                 takeable=True),
            Item("silver goblet",
                 "An ornate silver goblet, still half-full of wine.",
                 takeable=True),
            Item("dusty book",
                 "Titled 'History of Vault Mechanisms'. It describes a hidden lever "
                 "behind the fireplace in the library.",
                 takeable=True),
            Item("tapestry of stars",
                 "A magnificent tapestry depicting a night sky. "
                 "It hangs slightly away from the wall…",
                 takeable=False),
            Item("hidden lever",
                 "A small iron lever set into the stone behind the fireplace.",
                 takeable=False,
                 use_message="You pull the lever. Stone grinds on stone as a secret door swings open!"),
            Item("crown of eldoria",
                 "The legendary Crown of Eldoria! Gold and jewels glitter magnificently.",
                 takeable=True),
            Item("wolf statue",
                 "A stone statue of a snarling wolf. One tooth looks suspiciously loose…",
                 takeable=False),
            Item("wolf's tooth",
                 "A removable stone tooth from the wolf statue. "
                 "A cavity inside holds a small iron key!",
                 takeable=True),
            Item("coil of rope",
                 "A sturdy coil of rope, about 20 feet long.",
                 takeable=True,
                 use_message="You secure the rope and use it to descend."),
            Item("royal seal",
                 "The king's personal wax seal stamp. Could prove ownership of important documents.",
                 takeable=True),
            Item("poison vial",
                 "A small vial labelled 'sleeping draught'. Someone wanted the vault keeper out of the way.",
                 takeable=True),
        ]
        for item in items:
            self.items[item.name] = item

        # ── NPCs ───────────────────────────────────────────────────────
        guard = NPC(
            "castle guard",
            "A stern guard in polished armour, blocking the main doors.",
            dialogue={
                "default":  "Halt! Castle on lockdown by order of Lord Harwick. No passage.",
                "crown":    "Last seen at the feast. Lord Harwick dismissed the vault keeper "
                            "this morning — suspicious timing, if you ask me.",
                "harwick":  "He's been in the treasury twice this week. Very peculiar.",
                "vault":    "Through the great hall, behind Lord Harwick's study. You'll need "
                            "the iron key to open the outer door.",
                "key":      "The vault master key went missing last night — the vault keeper "
                            "would know more.",
                "sleeping": "Someone slipped a draught into the vault keeper's evening wine. "
                            "That's why he dozed off and missed the theft.",
            }
        )

        lord_harwick = NPC(
            "lord harwick",
            "A tall man in fine robes. His eyes dart nervously as you approach.",
            dialogue={
                "default":  "This is preposterous! I am managing a crisis. Leave me.",
                "crown":    "I know nothing about the crown's disappearance. Stop pestering me!",
                "key":      "That key… where did you find that? It should be locked away!",
                "poison":   "That— how did you— fine. I needed the vault keeper out of the way "
                            "for one night. I did not harm him permanently.",
                "tapestry": "You've been snooping. Very well — you've caught me. I hid the crown "
                            "to delay the coronation and extend my own regency. The crown is in "
                            "the alcove behind the tapestry in the throne room. I am deeply ashamed.",
                "note":     "I wrote no such note. Someone else knows about the hiding place.",
            },
            quest_trigger="tapestry"
        )

        maid = NPC(
            "chamber maid",
            "A young maid who looks frightened but tries to appear composed.",
            dialogue={
                "default":  "Oh! You startled me. Just doing my duties, sir.",
                "crown":    "I saw Lord Harwick near the vault very late last night, "
                            "carrying something wrapped in cloth.",
                "note":     "I found that under Lord Harwick's door this morning. "
                            "I was going to hand it to the guard.",
                "harwick":  "He's been here 20 years. I never thought him capable of this.",
                "poison":   "I served Lord Harwick's table last night. He poured the vault keeper's "
                            "wine himself. I thought nothing of it at the time.",
            }
        )

        vault_keeper = NPC(
            "vault keeper",
            "An elderly man sitting on a bench, looking utterly dejected.",
            dialogue={
                "default":  "They dismissed me without cause after 30 years of service!",
                "key":      "That is the vault master key! Harwick confiscated it last night. "
                            "How did you recover it?",
                "vault":    "The vault has two locks. The iron key opens the outer door. "
                            "The inner chamber needs the hidden lever in the library — "
                            "I installed it myself as a failsafe.",
                "poison":   "So that's why I fell asleep at my post… I never drink on duty. "
                            "Someone drugged me. This changes everything.",
                "crown":    "I've guarded that crown for 30 years. I would never let it be stolen.",
            }
        )

        for npc in [guard, lord_harwick, maid, vault_keeper]:
            self.npcs[npc.name] = npc

        # ── Rooms ──────────────────────────────────────────────────────
        great_hall = Room(
            "great_hall", "The Great Hall",
            "You stand in the grand Great Hall of Castle Eldoria. Massive stone columns "
            "flank a long banquet table still cluttered with last night's feast. "
            "A crackling fireplace dominates the north wall. "
            "Exits lead east to the corridor, west to the throne room, and north to the library.",
            exits={"east": "corridor", "west": "throne_room", "north": "library"},
        )
        great_hall.add_item(self.items["silver goblet"])
        great_hall.add_npc(guard)

        corridor = Room(
            "corridor", "East Corridor",
            "A long stone corridor lined with portraits of past kings. "
            "Torchlight flickers on the walls. "
            "West leads to the Great Hall, north to the servants' quarters, "
            "south to Lord Harwick's study.",
            exits={"west": "great_hall", "north": "servants_quarters", "south": "harwick_study"},
        )
        corridor.add_npc(maid)

        throne_room = Room(
            "throne_room", "The Throne Room",
            "The magnificent Throne Room. A golden throne sits on a raised dais. "
            "The famous tapestry of stars hangs on the east wall, slightly askew. "
            "East leads back to the Great Hall.",
            exits={"east": "great_hall"},
        )
        throne_room.add_item(self.items["tapestry of stars"])

        library = Room(
            "library", "The Royal Library",
            "Floor-to-ceiling bookshelves line every wall. A cold fireplace occupies "
            "the west wall. Dust motes float in the dim light. "
            "South leads back to the Great Hall.",
            exits={"south": "great_hall"},
        )
        library.add_item(self.items["dusty book"])
        library.add_item(self.items["hidden lever"])
        library.secret_exit = {
            "trigger_item": "hidden lever",
            "direction": "down",
            "destination": "secret_passage",
            "locked": True,
        }

        servants_quarters = Room(
            "servants_quarters", "Servants' Quarters",
            "A modest room with several small beds and a wooden chest. "
            "The south door leads back to the corridor.",
            exits={"south": "corridor"},
        )
        servants_quarters.add_item(self.items["crumpled note"])
        servants_quarters.add_item(self.items["coil of rope"])
        servants_quarters.add_item(self.items["torch"])
        servants_quarters.add_npc(vault_keeper)

        harwick_study = Room(
            "harwick_study", "Lord Harwick's Study",
            "A richly furnished study. Maps and ledgers cover a large oak desk. "
            "A wolf statue stands ominously in the corner. "
            "A glass cabinet holds a royal seal. "
            "North leads back to the corridor.",
            exits={"north": "corridor"},
        )
        harwick_study.add_item(self.items["wolf statue"])
        harwick_study.add_item(self.items["royal seal"])
        harwick_study.add_item(self.items["poison vial"])
        harwick_study.add_npc(lord_harwick)

        secret_passage = Room(
            "secret_passage", "Secret Passage",
            "A narrow stone passage lit by a single wall sconce. "
            "The air smells of old stone and secrets. "
            "Up leads back to the library; north leads to the royal vault.",
            exits={"up": "library", "north": "royal_vault"},
        )
        secret_passage.locked = True

        royal_vault = Room(
            "royal_vault", "The Royal Vault",
            "The inner sanctum of the castle's most prized possessions. "
            "Empty display cases line the walls. On a central pedestal, "
            "wrapped in velvet, sits the unmistakable glitter of gold.",
            exits={"south": "secret_passage"},
        )
        royal_vault.add_item(self.items["crown of eldoria"])

        for room in [great_hall, corridor, throne_room, library,
                     servants_quarters, harwick_study, secret_passage, royal_vault]:
            self.rooms[room.room_id] = room

    # ------------------------------------------------------------------
    def get_room(self, rid: str) -> Room:
        return self.rooms[rid]

    def get_item(self, name: str):
        return self.items.get(name)

    def get_npc(self, name: str):
        return self.npcs.get(name)

    # ------------------------------------------------------------------
    def to_dict(self) -> dict:
        return {"rooms": {rid: r.to_dict() for rid, r in self.rooms.items()}}

    def from_dict(self, data: dict):
        for rid, rdata in data["rooms"].items():
            if rid in self.rooms:
                self.rooms[rid].from_dict(rdata)
