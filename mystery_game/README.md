# The Lost Crown of Eldoria

A text-based mystery adventure game inspired by classic King's Quest adventures.

## Story

The sacred Crown of Eldoria has vanished from the Royal Vault on the eve of the coronation. You are Roland, a visiting scholar turned amateur detective, tasked with solving the mystery before civil war tears the kingdom apart.

## How to Play

```bash
cd mystery_game
python game.py
```

Requires **Python 3.10+** (uses `match`-free typing; `str | None` union syntax).

## Commands

| Command | Description |
|---|---|
| `go <direction>` | Move north, south, east, west, up, or down |
| `look` | Describe your current location |
| `look at <object>` | Examine an object or NPC |
| `take <item>` | Pick up an item |
| `drop <item>` | Drop an item |
| `use <item>` | Use an item |
| `use <item> on <object>` | Use an item on something |
| `talk to <npc>` | Speak with a character |
| `talk to <npc> about <topic>` | Ask about a specific topic |
| `inventory` / `i` | List carried items |
| `score` | Show score and health |
| `save` | Save the game |
| `load` | Load a saved game |
| `help` / `?` | Show command list |
| `quit` / `exit` | Exit the game |

## World Map

```
         [Library]
              |
[Throne] - [Great Hall] - [Corridor]
                              |      \
                        [Servants']  [Harwick's Study]
                              |
                        (Secret Passage)
                              |
                        [Royal Vault]
```

## Tips

- Talk to everyone, and ask about multiple topics.
- Read everything you find — notes and books hold vital clues.
- Some exits only appear after solving puzzles.
- Bring the crown back to the Great Hall to win!

## Scoring

| Action | Points |
|---|---|
| Taking items | 5 each |
| Finding the iron key | 15 |
| Opening the secret passage | 25 |
| Entering the secret passage | 20 |
| Getting a confession | 30 |
| Recovering the crown | 50 |

## Files

| File | Purpose |
|---|---|
| `game.py` | Main entry point, menu, game loop |
| `world.py` | Builds all rooms, items, and NPCs |
| `room.py` | Room class |
| `item.py` | Item class |
| `npc.py` | NPC class with dialogue system |
| `player.py` | Player state, inventory, win condition |
| `parser.py` | Command parser and action resolution |
