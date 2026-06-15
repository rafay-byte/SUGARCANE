import sys
import cv2
import random
import numpy as np
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *


class SugarcaneMachineUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sugarcane Bud Cutter - Professional Control System")
        self.setGeometry(100, 100, 1280, 850)

        self.motor_speed_val = 60
        self.rotation_speed_val = 75
        self.ai_threshold = 0.80
        self.cutter_delay_ms = 500
        self.bud_count = 0
        self.system_running = False

        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)

        self.init_ui()
        self.show_splash()

    def init_ui(self):
        self.create_splash_screen()
        self.create_home_screen()
        self.create_live_preview_screen()
        self.create_manual_diagnostic_screen()
        self.create_settings_screen()
        self.create_report_screen()

    # --- 1. SPLASH SCREEN ---
    def create_splash_screen(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel("SUGARCANE BUD CUTTER\nSYSTEM INITIALIZATION")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 36px; font-weight: bold; color: #2E7D32; padding: 20px;")

        self.pbar = QProgressBar()
        self.pbar.setFixedWidth(600)
        self.pbar.setStyleSheet("QProgressBar { border: 2px solid grey; border-radius: 5px; text-align: center; } "
                                "QProgressBar::chunk { background-color: #4CAF50; }")

        self.status_msg = QLabel("Checking System Integrity...")
        self.status_msg.setStyleSheet("font-size: 16px; color: #666;")

        layout.addStretch()
        layout.addWidget(title, alignment=Qt.AlignCenter)
        layout.addWidget(self.pbar, alignment=Qt.AlignCenter)
        layout.addWidget(self.status_msg, alignment=Qt.AlignCenter)
        layout.addStretch()

        self.stacked_widget.addWidget(page)

    # --- 2. HOME SCREEN ---
    def create_home_screen(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(50, 50, 50, 50)

        # Header Info
        header = QHBoxLayout()
        logo_lbl = QLabel("🌱 AGRI-BOT")
        logo_lbl.setStyleSheet("font-size: 24px; font-weight: bold;")
        self.running_status = QLabel("Status: IDLE")
        self.running_status.setStyleSheet("font-size: 18px; color: orange; font-weight: bold;")
        header.addWidget(logo_lbl)
        header.addStretch()
        header.addWidget(self.running_status)
        layout.addLayout(header)

        # Main Button Grid
        grid = QGridLayout()
        grid.setSpacing(25)

        buttons = [
            ("START SYSTEM", "#2E7D32", self.start_machine),
            ("STOP SYSTEM", "#C62828", self.stop_machine),
            ("CAMERA / LIVE", "#1565C0", lambda: self.stacked_widget.setCurrentIndex(2)),
            ("PROGRESS REPORT", "#546E7A", lambda: self.stacked_widget.setCurrentIndex(5)),
            ("MANUAL CONTROL", "#FF8F00", lambda: self.stacked_widget.setCurrentIndex(3)),
            ("SETTINGS", "#4527A0", lambda: self.stacked_widget.setCurrentIndex(4))
        ]

        for i, (text, color, func) in enumerate(buttons):
            btn = QPushButton(text)
            btn.setFixedHeight(120)
            btn.setStyleSheet(
                f"background-color: {color}; color: white; font-size: 20px; font-weight: bold; border-radius: 15px;")
            btn.clicked.connect(func)
            grid.addWidget(btn, i // 2, i % 2)

        layout.addLayout(grid)

        e_stop = QPushButton("EMERGENCY STOP")
        e_stop.setFixedHeight(100)
        e_stop.setStyleSheet(
            "background-color: #B71C1C; color: white; font-size: 28px; font-weight: bold; border: 5px solid white; border-radius: 10px;")
        e_stop.clicked.connect(self.emergency_stop)
        layout.addWidget(e_stop)

        self.stacked_widget.addWidget(page)

    def create_manual_diagnostic_screen(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        # Top Bar
        top = QHBoxLayout()
        back = QPushButton("← BACK")
        back.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        top.addWidget(back)
        top.addStretch()
        top.addWidget(QLabel("MANUAL DIAGNOSTIC MODE"))
        layout.addLayout(top)

        motors_layout = QHBoxLayout()

        conv_box = QGroupBox("Conveyor Motor Control")
        conv_layout = QVBoxLayout()
        fwd = QPushButton("FORWARD >>")
        rev = QPushButton("<< REVERSE")
        stop = QPushButton("STOP")
        for b in [fwd, rev, stop]: conv_layout.addWidget(b)
        conv_box.setLayout(conv_layout)

        rot_box = QGroupBox("Rotation Motor Control")
        rot_layout = QVBoxLayout()
        cw = QPushButton("CW >>")
        ccw = QPushButton("<< CCW")
        r_stop = QPushButton("STOP")
        for b in [cw, ccw, r_stop]: rot_layout.addWidget(b)
        rot_box.setLayout(rot_layout)

        motors_layout.addWidget(conv_box)
        motors_layout.addWidget(rot_box)
        layout.addLayout(motors_layout)

        cutter_box = QGroupBox("Actuator Control")
        cutter_layout = QVBoxLayout()
        cut_btn = QPushButton("PRESS TO CUT")
        cut_btn.setFixedHeight(100)
        cut_btn.setStyleSheet("background-color: #D32F2F; color: white; font-size: 22px; font-weight: bold;")
        cut_btn.clicked.connect(lambda: print("Cutter Actuated"))
        cutter_layout.addWidget(cut_btn)
        cutter_box.setLayout(cutter_layout)

        layout.addWidget(cutter_box)
        self.stacked_widget.addWidget(page)

    def create_settings_screen(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        layout.addWidget(QLabel("SYSTEM CONFIGURATION & CALIBRATION"), alignment=Qt.AlignCenter)

        form = QFormLayout()

        self.conv_speed = QSpinBox()
        self.conv_speed.setRange(0, 100)
        self.conv_speed.setValue(60)
        self.conv_speed.setSuffix(" %")

        self.rot_speed = QSpinBox()
        self.rot_speed.setRange(0, 100)
        self.rot_speed.setValue(75)
        self.rot_speed.setSuffix(" %")

        self.ai_thresh = QDoubleSpinBox()
        self.ai_thresh.setRange(0.0, 1.0)
        self.ai_thresh.setSingleStep(0.05)
        self.ai_thresh.setValue(0.80)

        self.cut_delay = QSpinBox()
        self.cut_delay.setRange(0, 2000)
        self.cut_delay.setValue(500)
        self.cut_delay.setSuffix(" ms")

        form.addRow("Conveyor Speed:", self.conv_speed)
        form.addRow("Rotation Speed:", self.rot_speed)
        form.addRow("AI Confidence Threshold:", self.ai_thresh)
        form.addRow("Cutter Activation Delay:", self.cut_delay)

        layout.addLayout(form)

        save_btn = QPushButton("SAVE & APPLY CONFIGURATION")
        save_btn.setFixedHeight(60)
        save_btn.setStyleSheet("background-color: #2E7D32; color: white; font-weight: bold;")
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)

        self.stacked_widget.addWidget(page)

    # --- 5. LIVE PREVIEW ---
    def create_live_preview_screen(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        self.cam_lbl = QLabel("No Feed - System Idle")
        self.cam_lbl.setAlignment(Qt.AlignCenter)
        self.cam_lbl.setStyleSheet("background-color: black; color: white; border: 2px solid #555;")
        layout.addWidget(self.cam_lbl)

        back = QPushButton("RETURN TO HOME")
        back.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        layout.addWidget(back)
        self.stacked_widget.addWidget(page)

    # --- 6. PROGRESS REPORT ---
    def create_report_screen(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        self.report_text = QTextEdit("Total Bud Cuts: 0\nEfficiency: 0%\nRuntime: 00:00:00")
        self.report_text.setReadOnly(True)
        layout.addWidget(self.report_text)

        back = QPushButton("BACK")
        back.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        layout.addWidget(back)
        self.stacked_widget.addWidget(page)

    # --- LOGIC FUNCTIONS ---
    def show_splash(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_splash)
        self.timer.start(30)
        self.progress_val = 0

    def update_splash(self):
        self.progress_val += 1
        self.pbar.setValue(self.progress_val)
        if self.progress_val == 50: self.status_msg.setText("Connecting to Camera Feed...")
        if self.progress_val == 80: self.status_msg.setText("Calibrating Motor Drivers...")
        if self.progress_val >= 100:
            self.timer.stop()
            self.stacked_widget.setCurrentIndex(1)

    def start_machine(self):
        self.system_running = True
        self.running_status.setText("Status: RUNNING")
        self.running_status.setStyleSheet("color: lime; font-weight: bold;")

    def stop_machine(self):
        self.system_running = False
        self.running_status.setText("Status: STOPPED")
        self.running_status.setStyleSheet("color: red; font-weight: bold;")

    def emergency_stop(self):
        self.stop_machine()
        QMessageBox.critical(self, "EMERGENCY STOP", "Emergency Stop Triggered! All Motors Halted.")

    def save_settings(self):
        self.motor_speed_val = self.conv_speed.value()
        self.ai_threshold = self.ai_thresh.value()
        QMessageBox.information(self, "Success", "Settings applied successfully.")
        self.stacked_widget.setCurrentIndex(1)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    gui = SugarcaneMachineUI()
    gui.show()
    sys.exit(app.exec_())