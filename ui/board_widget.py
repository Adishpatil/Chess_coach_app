from PySide6.QtWidgets import QWidget, QGridLayout, QLabel
from PySide6.QtCore import Qt
from PySide6.QtSvgWidgets import QSvgWidget
import os
import chess
import chess.engine
from ui.coach_logic import classify_move, detect_missed_opportunity

STOCKFISH_PATH = r"C:\Users\ASUS\Downloads\stockfish-windows-x86-64-avx2\stockfish\stockfish-windows-x86-64-avx2.exe"


class ChessBoard(QWidget):
    def __init__(self):
        super().__init__()

        self.board = chess.Board()
        self.piece_widgets = {}
        self.selected_piece = None
        self.selected_pos = None
        self.last_move = None

        self.move_stack = []
        self.redo_stack = []

        self.analysis_callback = None
        self.coach_callback = None
        self.move_made_callback = None

        self.engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)

        self.setFixedSize(480, 480)

        self.grid = QGridLayout()
        self.grid.setSpacing(0)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.setLayout(self.grid)

        self.squares = {}
        self.load_board()

    # ---------------- BOARD SETUP ----------------

    def load_board(self):
        colors = [(240, 217, 181), (181, 136, 99)]

        for row in range(8):
            for col in range(8):
                square = QLabel()
                square.setFixedSize(60, 60)

                color = colors[(row + col) % 2]
                square.default_color = f"rgb({color[0]}, {color[1]}, {color[2]})"
                square.setStyleSheet(f"background-color: {square.default_color};")
                square.setAlignment(Qt.AlignCenter)

                self.grid.addWidget(square, row, col)
                self.squares[(row, col)] = square

        self.load_initial_pieces()

    def load_initial_pieces(self):
        piece_map = {}

        for i in range(8):
            piece_map[(1, i)] = "bp"
            piece_map[(6, i)] = "wp"

        back_rank = ["R", "N", "B", "Q", "K", "B", "N", "R"]

        for i, p in enumerate(back_rank):
            piece_map[(0, i)] = "b" + p
            piece_map[(7, i)] = "w" + p

        for pos, piece in piece_map.items():
            path = os.path.join("assets", "pieces", f"{piece}.svg")
            svg = QSvgWidget(path)
            svg.setFixedSize(48, 48)

            self.grid.addWidget(svg, pos[0], pos[1], Qt.AlignCenter)
            self.piece_widgets[pos] = svg

    # ---------------- ENGINE ----------------

    def analyze_position(self, pov_color):
        result = self.engine.analyse(self.board, chess.engine.Limit(depth=12))

        score = result["score"].pov(pov_color)
        eval_score = score.score(mate_score=10000)

        best_move = result["pv"][0]

        self.board.push(best_move)
        best_score = self.engine.analyse(
            self.board, chess.engine.Limit(depth=12)
        )["score"].pov(pov_color).score(mate_score=10000)
        self.board.pop()

        best_move_san = self.board.san(best_move)

        return eval_score, best_move_san, best_score

    # ---------------- INPUT ----------------

    def mousePressEvent(self, event):
        x = event.position().x()
        y = event.position().y()

        col = int(x // 60)
        row = int(y // 60)
        pos = (row, col)

        if self.selected_piece:
            from_sq = self.gui_to_chess_square(self.selected_pos)
            to_sq = self.gui_to_chess_square(pos)

            move = chess.Move(from_sq, to_sq)

            if move in self.board.legal_moves:
                player_color = self.board.turn

                eval_before, best_move, best_eval = self.analyze_position(player_color)

                san = self.board.san(move)
                self.board.push(move)

                self.move_stack.append(move)
                self.redo_stack.clear()

                self.last_move = (self.selected_pos, pos)
                self.move_piece(self.selected_pos, pos)

                if self.move_made_callback:
                    self.move_made_callback(san)

                eval_after, _, _ = self.analyze_position(player_color)

                comment = classify_move(eval_before, eval_after)
                missed = detect_missed_opportunity(best_eval, eval_after)

                if self.coach_callback:
                    if missed:
                        self.coach_callback(f"{comment} — missed {best_move}", eval_after)
                    else:
                        self.coach_callback(comment, eval_after)

                if self.analysis_callback:
                    self.analysis_callback(eval_after, best_move)

            self.reset_selection()
            return

        if pos in self.piece_widgets:
            if self.piece_color_at(pos) != self.board.turn:
                return

            self.selected_piece = self.piece_widgets[pos]
            self.selected_pos = pos
            self.highlight_square(pos)

    # ---------------- MOVES ----------------

    def move_piece(self, from_pos, to_pos):
        if to_pos in self.piece_widgets:
            self.piece_widgets[to_pos].setParent(None)
            del self.piece_widgets[to_pos]

        piece = self.piece_widgets[from_pos]
        del self.piece_widgets[from_pos]

        self.piece_widgets[to_pos] = piece
        self.grid.addWidget(piece, to_pos[0], to_pos[1], Qt.AlignCenter)

    def undo_move(self):
        if not self.move_stack:
            return

        move = self.move_stack.pop()
        self.board.pop()
        self.redo_stack.append(move)
        self.redraw_board()

    def redo_move(self):
        if not self.redo_stack:
            return

        move = self.redo_stack.pop()
        self.board.push(move)
        self.move_stack.append(move)
        self.redraw_board()

    # ---------------- UTILS ----------------

    def redraw_board(self):
        for piece in self.piece_widgets.values():
            piece.setParent(None)

        self.piece_widgets.clear()
        self.clear_highlights()

        for square in chess.SQUARES:
            piece = self.board.piece_at(square)
            if piece:
                row, col = self.chess_to_gui_square(square)
                name = ("w" if piece.color else "b") + piece.symbol().upper()
                path = os.path.join("assets", "pieces", f"{name}.svg")

                svg = QSvgWidget(path)
                svg.setFixedSize(48, 48)
                self.grid.addWidget(svg, row, col, Qt.AlignCenter)
                self.piece_widgets[(row, col)] = svg

    def gui_to_chess_square(self, pos):
        row, col = pos
        return chess.square(col, 7 - row)

    def chess_to_gui_square(self, square):
        col = chess.square_file(square)
        row = 7 - chess.square_rank(square)
        return (row, col)

    def piece_color_at(self, pos):
        square = self.gui_to_chess_square(pos)
        piece = self.board.piece_at(square)
        return piece.color if piece else None

    def highlight_square(self, pos, color="#cdddf5"):
        square = self.squares.get(pos)
        if square:
            square.setStyleSheet(f"background-color: {color};")

    def clear_highlights(self):
        for square in self.squares.values():
            square.setStyleSheet(f"background-color: {square.default_color};")

    def reset_selection(self):
        self.selected_piece = None
        self.selected_pos = None
        self.clear_highlights()
