"""
World definition — rooms, items, and NPCs for The Lost Crown of Eldoria.
"""

from room import Room
from item import Item
from npc import NPC


class World:
    def __init__(self):
        self.rooms: dict[str, Room] = {}
        self.items: dict[str, Item] = {}
        self.npcs: dict[str, NPC] = {}
        self._build_world()

    # ------------------------------------------------------------------
    # Builder
    # ------------------------------------------------------------------

    def _build_world(self):
        # --- Items ---
        torch = Item(
            "torch", "A lit torch that casts a warm orange glow.",
            takeable=True, use_message="You hold the torch aloft, illuminating the darkness."
        )
        key = Item(
            "iron key", "A heavy iron key with a crown etched on its bow.",
            takeable=True, use_message="You insert the key into the lock..."
        )
        note = Item(
            "crumpled note",
            "A hastily written note that reads:\n"
            "  'The old wolf's tooth hides what the crown desires.\n"
            "   Seek the vault behind the tapestry of stars.'",
            takeable=True
        )
        goblet = Item(
            "silver goblet", "An ornate silver goblet, still half full of wine.",
            takeable=True
        )
        book = Item(
            "dusty book",
            "A book titled 'History of the Vault Mechanisms'. "
            "It describes a hidden lever behind the fireplace in the library.",
            takeable=True
        )
        tapestry = Item(
            "tapestry of stars",
            "A magnificent tapestry depicting a night sky full of constellations. "
            "You notice it hangs slightly away from the wall...",
            takeable=False
        )
        lever = Item(
            "hidden lever",
            "A small iron lever set into the stone behind the fireplace.",
            takeable=False,
            use_message="You pull the lever. A grinding sound echoes as a secret door swings open!"
        )
        crown = Item(
            "crown of eldoria",
            "The legendary Crown of Eldoria! Gold and jewels glitter magnificently.",
            takeable=True
        )
        wolf_statue = Item(
            "wolf statue",
            "A stone statue of a snarling wolf. One of its teeth looks loose...",
            takeable=False
        )
        loose_tooth = Item(
            "wolf's tooth",
            "A removable stone tooth from the wolf statue. Something is tucked inside the cavity — "
            "an iron key!",
            takeable=True
        )
        rope = Item(
            "coil of rope", "A sturdy coil of rope, about 20 feet long.",
            takeable=True, use_message="You secure the rope and use it to climb."
        )

        for item in [torch, key, note, goblet, book, tapestry, lever, crown,
                     wolf_statue, loose_tooth, rope]:
            self.items[item.name] = item

        # --- NPCs ---
        guard = NPC(
            "castle guard",
            "A stern-looking guard in full armor.",
            dialogue={
                "default": "Halt! The castle is on lockdown by order of Lord Harwick. "
                           "No one may pass without clearance.",
                "crown":   "The crown? It was last seen at the feast last night. "
                           "Lord Harwick dismissed the vault keeper this morning — strange timing.",
                "harwick": "Lord Harwick has been acting peculiar since the king fell ill. "
                           "He's been in the treasury twice this week.",
                "vault":   "The vault is through the great hall, behind Lord Harwick's study. "
                           "You'll need the iron key.",
            }
        )
        lord_harwick = NPC(
            "lord harwick",
            "A tall man in fine robes, his eyes dart nervously as you approach.",
            dialogue={
                "default": "This is preposterous! I am trying to manage a crisis here. "
                           "Leave me be.",
                "crown":   "I know nothing about the crown's disappearance. "
                           "Now stop pestering me!",
                "key":     "That key... where did you find that? It should be locked away!",
                "tapestry":"You've been snooping, I see. Very well — you've caught me. "
                           "I hid the crown to delay the coronation, to extend my own regency. "
                           "The crown is behind the tapestry in the throne room. "
                           "I am... deeply ashamed.",
            },
            quest_trigger="tapestry"
        )
        maid = NPC(
            "chamber maid",
            "A young maid who looks frightened but tries to appear calm.",
            dialogue={
                "default": "Oh! You startled me. I'm just doing my duties.",
                "crown":   "I saw Lord Harwick near the vault last night, very late. "
                           "He was carrying something wrapped in cloth.",
                "note":    "That note? I found it under Lord Harwick's door this morning. "
                           "I was going to give it to the guard.",
                "harwick": "He's been here 20 years. I never thought him capable of this.",
            }
        )
        vault_keeper = NPC(
            "vault keeper",
            "An elderly man sitting on a bench, looking dejected.",
            dialogue={
                "default": "They dismissed me this morning without cause. 30 years of service!",
                "key":     "That is the vault master key! Lord Harwick confiscated it from me "
                           "last night. How did you get it?",
                "vault":   "The vault has two locks. The key opens the outer door. "
                           "The inner chamber needs the lever in the library — "
                           "I installed it myself as a precaution.",
            }
        )

        for npc in [guard, lord_harwick, maid, vault_keeper]:
            self.npcs[npc.name] = npc

        # --- Rooms ---
        great_hall = Room(
            "great_hall",
            "The Great Hall",
            "You stand in the grand Great Hall of Castle Eldoria. Massive stone columns "
            "flank a long banquet table still cluttered with last night's feast. "
            "A large fireplace dominates the north wall. Exits lead east to the "
            "corridor, west to the throne room, and north to the library.",
            exits={"east": "corridor", "west": "throne_room", "north": "library"},
        )
        great_hall.add_item(goblet)
        great_hall.add_npc(guard)

        corridor = Room(
            "corridor",
            "East Corridor",
            "A long stone corridor lined with portraits of past kings. "
            "Torchlight flickers along the walls. To the west is the Great Hall, "
            "north leads to the servants' quarters, and south to Harwick's study.",
            exits={"west": "great_hall", "north": "servants_quarters", "south": "harwick_study"},
        )
        corridor.add_npc(maid)

        throne_room = Room(
            "throne_room",
            "The Throne Room",
            "The magnificent Throne Room. A golden throne sits on a raised dais. "
            "The famous tapestry of stars hangs on the east wall. "
            "To the east is the Great Hall.",
            exits={"east": "great_hall"},
        )
        throne_room.add_item(tapestry)

        library = Room(
            "library",
            "The Royal Library",
            "Floor-to-ceiling bookshelves line every wall. A large fireplace "
            "sits cold and dark on the west wall. Dust motes float in the dim light. "
            "South leads back to the Great Hall.",
            exits={"south": "great_hall"},
        )
        library.add_item(book)
        library.add_item(lever)
        library.secret_exit = {"trigger_item": "hidden lever", "direction": "down",
                               "destination": "secret_passage", "locked": True}

        servants_quarters = Room(
            "servants_quarters",
            "Servants' Quarters",
            "A modest room with several small beds and a wooden chest. "
            "The south corridor leads back to the east corridor.",
            exits={"south": "corridor"},
        )
        servants_quarters.add_item(note)
        servants_quarters.add_item(rope)
        servants_quarters.add_npc(vault_keeper)

        harwick_study = Room(
            "harwick_study",
            "Lord Harwick's Study",
            "A richly furnished study. Maps and ledgers cover a large oak desk. "
            "A wolf statue stands in the corner. North leads back to the corridor.",
            exits={"north": "corridor"},
        )
        harwick_study.add_item(wolf_statue)
        harwick_study.add_npc(lord_harwick)

        secret_passage = Room(
            "secret_passage",
            "Secret Passage",
            "A narrow stone passage lit by a single wall sconce. "
            "The air smells of old stone and secrets. "
            "Up leads back to the library; ahead (north) leads to the royal vault.",
            exits={"up": "library", "north": "royal_vault"},
        )
        secret_passage.locked = True

        royal_vault = Room(
            "royal_vault",
            "The Royal Vault",
            "The inner sanctum of the castle's most prized possessions. "
            "Empty display cases line the walls — but on a central pedestal, "
            "wrapped in velvet cloth, sits the unmistakable glitter of gold.",
            exits={"south": "secret_passage"},
        )
        royal_vault.add_item(crown)

        for room in [great_hall, corridor, throne_room, library,
                     servants_quarters, harwick_study, secret_passage, royal_vault]:
            self.rooms[room.room_id] = room

    # ------------------------------------------------------------------
    # Accessors
    # ------------------------------------------------------------------

    def get_room(self, room_id: str) -> Room:
        return self.rooms[room_id]

    def get_item(self, name: str) -> "Item | None":
        return self.items.get(name)

    def get_npc(self, name: str) -> "NPC | None":
        return self.npcs.get(name)

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict:
        return {
            "rooms": {rid: r.to_dict() for rid, r in self.rooms.items()},
        }

    def from_dict(self, data: dict):
        for rid, rdata in data["rooms"].items():
            if rid in self.rooms:
                self.rooms[rid].from_dict(rdata)
