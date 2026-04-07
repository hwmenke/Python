"""
The Lost Crown of Eldoria — A Mystery Adventure Game
Inspired by classic King's Quest adventures.
"""

import json
import os
import sys

from world import World
from player import Player
from parser import CommandParser


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_banner():
    print("\033[33m" + "=" * 62 + "\033[0m")
    print("\033[33m" + "       ✦  THE LOST CROWN OF ELDORIA  ✦" + "\033[0m")
    print("\033[33m" + "           A Mystery Adventure Game" + "\033[0m")
    print("\033[33m" + "=" * 62 + "\033[0m")
    print()


def save_game(player: Player, world: World, filename: str = "savegame.json"):
    data = {"player": player.to_dict(), "world": world.to_dict()}
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)
    print("\033[32mGame saved.\033[0m")


def load_game(filename: str = "savegame.json"):
    if not os.path.exists(filename):
        print("No save file found.")
        return None
    with open(filename) as f:
        data = json.load(f)
    world = World()
    world.from_dict(data["world"])
    player = Player.from_dict(data["player"], world)
    print("\033[32mGame loaded.\033[0m")
    return player, world


def main_menu() -> str:
    clear_screen()
    print_banner()
    print("  1. New Game")
    print("  2. Load Game")
    print("  3. How to Play")
    print("  4. Quit")
    print()
    while True:
        choice = input("Choose an option: ").strip()
        if choice in ("1", "2", "3", "4"):
            return choice
        print("Invalid choice.")


def print_help():
    print()
    print("\033[36m--- COMMANDS -----------------------------------------------\033[0m")
    cmds = [
        ("go <dir>",            "Move north / south / east / west / up / down"),
        ("look",                "Describe your current location"),
        ("look at <object>",    "Examine an object, item, or person"),
        ("take <item>",         "Pick up an item"),
        ("drop <item>",         "Drop a carried item"),
        ("use <item>",          "Use an item"),
        ("use <item> on <obj>", "Use an item on something specific"),
        ("talk to <npc>",       "Speak with a character"),
        ("talk to <npc> about <topic>", "Ask about a specific topic"),
        ("inventory  /  i",     "List carried items"),
        ("score",               "Show score and health"),
        ("map",                 "Show the world map"),
        ("save  /  load",       "Save or load the game"),
        ("help  /  ?",          "Show this list"),
        ("quit",                "Exit the game"),
    ]
    for cmd, desc in cmds:
        print(f"  \033[33m{cmd:<28}\033[0m {desc}")
    print("\033[36m------------------------------------------------------------\033[0m")
    print()


def show_map(player: Player):
    current = player.current_room.room_id
    def mark(rid):
        return f"\033[32m[{rid}]\033[0m" if rid == current else f" {rid} "

    print()
    print("             " + mark("library"))
    print("                 |")
    print(mark("throne_room") + " --- " + mark("great_hall") + " --- " + mark("corridor"))
    print("                                     |          \\")
    print("                       " + mark("servants_quarters") + "   " + mark("harwick_study"))
    print("                             |")
    print("                   " + mark("secret_passage"))
    print("                             |")
    print("                       " + mark("royal_vault"))
    print()


def how_to_play():
    clear_screen()
    print_banner()
    text = """
  STORY
  -----
  The sacred Crown of Eldoria has vanished on the eve of the coronation.
  You are Roland, a scholar-turned-detective. The castle gates are sealed.
  Gather clues, interrogate suspects, and recover the crown!

  TIPS
  ----
  • Talk to every NPC, and ask them about multiple topics.
  • Read every note and book you find — clues are hidden in them.
  • Some exits only open after solving puzzles.
  • Bring the crown back to the Great Hall to win.

  SCORING
  -------
  Taking items ......... 5 pts each
  Finding the iron key . 15 pts
  Opening secret passage 25 pts
  Entering the passage . 20 pts
  Getting a confession . 30 pts
  Recovering the crown . 50 pts

  Press ENTER to return to the menu...
"""
    print(text)
    input()


def intro_story():
    clear_screen()
    print_banner()
    lines = [
        "The kingdom of Eldoria is in turmoil.",
        "",
        "The sacred Crown of Eldoria — passed down through generations",
        "of kings — has vanished from the Royal Vault. Without it,",
        "the coronation cannot proceed and the kingdom teeters on the",
        "edge of civil war.",
        "",
        "You are Roland, a young scholar and amateur detective,",
        "visiting the castle when the theft is discovered.",
        "The king's advisor, Lord Harwick, has sealed the castle gates.",
        "No one enters or leaves until the crown is found.",
        "",
        "\033[33mThe weight of a kingdom rests on your shoulders.\033[0m",
        "",
        "Press ENTER to begin your adventure...",
    ]
    for line in lines:
        print(" " + line)
    input()


def game_loop(player: Player, world: World):
    parser = CommandParser(player, world)
    clear_screen()
    print_banner()
    print(player.current_room.describe())

    while True:
        if player.has_won():
            print()
            print("\033[33m" + "*" * 62 + "\033[0m")
            print("\033[33m  CONGRATULATIONS!  You have solved the mystery!\033[0m")
            print("\033[33m  The Lost Crown of Eldoria has been returned!\033[0m")
            print(f"\033[33m  Final Score: {player.score}\033[0m")
            print("\033[33m" + "*" * 62 + "\033[0m")
            break

        if player.health <= 0:
            print("\n\033[31mYou have perished. Game over.\033[0m")
            break

        try:
            raw = input("\n\033[36m> \033[0m").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nFarewell, adventurer.")
            break

        if not raw:
            continue

        cmd = raw.lower()

        if cmd in ("quit", "exit"):
            print("Farewell, adventurer.")
            break
        elif cmd == "save":
            save_game(player, world)
        elif cmd == "load":
            result = load_game()
            if result:
                player, world = result
                parser = CommandParser(player, world)
                print(player.current_room.describe())
        elif cmd in ("help", "?"):
            print_help()
        elif cmd == "map":
            show_map(player)
        else:
            result = parser.parse(cmd)
            if result:
                print(result)


def main():
    while True:
        choice = main_menu()
        if choice == "4":
            print("Goodbye!")
            sys.exit(0)
        elif choice == "3":
            how_to_play()
            continue
        elif choice == "1":
            intro_story()
            world = World()
            player = Player("Roland", world.get_room("great_hall"))
        else:
            result = load_game()
            if result is None:
                print("Starting new game instead…")
                world = World()
                player = Player("Roland", world.get_room("great_hall"))
            else:
                player, world = result
        game_loop(player, world)
        break


if __name__ == "__main__":
    main()
