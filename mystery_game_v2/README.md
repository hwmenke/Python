# The Lost Crown of Eldoria

A King's Quest-style mystery text adventure playable in your browser **or** the terminal.

## Story

The sacred Crown of Eldoria — passed down through generations of kings — has vanished from the Royal Vault on the eve of the coronation. Without it, the coronation cannot proceed and the kingdom teeters on the edge of civil war.

You are Roland, a visiting scholar and amateur detective. The king's advisor, Lord Harwick, has sealed the castle gates. No one enters or leaves until the crown is found.

Interrogate suspects, gather clues, uncover secrets, and return the crown to the Great Hall!

## Play in Browser

```
open mystery_game_v2/index.html
```

No server required — the file is 100% self-contained HTML/CSS/JS with no external dependencies.

## Play in Terminal

```bash
cd mystery_game_v2
python game.py
```

Requires Python 3.10+.

## Commands

| Command | Description |
|---|---|
| `go <direction>` | Move north, south, east, west, up, or down |
| `n` / `s` / `e` / `w` / `u` / `d` | Shorthand movement |
| `look` | Describe your current location |
| `look at <object>` | Examine an item or NPC |
| `take <item>` | Pick up an item |
| `drop <item>` | Put down a carried item |
| `use <item>` | Use an item |
| `use <item> on <object>` | Use an item on a specific target |
| `talk to <npc>` | Speak with a character (default greeting) |
| `talk to <npc> about <topic>` | Ask about a specific subject |
| `inventory` / `i` | List carried items |
| `clues` | Show your clues notebook |
| `score` | Display score and health |
| `map` | Print the world map |
| `save` | Save game (browser: localStorage; terminal: savegame.json) |
| `load` | Load a saved game |
| `help` / `?` | Show command list |
| `quit` | Exit the game |

## World Map

```
           (library)
               |
(throne) ─── (great hall) ─── (corridor)
                                   |          \
                         (servants' quarters)  (harwick's study)
                                   |
                           (secret passage)
                                   |
                            (royal vault)
```

Start in the **Great Hall**. The secret passage is hidden — you must find and pull a lever to open it. Bring the **Crown of Eldoria** back to the Great Hall to win.

## Scoring

| Event | Points |
|---|---|
| Picking up each item | 5 |
| Finding the iron key (wolf's tooth) | 15 |
| Opening the secret passage (lever) | 25 |
| Entering the secret passage | 20 |
| Talking to an NPC for the first time | 2 |
| Guard reveals Harwick acted suspiciously | 5 |
| Vault keeper describes the lever mechanism | 5 |
| Showing the poison vial to the vault keeper | 10 |
| Vault keeper reveals he was drugged | 10 |
| Lord Harwick confesses (tapestry topic) | 30 |
| Recovering the Crown of Eldoria | 50 |

**Maximum possible score: 237+** (depending on items taken)

## File Structure

| File | Purpose |
|---|---|
| `index.html` | Standalone browser game — complete HTML/CSS/JS, no dependencies |
| `game.py` | Terminal entry point, main menu, game loop |
| `world.py` | Builds all rooms, items, and NPCs |
| `room.py` | Room class with exits and secret passage logic |
| `item.py` | Item class |
| `npc.py` | NPC class with keyword-based dialogue system |
| `player.py` | Player state, inventory, scoring, win condition |
| `parser.py` | Free-text command parser and action resolution |
