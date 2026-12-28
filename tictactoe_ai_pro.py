"""
==========================================================================
 TIC-TAC-TOE AI — Professional Edition
 Artificial Intelligence | Adversarial Search Project (Assignment 4, CLO3)
==========================================================================

ARCHITECTURE OVERVIEW (for Viva explanation):
--------------------------------------------------------------------------
This project follows clean OOP design principles instead of writing one
big script full of loose functions:

    Board            -> represents game state only (SRP: Single Responsibility)
    SearchStrategy    -> abstract base class (Strategy Pattern)
        MinimaxStrategy      -> plain Minimax (no pruning)
        AlphaBetaStrategy    -> Minimax + Alpha-Beta Pruning
    SearchResult      -> dataclass holding move/nodes/time (clean data transfer)
    GameEngine        -> orchestrates turns, win detection, scoring
    ScoreBoard        -> tracks + persists match statistics to a JSON file
    TicTacToeGUI      -> Tkinter presentation layer (knows NOTHING about
                          Minimax internals — it only calls GameEngine)

Why this matters for AI concepts:
    Both MinimaxStrategy and AlphaBetaStrategy implement the SAME
    interface (`choose_move`), so the GameEngine can swap between them
    at runtime without any code change elsewhere — this is exactly how
    you'd plug in a different adversarial-search algorithm in a real
    AI system (e.g. swapping Alpha-Beta for Monte Carlo Tree Search).

    - Minimax:      explores the full game tree, O tries to maximize
                     the heuristic score, X tries to minimize it.
    - Alpha-Beta:   identical guarantees as Minimax (same move, same
                     score) but skips branches that cannot change the
                     outcome, using two bounds (alpha = best already
                     guaranteed for MAX, beta = best already guaranteed
                     for MIN). When beta <= alpha, further search in
                     that branch is provably useless -> prune it.
    - Heuristic:     leaf evaluation is +10 (AI wins), -10 (Human wins),
                     0 (draw) — the only knowledge the agent needs since
                     Tic-Tac-Toe's tree is small enough to solve exactly.
==========================================================================
"""

from __future__ import annotations

import json
import time
import tkinter as tk
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from tkinter import messagebox
from typing import List, Optional, Tuple


# ==========================================================================
# DOMAIN MODELS
# ==========================================================================

class Player(str, Enum):
    HUMAN = "X"
    AI = "O"
    NONE = " "


class Outcome(str, Enum):
    IN_PROGRESS = "IN_PROGRESS"
    HUMAN_WIN = "HUMAN_WIN"
    AI_WIN = "AI_WIN"
    DRAW = "DRAW"


WIN_LINES: Tuple[Tuple[int, int, int], ...] = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # columns
    (0, 4, 8), (2, 4, 6),              # diagonals
)


class Board:
    """Immutable-feeling wrapper around the 3x3 game state.

    Keeping board logic isolated means the AI strategies and the GUI
    never touch raw lists directly — everything goes through a clear,
    testable interface.
    """

    __slots__ = ("cells",)

    def __init__(self, cells: Optional[List[Player]] = None) -> None:
        self.cells: List[Player] = cells or [Player.NONE] * 9

    def clone(self) -> "Board":
        return Board(self.cells.copy())

    def play(self, index: int, player: Player) -> None:
        if self.cells[index] is not Player.NONE:
            raise ValueError(f"Cell {index} is already occupied")
        self.cells[index] = player

    def undo(self, index: int) -> None:
        self.cells[index] = Player.NONE

    def available_moves(self) -> List[int]:
        return [i for i, v in enumerate(self.cells) if v is Player.NONE]

    def is_full(self) -> bool:
        return Player.NONE not in self.cells

    def winner(self) -> Optional[Player]:
        for a, b, c in WIN_LINES:
            if self.cells[a] is not Player.NONE and self.cells[a] == self.cells[b] == self.cells[c]:
                return self.cells[a]
        return None

    def winning_line(self) -> Optional[Tuple[int, int, int]]:
        """Returns the exact (a, b, c) cell indices that form the winning
        line, so the GUI can highlight them instead of just announcing
        a winner with no visual proof on the board."""
        for a, b, c in WIN_LINES:
            if self.cells[a] is not Player.NONE and self.cells[a] == self.cells[b] == self.cells[c]:
                return (a, b, c)
        return None

    def outcome(self) -> Outcome:
        w = self.winner()
        if w is Player.HUMAN:
            return Outcome.HUMAN_WIN
        if w is Player.AI:
            return Outcome.AI_WIN
        if self.is_full():
            return Outcome.DRAW
        return Outcome.IN_PROGRESS

    def is_terminal(self) -> bool:
        return self.outcome() is not Outcome.IN_PROGRESS

    def heuristic_value(self) -> int:
        """Leaf evaluation function used by every search strategy."""
        outcome = self.outcome()
        if outcome is Outcome.AI_WIN:
            return 10
        if outcome is Outcome.HUMAN_WIN:
            return -10
        return 0


