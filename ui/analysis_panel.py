from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt


class AnalysisPanel(QWidget):
    def __init__(self):
        super().__init__()

        self.eval_label = QLabel("Eval: 0.00")
        self.best_move_label = QLabel("Best: —")
        self.comment_label = QLabel("Coach: —")

        for label in (self.eval_label, self.best_move_label, self.comment_label):
            label.setAlignment(Qt.AlignCenter)

        self.eval_label.setStyleSheet("font-size: 18px; color: white; font-weight: bold;")
        self.best_move_label.setStyleSheet("font-size: 14px; color: #9cdcfe;")
        self.comment_label.setStyleSheet("font-size: 14px; color: #ffd166; font-weight: bold;")

        layout = QVBoxLayout()
        layout.addWidget(self.eval_label)
        layout.addWidget(self.best_move_label)
        layout.addWidget(self.comment_label)
        layout.addStretch()

        self.setLayout(layout)
        self.setFixedWidth(220)

        self.eval_label.setStyleSheet("""
            font-size: 22px;
            color: #ffffff;
            font-weight: bold;
            background-color:#222;
            padding:6px;
            border-radius:4px;
            """)


    def update_analysis(self, eval_score, best_move):
        score = eval_score / 100
        self.eval_label.setText(f"Eval: {score:+.2f}")
        self.best_move_label.setText(f"Best: {best_move}")

    def update_coach_comment(self, comment, eval_score):
        self.comment_label.setText(f"Coach: {comment}")
