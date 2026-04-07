"""
The Lost Crown of Eldoria - A Mystery Adventure Game
Inspired by classic King's Quest adventures.
"""

import json
import os
import sys
from typing import Optional

from world import World
from player import Player
from parser import CommandParser


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def print_banner():
    print("=" * 60)
    print("       THE LOST CROWN OF ELDORIA")
    print("       A Mystery Adventure Game")
    print("=" * 60)
    print()


def save_game(player: Player, world: World, filename: str = "savegame.json"):
    data = {
        "player": player.to_dict(),
        "world": world.to_dict(),
    }
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)
    print("Game saved.")


def load_game(filename: str = "savegame.json") -> Optional[tuple]:
    if not os.path.exists(filename):
        print("No save file found.")
        return None
    with open(filename, "r") as f:
        data = json.load(f)
    world = World()
    world.from_dict(data["world"])
    player = Player.from_dict(data["player"], world)
    print("Game loaded.")
    return player, world


def main_menu() -> str:
    print_banner()
    print("1. New Game")
    print("2. Load Game")
    print("3. Quit")
    print()
    while True:
        choice = input("Choose an option: ").strip()
        if choice in ("1", "2", "3"):
            return choice
        print("Invalid choice. Enter 1, 2, or 3.")


def intro_story():
    clear_screen()
    print_banner()
    story = [
        "The kingdom of Eldoria is in turmoil.",
        "",
        "The sacred Crown of Eldoria — passed down through generations",
        "of kings — has vanished from the Royal Vault. Without it,",
        "the coronation cannot proceed, and the kingdom teeters on",
        "the edge of civil war.",
        "",
        "You are Roland, a young scholar and amateur detective,",
        "visiting the castle when the theft is discovered.",
        "The king's advisor, Lord Harwick, has sealed the castle gates.",
        "No one enters or leaves until the crown is found.",
        "",
        "The weight of a kingdom rests on your shoulders.",
        "Can you solve the mystery and restore order to Eldoria?",
        "",
        "Press ENTER to begin your adventure...",
    ]
    for line in story:
        print(line)
    input()


def game_loop(player: Player, world: World):
    parser = CommandParser(player, world)
    clear_screen()
    print_banner()
    print(player.current_room.describe())
    print()

    while True:
        if player.has_won():
            print()
            print("*" * 60)
            print("  CONGRATULATIONS! You have solved the mystery!")
            print("  The Lost Crown of Eldoria has been returned!")
            print("  The kingdom rejoices and you are hailed a hero!")
            print("*" * 60)
            break

        if player.health <= 0:
            print()
            print("You have perished. Game over.")
            break

        try:
            raw = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nFarewell, adventurer.")
            break

        if not raw:
            continue

        cmd = raw.lower()

        if cmd in ("quit", "exit"):
            print("Farewell, adventurer.")
            break
        elif cmd in ("save",):
            save_game(player, world)
        elif cmd in ("load",):
            result = load_game()
            if result:
                player, world = result
                parser = CommandParser(player, world)
                print(player.current_room.describe())
        elif cmd in ("help", "?"):
            print_help()
        else:
            result = parser.parse(cmd)
            if result:
                print(result)


def print_help():
    print()
    print("--- COMMANDS ---")
    print("  go <direction>       - Move (north, south, east, west, up, down)")
    print("  look / look at <obj> - Examine your surroundings or an object")
    print("  take <item>          - Pick up an item")
    print("  drop <item>          - Drop an item")
    print("  use <item>           - Use an item")
    print("  use <item> on <obj>  - Use item on something")
    print("  talk to <npc>        - Talk to a character")
    print("  inventory / i        - Show your inventory")
    print("  score                - Show your current score")
    print("  save                 - Save the game")
    print("  load                 - Load a saved game")
    print("  help / ?             - Show this help")
    print("  quit / exit          - Exit the game")
    print()


def main():
    choice = main_menu()

    if choice == "3":
        print("Goodbye!")
        sys.exit(0)

    if choice == "1":
        intro_story()
        world = World()
        player = Player("Roland", world.get_room("great_hall"))
    else:
        result = load_game()
        if result is None:
            print("Starting new game instead...")
            world = World()
            player = Player("Roland", world.get_room("great_hall"))
        else:
            player, world = result

    game_loop(player, world)


if __name__ == "__main__":
    main()