# ==========================================================================
# SEARCH RESULT (data transfer object)
# ==========================================================================

@dataclass(frozen=True)
class SearchResult:
    move: Optional[int]
    nodes_visited: int
    elapsed_ms: float
    algorithm: str


# ==========================================================================
# STRATEGY PATTERN — pluggable adversarial search algorithms
# ==========================================================================

class SearchStrategy(ABC):
    """Common interface every adversarial search algorithm must implement."""

    name: str = "Base"

    @abstractmethod
    def choose_move(self, board: Board) -> SearchResult:
        ...


class MinimaxStrategy(SearchStrategy):
    """Plain Minimax — exhaustive game-tree search, no pruning.

    Included primarily as a *baseline* so its cost (nodes visited, time)
    can be measured against Alpha-Beta Pruning to demonstrate the
    optimization's real-world impact.
    """

    name = "Minimax"

    def choose_move(self, board: Board) -> SearchResult:
        start = time.perf_counter()
        nodes = 0
        best_score = float("-inf")
        best_move: Optional[int] = None
        work = board.clone()

        for move in work.available_moves():
            work.play(move, Player.AI)
            score, nodes = self._search(work, maximizing=False, nodes=nodes)
            work.undo(move)
            if score > best_score:
                best_score, best_move = score, move

        elapsed = (time.perf_counter() - start) * 1000
        return SearchResult(best_move, nodes, elapsed, self.name)

    def _search(self, board: Board, maximizing: bool, nodes: int) -> Tuple[float, int]:
        nodes += 1
        if board.is_terminal():
            return board.heuristic_value(), nodes

        if maximizing:
            best = float("-inf")
            for move in board.available_moves():
                board.play(move, Player.AI)
                score, nodes = self._search(board, False, nodes)
                board.undo(move)
                best = max(best, score)
            return best, nodes
        else:
            best = float("inf")
            for move in board.available_moves():
                board.play(move, Player.HUMAN)
                score, nodes = self._search(board, True, nodes)
                board.undo(move)
                best = min(best, score)
            return best, nodes


