from PyQt6.QtWidgets import (QMainWindow, QWidget,
                              QVBoxLayout, QHBoxLayout,
                                QLabel, QPushButton, QGridLayout, QFileDialog)
from gui.pendulum_view import PendulumWidget
from multiprocessing import Queue
from processor import DataProcessor
import pyqtgraph as pg
from PyQt6.QtCore import QTimer
from sensor_worker import SensorWorker
from logger import DataLogger

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.data_queue = Queue()
        self.processor = DataProcessor(self.data_queue)
        self.sensor_worker = SensorWorker("COM9", self.data_queue)
        self.logger = None
        self.sensor_worker.start()
        self.setWindowTitle("Pendulum GUI")
        self.resize(800, 600)

        central_widget = QWidget()
        central_widget.setStyleSheet("background-color: #a0b070;")
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)
        layout.addWidget(QLabel("Pendulum Label"))

        self.pendulum_view = PendulumWidget()
        self.pendulum_view.set_angle(30)

        self.current_angle_label = QLabel("Current angle: --")
        self.min_angle_label = QLabel("Minimum angle: --")
        self.max_angle_label = QLabel("Maximum angle: --")
        self.rms_label = QLabel("RMS: --")

        stats_panel = QWidget()
        stats_layout =QVBoxLayout(stats_panel)
        stats_layout.addWidget(self.current_angle_label)
        stats_layout.addWidget(self.min_angle_label)
        stats_layout.addWidget(self.max_angle_label)
        stats_layout.addWidget(self.rms_label)

        self.angle_plot = pg.PlotWidget()
        self.angle_plot.getViewBox().setMouseEnabled(x=False, y=False)
        self.angle_plot.setLabel("bottom", "Time", units="s")
        self.angle_plot.setLabel("left", "Angle", units="degrees")

        self.histogram_plot = pg.PlotWidget()
        self.histogram_plot.getViewBox().setMouseEnabled(x=False, y=False)
        self.histogram_plot.setLabel("bottom", "Angle", units="degrees")
        self.histogram_plot.setLabel("left", "Count")
        self.histogram_bars = pg.BarGraphItem(x=[0], height=[0], width=1)
        self.histogram_plot.addItem(self.histogram_bars)

        top_row = QHBoxLayout()
        top_row.addWidget(self.pendulum_view, 1)
        top_row.addWidget(stats_panel, 1)
        layout.addLayout(top_row, 1)
        
        plots_row = QHBoxLayout()
        plots_row.addWidget(self.angle_plot, 1)
        plots_row.addWidget(self.histogram_plot, 1)
        layout.addLayout(plots_row, 1)

        self.start_calibration_button = QPushButton("Start calibration")
        self.set_zero_button = QPushButton("Set zero offset")
        self.cancel_calibration_button = QPushButton("Cancel calibration")
        self.save_calibration_button = QPushButton("Save calibration")

        self.start_measurement_button = QPushButton("Start measurement")
        self.stop_measurement_button = QPushButton("Stop measurement")

        self.start_logging_button = QPushButton("Start logging")
        self.stop_logging_button = QPushButton("Stop logging")

        buttons_layout = QGridLayout()
        buttons_layout.addWidget(self.start_calibration_button, 0, 0)
        buttons_layout.addWidget(self.cancel_calibration_button, 0, 1)
        buttons_layout.addWidget(self.set_zero_button, 1, 0)
        buttons_layout.addWidget(self.save_calibration_button, 1, 1)
        buttons_layout.addWidget(self.start_measurement_button, 2, 0)
        buttons_layout.addWidget(self.stop_measurement_button, 2, 1)
        buttons_layout.addWidget(self.start_logging_button, 3, 0)
        buttons_layout.addWidget(self.stop_logging_button, 3, 1)

        layout.addLayout(buttons_layout)

        self.status_label = QLabel("State: IDLE")
        layout.addWidget(self.status_label)

        self.start_calibration_button.clicked.connect(self.start_calibration)
        self.cancel_calibration_button.clicked.connect(self.stop_calibration)
        self.set_zero_button.clicked.connect(self.set_zero_offset)
        self.save_calibration_button.clicked.connect(self.save_calibration)
        self.start_measurement_button.clicked.connect(self.start_measurement)
        self.stop_measurement_button.clicked.connect(self.stop_measurement)
        self.start_logging_button.clicked.connect(self.start_logging)
        self.stop_logging_button.clicked.connect(self.stop_logging)

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.refresh_dashboard)
        self.refresh_timer.start(10)

        self.update_clickability()

        self.angle_curve = self.angle_plot.plot()

    def start_calibration(self):
        self.processor.start_calibration()
        self.status_label.setText(f"State: {self.processor.state}")
        self.update_clickability()

    def set_zero_offset(self):
        self.processor.set_zero_offset(self.processor.latest_raw_adc)

    def stop_calibration(self):
        self.processor.stop_calibration()
        self.status_label.setText(f"State: {self.processor.state}")
        self.update_clickability()

    def save_calibration(self):
        self.processor.save_calibration()
        self.status_label.setText(f"State: {self.processor.state}")
        self.update_clickability()

    def start_measurement(self):
        self.processor.start_measurement()
        self.status_label.setText(f"State: {self.processor.state}")
        self.update_clickability()

    def stop_measurement(self):
        self.processor.stop_measurement()
        self.status_label.setText(f"State: {self.processor.state}")
        self.update_clickability()

    def start_logging(self):
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Save measurement",
            "pendulum_data.csv",
            "CSV files (*.csv)",
        )
        if not filename:
            return

        self.logger = DataLogger(filename)
        self.update_clickability()

    def stop_logging(self):
        self.logger.close()
        self.logger = None
        self.update_clickability()

    def update_clickability(self):
        state = self.processor.state
        idle = state == self.processor.IDLE
        calibrating = state == self.processor.CALIBRATING
        measuring = state == self.processor.MEASURING

        self.start_calibration_button.setEnabled(idle)
        self.cancel_calibration_button.setEnabled(calibrating)
        self.set_zero_button.setEnabled(calibrating)
        self.save_calibration_button.setEnabled(calibrating)

        self.start_measurement_button.setEnabled(idle)
        self.stop_measurement_button.setEnabled(measuring)

        logging = self.logger is not None
        self.start_logging_button.setEnabled(measuring and not logging)
        self.stop_logging_button.setEnabled(measuring and logging)

    def refresh_dashboard(self):
        readings = self.processor.process_pending_readings()

        for timestamp_ms, raw_adc_value, angle, status_flag in readings:
            self.pendulum_view.set_angle(angle)

            if self.logger is not None:
                self.logger.log_reading(
                    timestamp_ms,
                    raw_adc_value,
                    angle,
                    status_flag,
                )

        timestamps_ms = list(self.processor.timestamp)
        if timestamps_ms:
            elapsed_seconds = [
                (timestamp - timestamps_ms[0]) / 1000
                for timestamp in timestamps_ms
            ]
            self.angle_curve.setData(
                elapsed_seconds,
                list(self.processor.angles),
            )

        current, minimum, maximum, rms = self.processor.get_statistics()

        if current is not None:
            self.current_angle_label.setText(f"Current angle: {current:.2f}")
            self.min_angle_label.setText(f"Minimum angle: {minimum:.2f}")
            self.max_angle_label.setText(f"Maximum angle: {maximum:.2f}")
            self.rms_label.setText(f"RMS: {rms:.2f}")

        centers, counts = self.processor.get_histogram()
        if centers:
            bin_width = centers[1] - centers[0] if len(centers) > 1 else 1
            self.histogram_bars.setOpts(
                x=centers,
                height=counts,
                width=bin_width,
            )

        if self.logger is not None:
            self.logger.log_reading(
                timestamp_ms,
                raw_adc_value,
                angle,
                status_flag
            )
    def closeEvent(self, event):
        if self.sensor_worker.is_alive():
            self.sensor_worker.terminate()
            self.sensor_worker.join()
        event.accept()