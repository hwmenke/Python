#!/usr/bin/env python3
"""Arcane Chess - a terminal chess game with magical rune events.

Rules:
- Standard chess movement and check/checkmate enforcement.
- Simplified rules: no castling, no en passant, pawn promotion defaults to queen.
- Every few turns, runes appear and trigger effects when a piece lands on them.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple

Coord = Tuple[int, int]  # row, col
Move = Tuple[Coord, Coord]

FILES = "abcdefgh"
RANKS = "87654321"

PIECE_VALUES = {
    "P": 100,
    "N": 320,
    "B": 330,
    "R": 500,
    "Q": 900,
    "K": 20000,
}

RUNE_TYPES = ["warp", "heal", "blast"]


@dataclass
class Rune:
    kind: str
    pos: Coord


class ArcaneChess:
    def __init__(self) -> None:
        self.board: Dict[Coord, str] = {}
        self.to_move: str = "w"
        self.captured_white: List[str] = []
        self.captured_black: List[str] = []
        self.turn_count = 1
        self.runes: List[Rune] = []
        self._setup()
        self._spawn_runes()

    def _setup(self) -> None:
        back = "RNBQKBNR"
        for c, p in enumerate(back):
            self.board[(7, c)] = "w" + p
            self.board[(0, c)] = "b" + p
        for c in range(8):
            self.board[(6, c)] = "wP"
            self.board[(1, c)] = "bP"

    @staticmethod
    def inside(r: int, c: int) -> bool:
        return 0 <= r < 8 and 0 <= c < 8

    @staticmethod
    def color(piece: str) -> str:
        return piece[0]

    @staticmethod
    def ptype(piece: str) -> str:
        return piece[1]

    def render(self) -> str:
        lines = ["\n   a b c d e f g h"]
        rune_map = {r.pos: r.kind[0].upper() for r in self.runes}
        for r in range(8):
            row = [str(8 - r) + " "]
            for c in range(8):
                piece = self.board.get((r, c))
                if piece:
                    ch = piece[1].upper() if piece[0] == "w" else piece[1].lower()
                elif (r, c) in rune_map:
                    ch = rune_map[(r, c)]
                else:
                    ch = "."
                row.append(ch)
            lines.append(" ".join(row) + f"  {8-r}")
        lines.append("   a b c d e f g h")
        lines.append(f"Turn: {'White' if self.to_move == 'w' else 'Black'}")
        if self.runes:
            lines.append(
                "Runes: "
                + ", ".join(f"{r.kind}@{self.to_alg(r.pos)}" for r in self.runes)
            )
        lines.append("(W=warp H=heal B=blast)")
        return "\n".join(lines)

    def to_alg(self, pos: Coord) -> str:
        return f"{FILES[pos[1]]}{8 - pos[0]}"

    def from_alg(self, text: str) -> Optional[Coord]:
        if len(text) != 2 or text[0] not in FILES or text[1] not in "12345678":
            return None
        col = FILES.index(text[0])
        row = 8 - int(text[1])
        return row, col

    def parse_move(self, text: str) -> Optional[Move]:
        text = text.strip().lower()
        if len(text) == 4:
            a = self.from_alg(text[:2])
            b = self.from_alg(text[2:])
            if a and b:
                return a, b
        if len(text) == 5 and text[2] in " -x":
            a = self.from_alg(text[:2])
            b = self.from_alg(text[3:])
            if a and b:
                return a, b
        return None

    def king_pos(self, color: str) -> Optional[Coord]:
        for pos, piece in self.board.items():
            if piece == color + "K":
                return pos
        return None

    def in_check(self, color: str) -> bool:
        kpos = self.king_pos(color)
        if not kpos:
            return True
        enemy = "b" if color == "w" else "w"
        for move in self.generate_pseudo_moves(enemy):
            if move[1] == kpos:
                return True
        return False

    def generate_pseudo_moves(self, color: str) -> List[Move]:
        moves: List[Move] = []
        for (r, c), piece in self.board.items():
            if piece[0] != color:
                continue
            pt = piece[1]
            if pt == "P":
                dir_ = -1 if color == "w" else 1
                nr = r + dir_
                if self.inside(nr, c) and (nr, c) not in self.board:
                    moves.append(((r, c), (nr, c)))
                    start_row = 6 if color == "w" else 1
                    nr2 = r + 2 * dir_
                    if r == start_row and (nr2, c) not in self.board:
                        moves.append(((r, c), (nr2, c)))
                for dc in (-1, 1):
                    nc = c + dc
                    if self.inside(nr, nc):
                        target = self.board.get((nr, nc))
                        if target and target[0] != color:
                            moves.append(((r, c), (nr, nc)))
            elif pt == "N":
                for dr, dc in [
                    (-2, -1),
                    (-2, 1),
                    (-1, -2),
                    (-1, 2),
                    (1, -2),
                    (1, 2),
                    (2, -1),
                    (2, 1),
                ]:
                    nr, nc = r + dr, c + dc
                    if not self.inside(nr, nc):
                        continue
                    target = self.board.get((nr, nc))
                    if not target or target[0] != color:
                        moves.append(((r, c), (nr, nc)))
            elif pt in ("B", "R", "Q"):
                directions = []
                if pt in ("B", "Q"):
                    directions += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
                if pt in ("R", "Q"):
                    directions += [(-1, 0), (1, 0), (0, -1), (0, 1)]
                for dr, dc in directions:
                    nr, nc = r + dr, c + dc
                    while self.inside(nr, nc):
                        target = self.board.get((nr, nc))
                        if not target:
                            moves.append(((r, c), (nr, nc)))
                        else:
                            if target[0] != color:
                                moves.append(((r, c), (nr, nc)))
                            break
                        nr += dr
                        nc += dc
            elif pt == "K":
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if dr == dc == 0:
                            continue
                        nr, nc = r + dr, c + dc
                        if not self.inside(nr, nc):
                            continue
                        target = self.board.get((nr, nc))
                        if not target or target[0] != color:
                            moves.append(((r, c), (nr, nc)))
        return moves

    def generate_legal_moves(self, color: str) -> List[Move]:
        legal: List[Move] = []
        for mv in self.generate_pseudo_moves(color):
            state = self.snapshot()
            self._apply_move_no_checks(mv)
            if not self.in_check(color):
                legal.append(mv)
            self.restore(state)
        return legal

    def snapshot(self):
        return (
            dict(self.board),
            list(self.captured_white),
            list(self.captured_black),
            self.to_move,
            self.turn_count,
            [Rune(r.kind, r.pos) for r in self.runes],
        )

    def restore(self, state) -> None:
        (
            self.board,
            self.captured_white,
            self.captured_black,
            self.to_move,
            self.turn_count,
            self.runes,
        ) = state

    def _apply_move_no_checks(self, mv: Move) -> None:
        src, dst = mv
        piece = self.board.pop(src)
        captured = self.board.pop(dst, None)
        if captured:
            if captured[0] == "w":
                self.captured_white.append(captured)
            else:
                self.captured_black.append(captured)
        if piece[1] == "P" and (dst[0] == 0 or dst[0] == 7):
            piece = piece[0] + "Q"
        self.board[dst] = piece

    def apply_move(self, mv: Move) -> str:
        src, dst = mv
        piece = self.board[src]
        capture = self.board.get(dst)
        self._apply_move_no_checks(mv)
        event = self._trigger_rune_if_present(dst, piece[0])
        note = ""
        if capture:
            note += f"captured {capture}. "
        if event:
            note += event
        self.to_move = "b" if self.to_move == "w" else "w"
        self.turn_count += 1
        if self.turn_count % 4 == 0:
            self._spawn_runes()
        return note.strip()

    def _spawn_runes(self) -> None:
        self.runes.clear()
        empties = [(r, c) for r in range(8) for c in range(8) if (r, c) not in self.board]
        random.shuffle(empties)
        for kind in RUNE_TYPES:
            if empties:
                self.runes.append(Rune(kind, empties.pop()))

    def _trigger_rune_if_present(self, dst: Coord, mover_color: str) -> str:
        rune = next((r for r in self.runes if r.pos == dst), None)
        if not rune:
            return ""
        self.runes = [r for r in self.runes if r.pos != dst]
        if rune.kind == "warp":
            jumps = []
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == dc == 0:
                        continue
                    nr, nc = dst[0] + dr, dst[1] + dc
                    if not self.inside(nr, nc):
                        continue
                    target = self.board.get((nr, nc))
                    if not target or target[0] != mover_color:
                        jumps.append((nr, nc))
            if jumps:
                chosen = random.choice(jumps)
                piece = self.board.pop(dst)
                captured = self.board.pop(chosen, None)
                self.board[chosen] = piece
                if captured:
                    (self.captured_white if captured[0] == "w" else self.captured_black).append(
                        captured
                    )
                return f"Warp rune teleported piece to {self.to_alg(chosen)}!"
            return "Warp fizzled with nowhere to jump."

        if rune.kind == "heal":
            grave = self.captured_white if mover_color == "w" else self.captured_black
            pawns = [p for p in grave if p[1] == "P"]
            if not pawns:
                return "Heal rune glowed, but no pawn was available to revive."
            start_row = 6 if mover_color == "w" else 1
            free = [(start_row, c) for c in range(8) if (start_row, c) not in self.board]
            if not free:
                return "Heal rune had no free square on the pawn line."
            pos = random.choice(free)
            grave.remove(mover_color + "P")
            self.board[pos] = mover_color + "P"
            return f"Heal rune revived a pawn at {self.to_alg(pos)}."

        if rune.kind == "blast":
            enemy = "b" if mover_color == "w" else "w"
            targets = []
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == dc == 0:
                        continue
                    nr, nc = dst[0] + dr, dst[1] + dc
                    piece = self.board.get((nr, nc))
                    if piece and piece[0] == enemy and piece[1] != "K":
                        targets.append((nr, nc))
            if not targets:
                return "Blast rune erupted harmlessly."
            pos = random.choice(targets)
            piece = self.board.pop(pos)
            (self.captured_white if piece[0] == "w" else self.captured_black).append(piece)
            return f"Blast rune destroyed enemy {piece} at {self.to_alg(pos)}!"
        return ""

    def evaluate(self) -> int:
        score = 0
        for piece in self.board.values():
            val = PIECE_VALUES[piece[1]]
            score += val if piece[0] == "w" else -val
        score += len(self.generate_legal_moves("w")) * 2
        score -= len(self.generate_legal_moves("b")) * 2
        return score

    def ai_move(self, depth: int = 2) -> Move:
        color = self.to_move
        maximizing = color == "w"
        legal = self.generate_legal_moves(color)
        if not legal:
            raise RuntimeError("No legal moves")

        best_score = -math.inf if maximizing else math.inf
        best_moves: List[Move] = []

        for mv in legal:
            state = self.snapshot()
            self.apply_move(mv)
            score = self._minimax(depth - 1, -math.inf, math.inf, not maximizing)
            self.restore(state)

            if maximizing:
                if score > best_score:
                    best_score = score
                    best_moves = [mv]
                elif score == best_score:
                    best_moves.append(mv)
            else:
                if score < best_score:
                    best_score = score
                    best_moves = [mv]
                elif score == best_score:
                    best_moves.append(mv)

        return random.choice(best_moves)

    def _minimax(self, depth: int, alpha: float, beta: float, maximizing: bool) -> int:
        color = "w" if maximizing else "b"
        legal = self.generate_legal_moves(color)
        if depth == 0 or not legal:
            if not legal:
                if self.in_check(color):
                    return -99999 if maximizing else 99999
                return 0
            return self.evaluate()

        if maximizing:
            value = -math.inf
            for mv in legal:
                state = self.snapshot()
                self.apply_move(mv)
                value = max(value, self._minimax(depth - 1, alpha, beta, False))
                self.restore(state)
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return int(value)
        value = math.inf
        for mv in legal:
            state = self.snapshot()
            self.apply_move(mv)
            value = min(value, self._minimax(depth - 1, alpha, beta, True))
            self.restore(state)
            beta = min(beta, value)
            if alpha >= beta:
                break
        return int(value)

    def status(self) -> Optional[str]:
        legal = self.generate_legal_moves(self.to_move)
        if legal:
            return None
        if self.in_check(self.to_move):
            winner = "Black" if self.to_move == "w" else "White"
            return f"Checkmate! {winner} wins."
        return "Stalemate!"


def main() -> None:
    print("Arcane Chess")
    print("Enter moves like: e2e4. Type 'quit' to exit.")
    mode = input("Play as (w/b): ").strip().lower() or "w"
    human = "b" if mode.startswith("b") else "w"

    game = ArcaneChess()

    while True:
        print(game.render())
        end = game.status()
        if end:
            print(end)
            break

        if game.to_move == human:
            raw = input("Your move: ").strip()
            if raw.lower() in {"q", "quit", "exit"}:
                print("Goodbye.")
                break
            mv = game.parse_move(raw)
            if not mv:
                print("Could not parse move. Use format e2e4.")
                continue
            legal = game.generate_legal_moves(game.to_move)
            if mv not in legal:
                print("Illegal move.")
                continue
            note = game.apply_move(mv)
            print(f"You played {raw}. {note}")
        else:
            mv = game.ai_move(depth=2)
            note = game.apply_move(mv)
            print(f"AI played {game.to_alg(mv[0])}{game.to_alg(mv[1])}. {note}")


if __name__ == "__main__":
    random.seed()
    main()