class AlphaBetaStrategy(SearchStrategy):
    """Minimax + Alpha-Beta Pruning.

    Guaranteed to return the exact same move/score as MinimaxStrategy,
    but prunes any branch that cannot influence the final decision.
    """

    name = "Alpha-Beta"

    def choose_move(self, board: Board) -> SearchResult:
        start = time.perf_counter()
        nodes = 0
        best_score = float("-inf")
        best_move: Optional[int] = None
        work = board.clone()

        for move in work.available_moves():
            work.play(move, Player.AI)
            score, nodes = self._search(
                work, alpha=float("-inf"), beta=float("inf"), maximizing=False, nodes=nodes
            )
            work.undo(move)
            if score > best_score:
                best_score, best_move = score, move

        elapsed = (time.perf_counter() - start) * 1000
        return SearchResult(best_move, nodes, elapsed, self.name)

    def _search(self, board: Board, alpha: float, beta: float,
                maximizing: bool, nodes: int) -> Tuple[float, int]:
        nodes += 1
        if board.is_terminal():
            return board.heuristic_value(), nodes

        if maximizing:
            best = float("-inf")
            for move in board.available_moves():
                board.play(move, Player.AI)
                score, nodes = self._search(board, alpha, beta, False, nodes)
                board.undo(move)
                best = max(best, score)
                alpha = max(alpha, best)
                if beta <= alpha:
                    break  # beta cutoff: MIN already has a better option upstream
            return best, nodes
        else:
            best = float("inf")
            for move in board.available_moves():
                board.play(move, Player.HUMAN)
                score, nodes = self._search(board, alpha, beta, True, nodes)
                board.undo(move)
                best = min(best, score)
                beta = min(beta, best)
                if beta <= alpha:
                    break  # alpha cutoff: MAX already has a better option upstream
            return best, nodes


# ==========================================================================
# SCOREBOARD — persistence layer
# ==========================================================================

@dataclass
class ScoreBoard:
    human_wins: int = 0
    ai_wins: int = 0
    draws: int = 0
    _path: Path = field(default_factory=lambda: Path.home() / ".tictactoe_ai_scores.json")

    def __post_init__(self) -> None:
        self.load()

    def record(self, outcome: Outcome) -> None:
        if outcome is Outcome.HUMAN_WIN:
            self.human_wins += 1
        elif outcome is Outcome.AI_WIN:
            self.ai_wins += 1
        elif outcome is Outcome.DRAW:
            self.draws += 1
        self.save()

    def save(self) -> None:
        try:
            self._path.write_text(json.dumps({
                "human_wins": self.human_wins,
                "ai_wins": self.ai_wins,
                "draws": self.draws,
            }))
        except OSError:
            pass  # non-critical: persistence failure shouldn't crash the game

    def load(self) -> None:
        try:
            data = json.loads(self._path.read_text())
            self.human_wins = data.get("human_wins", 0)
            self.ai_wins = data.get("ai_wins", 0)
            self.draws = data.get("draws", 0)
        except (OSError, json.JSONDecodeError):
            pass

    def as_text(self) -> str:
        return f"You: {self.human_wins}    AI: {self.ai_wins}    Draws: {self.draws}"


# ==========================================================================
# GAME ENGINE — orchestrates rules, turns and strategy execution
# ==========================================================================

class GameEngine:
    """Mediates between the Board, the active AI strategy, and scoring.

    The GUI (or any future interface — CLI, web, etc.) only talks to
    this class; it never touches Board or the search strategies
    directly. This separation is what makes the codebase 'professional'
    rather than a single monolithic script.
    """

    def __init__(self, strategy: SearchStrategy, scoreboard: ScoreBoard) -> None:
        self.board = Board()
        self.strategy = strategy
        self.scoreboard = scoreboard
        self.last_ai_result: Optional[SearchResult] = None

    def reset(self) -> None:
        self.board = Board()
        self.last_ai_result = None

    def human_move(self, index: int) -> Outcome:
        self.board.play(index, Player.HUMAN)
        return self.board.outcome()

    def ai_move(self) -> Tuple[Optional[int], Outcome]:
        result = self.strategy.choose_move(self.board)
        self.last_ai_result = result
        if result.move is not None:
            self.board.play(result.move, Player.AI)
        return result.move, self.board.outcome()

    def finalize_if_over(self) -> bool:
        outcome = self.board.outcome()
        if outcome is not Outcome.IN_PROGRESS:
            self.scoreboard.record(outcome)
            return True
        return False

    def compare_strategies(self) -> Tuple[SearchResult, SearchResult]:
        """Runs both Minimax and Alpha-Beta on the CURRENT board and
        returns their results side by side — the 'extension' feature
        proving Alpha-Beta's efficiency with real measured numbers."""
        minimax_result = MinimaxStrategy().choose_move(self.board)
        alpha_beta_result = AlphaBetaStrategy().choose_move(self.board)
        return minimax_result, alpha_beta_result


