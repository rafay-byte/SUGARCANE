import sys
import time
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QPushButton, QLabel, QProgressBar,
                             QStackedWidget, QFrame, QGridLayout, QSlider)
from PyQt6.QtCore import Qt, QTimer


class IndustrialApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Industrial System Control")
        self.setMinimumSize(800, 500)

        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)


        self.create_splash_screen()
        self.create_home_screen()
        self.create_manual_diagnostic_screen()
        self.create_settings_screen()

        self.setStyleSheet("""
            QMainWindow { background-color: #1e1e2e; }
            QWidget { color: #ffffff; font-family: 'Segoe UI', sans-serif; }
            QPushButton { 
                background-color: #313244; border: 1px solid #45475a; 
                padding: 10px; border-radius: 5px; font-weight: bold;
            }
            QPushButton:hover { background-color: #45475a; }
            QPushButton#primary { background-color: #a6e3a1; color: #11111b; }
            QPushButton#danger { background-color: #f38ba8; color: #11111b; }
            QLabel#title { font-size: 24px; font-weight: bold; color: #89b4fa; }
            QProgressBar { border: 1px solid #45475a; border-radius: 5px; text-align: center; }
            QProgressBar::chunk { background-color: #89b4fa; }
        """)

    def create_splash_screen(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("SYSTEM INITIALIZING...")
        title.setObjectName("title")

        self.progress = QProgressBar()
        self.progress.setFixedWidth(400)

        self.status_lbl = QLabel("Checking hardware...")

        layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(20)
        layout.addWidget(self.progress)
        layout.addWidget(self.status_lbl, alignment=Qt.AlignmentFlag.AlignCenter)

        self.stacked_widget.addWidget(page)

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_splash)
        self.timer.start(50)
        self.progress_val = 0

    def update_splash(self):
        self.progress_val += 2
        self.progress.setValue(self.progress_val)
        if self.progress_val >= 100:
            self.timer.stop()
            self.stacked_widget.setCurrentIndex(1)  # Go to Home

    def create_home_screen(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        header = QLabel("Main Control Hub")
        header.setObjectName("title")
        layout.addWidget(header)

        status_frame = QFrame()
        status_frame.setStyleSheet("background-color: #313244; border-radius: 10px;")
        status_layout = QHBoxLayout(status_frame)
        status_layout.addWidget(QLabel("Status: RUNNING"))
        status_layout.addStretch()
        layout.addWidget(status_frame)

        grid = QGridLayout()

        btn_start = QPushButton("START SYSTEM")
        btn_start.setObjectName("primary")

        btn_stop = QPushButton("STOP SYSTEM")
        btn_stop.setObjectName("danger")

        btn_manual = QPushButton("MANUAL DIAGNOSTIC")
        btn_manual.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(2))

        btn_settings = QPushButton("SYSTEM CONFIG")
        btn_settings.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(3))

        grid.addWidget(btn_start, 0, 0)
        grid.addWidget(btn_stop, 0, 1)
        grid.addWidget(btn_manual, 1, 0)
        grid.addWidget(btn_settings, 1, 1)

        layout.addLayout(grid)
        layout.addWidget(QPushButton("EMERGENCY STOP"), alignment=Qt.AlignmentFlag.AlignCenter)

        self.stacked_widget.addWidget(page)

    def create_manual_diagnostic_screen(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        back_btn = QPushButton("← BACK")
        back_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        layout.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignLeft)

        layout.addWidget(QLabel("Manual Motor Control"))

        h_layout = QHBoxLayout()
        for motor in ["Conveyor Motor", "Rotation Motor"]:
            m_box = QFrame()
            m_box.setStyleSheet("border: 1px solid #45475a; padding: 10px;")
            m_v = QVBoxLayout(m_box)
            m_v.addWidget(QLabel(motor))
            m_v.addWidget(QPushButton("<< REV"))
            m_v.addWidget(QPushButton("STOP"))
            m_v.addWidget(QPushButton("FWD >>"))
            h_layout.addWidget(m_box)

        layout.addLayout(h_layout)
        self.stacked_widget.addWidget(page)

    def create_settings_screen(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        back_btn = QPushButton("← BACK")
        back_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        layout.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignLeft)

        layout.addWidget(QLabel("System Configuration"))
        layout.addWidget(QLabel("Conveyor Speed (60%)"))
        layout.addWidget(QSlider(Qt.Orientation.Horizontal))

        layout.addWidget(QLabel("Cutter Delay (ms)"))
        layout.addWidget(QSlider(Qt.Orientation.Horizontal))

        save_btn = QPushButton("SAVE & APPLY")
        save_btn.setObjectName("primary")
        layout.addWidget(save_btn)

        self.stacked_widget.addWidget(page)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = IndustrialApp()
    window.show()
    sys.exit(app.exec())