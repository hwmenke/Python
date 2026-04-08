# The Lost Crown of Eldoria

A King's Quest-inspired mystery text adventure. Play in your **browser** or in the **terminal**.

## Play in the Browser

Open `index.html` in any modern browser — no server required.

## Play in the Terminal

```bash
cd mystery_game_v2
python game.py
```
Requires Python 3.10+

## Story

The sacred Crown of Eldoria has vanished from the Royal Vault on the eve of the coronation. You are Roland, a visiting scholar turned detective. The castle gates are sealed — find the crown before civil war tears the kingdom apart.

## Commands

| Command | Description |
|---|---|
| `go <direction>` or `n/s/e/w/u/d` | Move between rooms |
| `look` / `look at <object>` | Examine surroundings or an item |
| `take <item>` / `drop <item>` | Pick up or put down items |
| `use <item>` / `use <item> on <thing>` | Use an item |
| `talk to <npc>` | Speak with a character |
| `talk to <npc> about <topic>` | Ask about a specific subject |
| `inventory` / `i` | Show carried items |
| `clues` | Show your clues notebook |
| `score` | Show score and health |
| `map` | Display the world map |
| `save` / `load` | Save or load your game |
| `help` / `?` | Show command list |
| `quit` | Exit the game |

## World Map

```
         [library]
              |
[throne] ─── [great_hall] ─── [corridor]
                                   |          \
                        [servants_q]    [harwick_study]
                               |
                        [secret_passage]
                               |
                          [royal_vault]
```

## Scoring

| Achievement | Points |
|---|---|
| Taking each item | 5 pts |
| Finding the iron key | 15 pts |
| Opening the secret passage | 25 pts |
| Entering the secret passage | 20 pts |
| Each key clue discovered | 5–30 pts |
| Getting Harwick's confession | 30 pts |
| Recovering the crown | 50 pts |

## File Structure

| File | Purpose |
|---|---|
| `index.html` | Standalone browser game (HTML + CSS + JS) |
| `game.py` | Terminal game entry point |
| `world.py` | All rooms, items, and NPCs |
| `room.py` | Room class |
| `item.py` | Item class |
| `npc.py` | NPC class with keyword dialogue |
| `player.py` | Player state, inventory, win condition |
| `parser.py` | Command parser and action resolver |