# ==========================================================================
# PRESENTATION LAYER — Tkinter GUI
# ==========================================================================

class Theme:
    BG = "#0f0f1a"
    PANEL = "#1a1a2e"
    CELL_IDLE = "#232342"
    CELL_HOVER = "#2f2f55"
    HUMAN = "#4fd6ff"
    AI = "#ff6ec7"
    ACCENT = "#7c5cff"
    SUCCESS = "#3ddc97"
    TEXT = "#eaeaf5"
    MUTED = "#9a9ab0"
    WIN_CELL = "#ffd23f"       # gold highlight for the winning 3-in-a-row
    WIN_CELL_TEXT = "#1a1a2e"
    LOSE_CELL = "#ff5d73"      # rose highlight when the AI wins
    DRAW_CELL = "#5a5a7a"
    BANNER_WIN_BG = "#2a3d2e"
    BANNER_LOSE_BG = "#3d2530"
    BANNER_DRAW_BG = "#2a2a40"
    FONT_TITLE = ("Segoe UI", 22, "bold")
    FONT_BODY = ("Segoe UI", 12)
    FONT_MONO = ("Consolas", 10)
    FONT_CELL = ("Segoe UI", 30, "bold")
    FONT_BANNER = ("Segoe UI", 26, "bold")


class TicTacToeGUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Tic-Tac-Toe AI — Professional Edition")
        self.root.configure(bg=Theme.BG)
        self.root.resizable(False, False)

        self.scoreboard = ScoreBoard()
        self.engine = GameEngine(AlphaBetaStrategy(), self.scoreboard)
        self.cell_buttons: List[tk.Button] = []
        self.locked = False  # blocks input while AI "thinks"

        self._flash_job: Optional[str] = None
        self._flash_step = 0
        self._winning_cells: Tuple[int, ...] = ()

        self._build_header()
        self._build_board()
        self._build_banner()
        self._build_status_bar()
        self._build_controls()
        self._build_comparison_panel()
        self._refresh_scoreboard()

    # ---------------- UI construction ----------------

    def _build_header(self) -> None:
        tk.Label(self.root, text="TIC-TAC-TOE", font=Theme.FONT_TITLE,
                 bg=Theme.BG, fg=Theme.TEXT).pack(pady=(18, 0))
        tk.Label(self.root, text="Minimax  •  Alpha-Beta Pruning  •  Heuristic Search",
                 font=("Segoe UI", 10), bg=Theme.BG, fg=Theme.MUTED).pack(pady=(0, 12))

    def _build_board(self) -> None:
        grid = tk.Frame(self.root, bg=Theme.BG)
        grid.pack(padx=20)
        for i in range(9):
            btn = tk.Button(
                grid, text="", font=Theme.FONT_CELL, width=3, height=1,
                bg=Theme.CELL_IDLE, fg=Theme.TEXT, bd=0,
                activebackground=Theme.CELL_HOVER,
                command=lambda i=i: self._on_cell_click(i),
            )
            btn.grid(row=i // 3, column=i % 3, padx=5, pady=5, ipady=8)
            self.cell_buttons.append(btn)

    def _build_banner(self) -> None:
        """A big, bold result banner that appears right under the board the
        instant the game ends — far more eye-catching than the small status
        label alone. Hidden (not packed) until there's something to show."""
        self.banner_frame = tk.Frame(self.root, bg=Theme.BANNER_WIN_BG, bd=0)
        self.banner_label = tk.Label(
            self.banner_frame, text="", font=Theme.FONT_BANNER,
            bg=Theme.BANNER_WIN_BG, fg=Theme.SUCCESS, pady=12,
        )
        self.banner_label.pack(fill="x")
        # Not packed into self.root yet — _show_banner() does that on demand.

    def _build_status_bar(self) -> None:
        self.status_label = tk.Label(self.root, text="Your move (X)",
                                      font=Theme.FONT_BODY, bg=Theme.BG, fg=Theme.HUMAN)
        self.status_label.pack(pady=(14, 4))

        self.score_label = tk.Label(self.root, text="", font=Theme.FONT_BODY,
                                     bg=Theme.BG, fg=Theme.MUTED)
        self.score_label.pack(pady=(0, 10))

    def _build_controls(self) -> None:
        bar = tk.Frame(self.root, bg=Theme.BG)
        bar.pack(pady=(0, 6))

        tk.Button(bar, text="Restart", font=("Segoe UI", 10, "bold"),
                  bg=Theme.SUCCESS, fg="#04231a", bd=0, padx=14, pady=6,
                  command=self._restart).grid(row=0, column=0, padx=6)

        tk.Button(bar, text="Compare Algorithms", font=("Segoe UI", 10, "bold"),
                  bg=Theme.ACCENT, fg="#ffffff", bd=0, padx=14, pady=6,
                  command=self._compare_algorithms).grid(row=0, column=1, padx=6)

    def _build_comparison_panel(self) -> None:
        self.comparison_label = tk.Label(self.root, text="", font=Theme.FONT_MONO,
                                          bg=Theme.PANEL, fg=Theme.SUCCESS,
                                          justify="left", padx=14, pady=10, anchor="w")
        self.comparison_label.pack(fill="x", padx=20, pady=(4, 18))

    # ---------------- Rendering helpers ----------------

    def _refresh_scoreboard(self) -> None:
        self.score_label.config(text=self.scoreboard.as_text())

    def _render_board(self) -> None:
        for i, cell in enumerate(self.engine.board.cells):
            btn = self.cell_buttons[i]
            if cell is Player.HUMAN:
                btn.config(text="X", fg=Theme.HUMAN)
            elif cell is Player.AI:
                btn.config(text="O", fg=Theme.AI)
            else:
                btn.config(text="", fg=Theme.TEXT)

    def _set_status(self, text: str, color: str = Theme.HUMAN) -> None:
        self.status_label.config(text=text, fg=color)

    def _highlight_winning_cells(self, color: str, text_color: str) -> None:
        line = self.engine.board.winning_line()
        self._winning_cells = line or ()
        for i in self._winning_cells:
            self.cell_buttons[i].config(bg=color, fg=text_color)

    def _clear_highlights(self) -> None:
        for btn in self.cell_buttons:
            btn.config(bg=Theme.CELL_IDLE)
        self._winning_cells = ()

    def _show_banner(self, text: str, bg: str, fg: str) -> None:
        self.banner_label.config(text=text, bg=bg, fg=fg)
        self.banner_frame.config(bg=bg)
        # Pack it right under the board, above the status line.
        self.banner_frame.pack(fill="x", padx=20, pady=(6, 0), before=self.status_label)
        self._flash_step = 0
        self._flash_banner(fg)

    def _flash_banner(self, base_fg: str) -> None:
        """Pulses the banner text color a few times so a win visibly
        POPS instead of just quietly appearing."""
        if self._flash_job is not None:
            self.root.after_cancel(self._flash_job)
            self._flash_job = None
        colors = (base_fg, Theme.TEXT)
        self._flash_step += 1
        current = colors[self._flash_step % 2]
        try:
            self.banner_label.config(fg=current)
        except tk.TclError:
            return  # window/widget gone
        if self._flash_step < 6:
            self._flash_job = self.root.after(220, lambda: self._flash_banner(base_fg))
        else:
            self.banner_label.config(fg=base_fg)
            self._flash_job = None

    def _hide_banner(self) -> None:
        if self._flash_job is not None:
            self.root.after_cancel(self._flash_job)
            self._flash_job = None
        self.banner_frame.pack_forget()

    # ---------------- Event handlers ----------------

    def _on_cell_click(self, index: int) -> None:
        if self.locked or self.engine.board.cells[index] is not Player.NONE:
            return
        try:
            self.engine.human_move(index)
        except ValueError:
            return

        self._render_board()
        if self._handle_game_over():
            return

        self.locked = True
        self._set_status("AI is thinking…", Theme.AI)
        self.root.after(280, self._trigger_ai_move)

    def _trigger_ai_move(self) -> None:
        move, _ = self.engine.ai_move()
        self._render_board()
        if not self._handle_game_over():
            self._set_status("Your move (X)", Theme.HUMAN)
        self.locked = False

    def _handle_game_over(self) -> bool:
        if not self.engine.finalize_if_over():
            return False

        outcome = self.engine.board.outcome()
        # (status text, status color, banner text, banner bg, banner fg,
        #  winning-cell highlight color, winning-cell text color)
        presentation = {
            Outcome.HUMAN_WIN: ("You win!", Theme.SUCCESS,
                                 "🎉  YOU WIN!  🎉", Theme.BANNER_WIN_BG, Theme.SUCCESS,
                                 Theme.WIN_CELL, Theme.WIN_CELL_TEXT),
            Outcome.AI_WIN: ("AI wins", Theme.AI,
                              "🤖  AI WINS  🤖", Theme.BANNER_LOSE_BG, Theme.AI,
                              Theme.LOSE_CELL, Theme.WIN_CELL_TEXT),
            Outcome.DRAW: ("It's a draw", Theme.MUTED,
                            "🤝  DRAW GAME  🤝", Theme.BANNER_DRAW_BG, Theme.MUTED,
                            Theme.DRAW_CELL, Theme.TEXT),
        }
        status_text, status_color, banner_text, banner_bg, banner_fg, cell_color, cell_text = presentation[outcome]

        if outcome is Outcome.DRAW:
            # No winning line on a draw — gently highlight the whole board instead.
            self._winning_cells = tuple(range(9))
            for btn in self.cell_buttons:
                btn.config(bg=cell_color, fg=cell_text if btn["text"] else Theme.TEXT)
        else:
            self._highlight_winning_cells(cell_color, cell_text)

        self._set_status(status_text, status_color)
        self._show_banner(banner_text, banner_bg, banner_fg)
        self._refresh_scoreboard()
        self.locked = True
        return True

    def _restart(self) -> None:
        self.engine.reset()
        self.locked = False
        self._clear_highlights()
        self._hide_banner()
        self._render_board()
        self._set_status("Your move (X)", Theme.HUMAN)
        self.comparison_label.config(text="")

    def _compare_algorithms(self) -> None:
        if self.engine.board.is_terminal():
            messagebox.showinfo("Game Over", "Restart the game to run a new comparison.")
            return

        minimax_result, ab_result = self.engine.compare_strategies()
        reduction = 0.0
        if minimax_result.nodes_visited > 0:
            reduction = 100 * (1 - ab_result.nodes_visited / minimax_result.nodes_visited)

        report = (
            f"{minimax_result.algorithm:<11} nodes: {minimax_result.nodes_visited:>6}   "
            f"time: {minimax_result.elapsed_ms:7.3f} ms\n"
            f"{ab_result.algorithm:<11} nodes: {ab_result.nodes_visited:>6}   "
            f"time: {ab_result.elapsed_ms:7.3f} ms\n"
            f"Nodes reduced by Alpha-Beta: {reduction:.1f}%"
        )
        self.comparison_label.config(text=report)


# ==========================================================================
# ENTRY POINT
# ==========================================================================

def main() -> None:
    root = tk.Tk()
    TicTacToeGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
