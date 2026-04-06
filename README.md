# Arcane Chess

A terminal chess game with a simple AI and magical rune tiles that make each game less predictable.

## Features
- Standard chess movement with legal move validation.
- Check/checkmate and stalemate detection.
- Human vs AI play in terminal.
- Rune events (`warp`, `heal`, `blast`) spawn periodically and trigger special effects.

## Run
```bash
python3 chess_game.py
```

## Controls
- Enter moves like `e2e4`.
- Type `quit` to exit.

## Notes
This version intentionally keeps the rules approachable:
- No castling.
- No en passant.
- Pawn promotions auto-convert to queens.
