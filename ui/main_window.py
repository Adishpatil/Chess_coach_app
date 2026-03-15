from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QListWidget
from PySide6.QtCore import Qt
from ui.board_widget import ChessBoard
from ui.analysis_panel import AnalysisPanel


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Chess Coach")
        self.setFixedSize(900, 500)
        self.setFocusPolicy(Qt.StrongFocus)

        self.board = ChessBoard()
        self.analysis_panel = AnalysisPanel()
        self.move_list = QListWidget()
        self.move_history = []

        self.move_list.setFixedWidth(220)

        self.setStyleSheet("""
            QWidget {
                background-color: #121212;
                color: #eaeaea;
            }

            QFrame {
                background-color: #1a1a1a;
                border-radius: 8px;
            }

            QListWidget {
                background-color: #141414;
                border: 1px solid #2a2a2a;
            }

            QLabel {
                font-family: Segoe UI;
            }
            """)

        side_layout = QVBoxLayout()
        side_layout.addWidget(self.analysis_panel)
        side_layout.addWidget(self.move_list)

        main_layout = QHBoxLayout()
        main_layout.addWidget(self.board)
        main_layout.addLayout(side_layout)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(16)

        self.setLayout(main_layout)

        # CALLBACKS
        self.board.analysis_callback = self.analysis_panel.update_analysis
        self.board.coach_callback = self.analysis_panel.update_coach_comment
        self.board.move_made_callback = self.add_move

    def add_move(self, san_move):
        self.move_history.append(san_move)
        self.move_list.clear()

        for i in range(0, len(self.move_history), 2):
            move_no = i // 2 + 1
            white = self.move_history[i]
            black = self.move_history[i + 1] if i + 1 < len(self.move_history) else ""
            self.move_list.addItem(f"{move_no:>2}. {white:<7} {black}")

    def keyPressEvent(self, event):
        if event.modifiers() == Qt.ControlModifier:
            if event.key() == Qt.Key_Z:
                self.board.undo_move()
                if self.move_history:
                    self.move_history.pop()
                    self.move_list.takeItem(self.move_list.count() - 1)
            elif event.key() == Qt.Key_Y:
                self.board.redo_move()
                