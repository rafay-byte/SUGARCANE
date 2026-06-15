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
        self.setWindowTitle("Sugarcane Bud Cutter Machine Control System")
        self.setGeometry(100, 100, 1200, 800)

        self.motor_running = False
        self.motor_speed = 0
        self.auto_running = False
        self.bud_count = 0
        self.camera_active = False
        self.camera = None

        self.camera_timer = QTimer()
        self.camera_timer.timeout.connect(self.update_camera_feed)
        self.auto_timer = QTimer()
        self.auto_timer.timeout.connect(self.auto_cycle_step)

        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)

        self.create_splash_screen()
        self.create_home_screen()
        self.create_manual_screen()
        self.create_auto_screen()
        self.create_camera_screen()
        self.create_settings_screen()

        self.stacked_widget.setCurrentIndex(0)
        QTimer.singleShot(3000, self.show_home)

    def create_splash_screen(self):
        splash = QWidget()
        layout = QVBoxLayout(splash)
        layout.setAlignment(Qt.AlignCenter)

        title = QLabel("🌾 SUGARCANE BUD CUTTER")
        title.setStyleSheet("font-size: 48px; font-weight: bold; color: #2e7d32;")
        layout.addWidget(title, alignment=Qt.AlignCenter)

        subtitle = QLabel("Industrial Machine Control System")
        subtitle.setStyleSheet("font-size: 20px; color: #555; margin-bottom: 40px;")
        layout.addWidget(subtitle, alignment=Qt.AlignCenter)

        self.progress = QProgressBar()
        self.progress.setFixedWidth(500)
        self.progress.setStyleSheet("""
            QProgressBar { border: 2px solid #2e7d32; border-radius: 5px; text-align: center; height: 30px; }
            QProgressBar::chunk { background-color: #4caf50; }
        """)
        layout.addWidget(self.progress, alignment=Qt.AlignCenter)

        self.progress_timer = QTimer()
        self.progress_value = 0
        self.progress_timer.timeout.connect(self.update_progress)
        self.progress_timer.start(25)

        self.stacked_widget.addWidget(splash)

    def update_progress(self):
        self.progress_value += 1
        self.progress.setValue(self.progress_value)
        if self.progress_value >= 100: self.progress_timer.stop()

    def show_home(self):
        self.stacked_widget.setCurrentIndex(1)

    def create_home_screen(self):
        home = QWidget()
        main_layout = QVBoxLayout(home)
        main_layout.setContentsMargins(40, 40, 40, 40)

        header = QLabel("MACHINE CONTROL CENTER")
        header.setStyleSheet("font-size: 36px; font-weight: bold; color: #1b5e20; margin-bottom: 20px;")
        main_layout.addWidget(header, alignment=Qt.AlignCenter)

        status_panel = QFrame()
        status_panel.setStyleSheet("background-color: #e8f5e9; border: 2px solid #4caf50; border-radius: 10px;")
        status_layout = QHBoxLayout(status_panel)

        self.status_items = {}
        for label, val, icon in [("Motor RPM", "0", "⚙️"), ("Conveyor Speed", "0 m/s", "📦"),
                                 ("Bud Count", "0", "🌾"), ("System Status", "READY", "✓")]:
            v_box = QVBoxLayout()
            v_box.addWidget(QLabel(icon, styleSheet="font-size: 32px;"), alignment=Qt.AlignCenter)
            v_box.addWidget(QLabel(label, styleSheet="font-size: 14px; color: #555;"), alignment=Qt.AlignCenter)
            val_lbl = QLabel(val)
            val_lbl.setStyleSheet("font-size: 24px; font-weight: bold; color: #1b5e20;")
            self.status_items[label] = val_lbl
            v_box.addWidget(val_lbl, alignment=Qt.AlignCenter)
            status_layout.addLayout(v_box)

        main_layout.addWidget(status_panel)

        grid = QGridLayout()
        buttons = [
            ("▶ MANUAL MODE", "#1976d2", 0, 0, lambda: self.stacked_widget.setCurrentIndex(2)),
            ("🤖 AUTO MODE", "#388e3c", 0, 1, lambda: self.stacked_widget.setCurrentIndex(3)),
            ("📷 LIVE CAMERA", "#f57c00", 1, 0, lambda: self.stacked_widget.setCurrentIndex(4)),
            ("⚙ SETTINGS", "#5e35b1", 1, 1, lambda: self.stacked_widget.setCurrentIndex(5))
        ]

        for text, color, r, c, func in buttons:
            btn = QPushButton(text)
            btn.setFixedSize(280, 120)
            btn.setStyleSheet(
                f"background-color: {color}; color: white; font-size: 20px; font-weight: bold; border-radius: 10px;")
            btn.clicked.connect(func)
            grid.addWidget(btn, r, c)

        main_layout.addLayout(grid)

        e_stop = QPushButton("⛔ EMERGENCY STOP")
        e_stop.setFixedHeight(80)
        e_stop.setStyleSheet(
            "background-color: #d32f2f; color: white; font-size: 24px; font-weight: bold; border-radius: 10px;")
        e_stop.clicked.connect(self.emergency_stop)
        main_layout.addWidget(e_stop)

        self.stacked_widget.addWidget(home)

    def create_manual_screen(self):
        manual = QWidget()
        layout = QVBoxLayout(manual)
        layout.setContentsMargins(40, 40, 40, 40)

        header = QLabel("⚙️ MANUAL OPERATION")
        header.setStyleSheet("font-size: 32px; font-weight: bold; color: #1565c0;")
        layout.addWidget(header, alignment=Qt.AlignCenter)

        self.motor_status = QLabel("MOTOR: STOPPED")
        self.motor_status.setStyleSheet(
            "background-color: #ffebee; color: #c62828; font-size: 22px; font-weight: bold; padding: 15px; border-radius: 10px;")
        layout.addWidget(self.motor_status, alignment=Qt.AlignCenter)

        self.speed_display = QLabel("0 RPM")
        self.speed_display.setStyleSheet("font-size: 48px; font-weight: bold; color: #1565c0;")
        layout.addWidget(self.speed_display, alignment=Qt.AlignCenter)

        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(0, 3000)
        self.speed_slider.setEnabled(False)
        self.speed_slider.valueChanged.connect(self.update_speed)
        layout.addWidget(self.speed_slider)

        h_btns = QHBoxLayout()
        self.start_btn = QPushButton("▶ START MOTOR")
        self.start_btn.clicked.connect(self.start_motor)
        self.stop_btn = QPushButton("⏹ STOP MOTOR")
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.stop_motor)

        for b in [self.start_btn, self.stop_btn]:
            b.setFixedHeight(70)
            b.setStyleSheet(
                "font-size: 18px; font-weight: bold; color: white; background-color: #424242; border-radius: 8px;")
            h_btns.addWidget(b)
        layout.addLayout(h_btns)

        back = QPushButton("⬅ BACK TO HOME")
        back.clicked.connect(self.show_home)
        layout.addWidget(back)
        self.stacked_widget.addWidget(manual)

    def create_auto_screen(self):
        auto = QWidget()
        layout = QVBoxLayout(auto)
        layout.setContentsMargins(40, 40, 40, 40)

        header = QLabel("🤖 AUTOMATIC MODE")
        header.setStyleSheet("font-size: 32px; font-weight: bold; color: #2e7d32;")
        layout.addWidget(header, alignment=Qt.AlignCenter)

        self.auto_status = QLabel("AUTO CYCLE: STOPPED")
        self.auto_status.setStyleSheet(
            "background-color: #ffebee; color: #c62828; font-size: 22px; font-weight: bold; padding: 15px; border-radius: 10px;")
        layout.addWidget(self.auto_status, alignment=Qt.AlignCenter)

        stats_frame = QFrame()
        stats_frame.setStyleSheet("background-color: #e8f5e9; border-radius: 10px; padding: 20px;")
        s_layout = QHBoxLayout(stats_frame)

        self.bud_count_label = QLabel("0")
        self.bud_count_label.setStyleSheet("font-size: 60px; font-weight: bold; color: #1b5e20;")
        self.efficiency_label = QLabel("0%")
        self.efficiency_label.setStyleSheet("font-size: 60px; font-weight: bold; color: #1565c0;")

        s_layout.addWidget(QLabel("Buds Cut:"))
        s_layout.addWidget(self.bud_count_label)
        s_layout.addWidget(QLabel("Efficiency:"))
        s_layout.addWidget(self.efficiency_label)
        layout.addWidget(stats_frame)

        self.process_label = QLabel("System idle...")
        layout.addWidget(self.process_label, alignment=Qt.AlignCenter)

        h_btns = QHBoxLayout()
        self.auto_start_btn = QPushButton("START AUTO")
        self.auto_start_btn.clicked.connect(self.start_auto)
        self.auto_stop_btn = QPushButton("STOP AUTO")
        self.auto_stop_btn.clicked.connect(self.stop_auto)
        self.auto_stop_btn.setEnabled(False)

        for b in [self.auto_start_btn, self.auto_stop_btn]:
            b.setFixedHeight(80)
            b.setStyleSheet(
                "background-color: #2e7d32; color: white; font-size: 20px; font-weight: bold; border-radius: 10px;")
            h_btns.addWidget(b)

        layout.addLayout(h_btns)
        back = QPushButton("⬅ BACK TO HOME")
        back.clicked.connect(self.show_home)
        layout.addWidget(back)
        self.stacked_widget.addWidget(auto)

    def create_camera_screen(self):
        camera = QWidget()
        layout = QVBoxLayout(camera)

        header = QLabel("📷 LIVE CAMERA MONITORING")
        header.setStyleSheet("font-size: 28px; font-weight: bold; color: #e65100;")
        layout.addWidget(header, alignment=Qt.AlignCenter)

        content = QHBoxLayout()
        self.camera_label = QLabel("Camera Feed (STOPPED)")
        self.camera_label.setFixedSize(640, 480)
        self.camera_label.setStyleSheet(
            "background-color: #263238; color: white; border: 3px solid #ff6f00; border-radius: 10px;")
        self.camera_label.setAlignment(Qt.AlignCenter)
        content.addWidget(self.camera_label)

        side = QVBoxLayout()
        self.cane_detected = self.create_indicator("🌾 Cane Detected", False)
        self.bud_position = self.create_indicator("📍 Bud Position", False)
        side.addWidget(self.cane_detected)
        side.addWidget(self.bud_position)
        side.addStretch()
        content.addLayout(side)

        layout.addLayout(content)

        h_btns = QHBoxLayout()
        self.cam_start_btn = QPushButton("START FEED")
        self.cam_start_btn.clicked.connect(self.start_camera)
        self.cam_stop_btn = QPushButton("STOP FEED")
        self.cam_stop_btn.setEnabled(False)
        self.cam_stop_btn.clicked.connect(self.stop_camera)

        for b in [self.cam_start_btn, self.cam_stop_btn]:
            b.setFixedHeight(60)
            h_btns.addWidget(b)

        layout.addLayout(h_btns)
        back = QPushButton("⬅ BACK TO HOME")
        back.clicked.connect(self.show_home)
        layout.addWidget(back)
        self.stacked_widget.addWidget(camera)

    def create_settings_screen(self):
        settings = QWidget()
        layout = QVBoxLayout(settings)
        layout.setContentsMargins(40, 40, 40, 40)

        header = QLabel("⚙️ SETTINGS & CALIBRATION")
        header.setStyleSheet("font-size: 32px; font-weight: bold; color: #4527a0;")
        layout.addWidget(header, alignment=Qt.AlignCenter)

        form = QFrame()
        form.setStyleSheet("background-color: #ede7f6; border: 2px solid #7e57c2; border-radius: 10px; padding: 20px;")
        f_layout = QVBoxLayout(form)

        f_layout.addWidget(QLabel("Motor Speed Limit (RPM):"))
        self.speed_limit = QSpinBox()
        self.speed_limit.setRange(0, 5000)
        self.speed_limit.setValue(3000)
        f_layout.addWidget(self.speed_limit)

        f_layout.addWidget(QLabel("Cutter Delay (ms):"))
        self.cutter_delay = QSpinBox()
        self.cutter_delay.setRange(0, 1000)
        self.cutter_delay.setValue(100)
        f_layout.addWidget(self.cutter_delay)

        layout.addWidget(form)

        save = QPushButton("💾 SAVE SETTINGS")
        save.setFixedHeight(60)
        save.setStyleSheet("background-color: #2e7d32; color: white; font-weight: bold;")
        save.clicked.connect(lambda: QMessageBox.information(self, "Success", "Settings Saved"))
        layout.addWidget(save)

        back = QPushButton("⬅ BACK TO HOME")
        back.clicked.connect(self.show_home)
        layout.addWidget(back)

        self.stacked_widget.addWidget(settings)

    def create_indicator(self, text, status):
        lbl = QLabel(f"{text}: {'✓' if status else '✗'}")
        lbl.setStyleSheet(
            f"background-color: {'#c8e6c9' if status else '#ffcdd2'}; border: 1px solid black; padding: 10px;")
        return lbl

    def update_indicator(self, label, text, status):
        label.setText(f"{text}: {'✓' if status else '✗'}")
        label.setStyleSheet(
            f"background-color: {'#c8e6c9' if status else '#ffcdd2'}; border: 1px solid black; padding: 10px;")

    def start_motor(self):
        self.motor_running = True
        self.motor_status.setText("MOTOR: RUNNING")
        self.motor_status.setStyleSheet(
            "background-color: #e8f5e9; color: #2e7d32; font-size: 22px; font-weight: bold; padding: 15px; border-radius: 10px;")
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.speed_slider.setEnabled(True)
        self.update_home_status()

    def stop_motor(self):
        self.motor_running = False
        self.motor_speed = 0
        self.speed_slider.setValue(0)
        self.speed_display.setText("0 RPM")
        self.motor_status.setText("MOTOR: STOPPED")
        self.motor_status.setStyleSheet(
            "background-color: #ffebee; color: #c62828; font-size: 22px; font-weight: bold; padding: 15px; border-radius: 10px;")
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.speed_slider.setEnabled(False)
        self.update_home_status()

    def update_speed(self, val):
        self.motor_speed = val
        self.speed_display.setText(f"{val} RPM")
        self.update_home_status()

    def start_auto(self):
        self.auto_running = True
        self.auto_timer.start(2000)
        self.auto_start_btn.setEnabled(False)
        self.auto_stop_btn.setEnabled(True)
        self.auto_status.setText("AUTO CYCLE: RUNNING")
        self.update_home_status()

    def stop_auto(self):
        self.auto_running = False
        self.auto_timer.stop()
        self.auto_start_btn.setEnabled(True)
        self.auto_stop_btn.setEnabled(False)
        self.auto_status.setText("AUTO CYCLE: STOPPED")
        self.update_home_status()

    def auto_cycle_step(self):
        actions = ["🔍 Detecting...", "📷 Analyzing Bud...", "✂️ CUTTING!", "✅ SUCCESS"]
        self.process_label.setText(random.choice(actions))
        if "SUCCESS" in self.process_label.text():
            self.bud_count += 1
            self.bud_count_label.setText(str(self.bud_count))
            self.efficiency_label.setText(f"{random.randint(85, 99)}%")
            self.update_home_status()

    def start_camera(self):
        self.camera = cv2.VideoCapture(0)
        if self.camera.isOpened():
            self.camera_active = True
            self.camera_timer.start(30)
            self.cam_start_btn.setEnabled(False)
            self.cam_stop_btn.setEnabled(True)
        else:
            QMessageBox.warning(self, "Camera", "No camera found!")

    def stop_camera(self):
        self.camera_active = False
        self.camera_timer.stop()
        if self.camera: self.camera.release()
        self.camera_label.setText("Camera Feed (STOPPED)")
        self.cam_start_btn.setEnabled(True)
        self.cam_stop_btn.setEnabled(False)

    def update_camera_feed(self):
        ret, frame = self.camera.read()
        if ret:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = QImage(frame.data, frame.shape[1], frame.shape[0], QImage.Format_RGB888)
            self.camera_label.setPixmap(QPixmap.fromImage(img).scaled(640, 480))

    def update_home_status(self):
        self.status_items["Motor RPM"].setText(str(self.motor_speed))
        self.status_items["Bud Count"].setText(str(self.bud_count))
        self.status_items["System Status"].setText(
            "AUTO" if self.auto_running else "MANUAL" if self.motor_running else "READY")

    def emergency_stop(self):
        self.stop_motor()
        self.stop_auto()
        self.stop_camera()
        QMessageBox.critical(self, "EMERGENCY", "SYSTEM HALTED!")


if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    win = SugarcaneMachineUI()
    win.show()
    sys.exit(app.exec_())