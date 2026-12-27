from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pendulum Dashboard")
        self.resize(1000, 700) 
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.layout = QVBoxLayout(central_widget)
        title = QLabel("Real-time Pendulum Dashboard")
        self.layout.addWidget(title)
        self.calibration_button = QPushButton("Start Calibration")
        self.layout.addWidget(self.calibration_button)

        self.zero_button = QPushButton("Set Zero Offset")
        self.layout.addWidget(self.zero_button)

        self.save_calibration_button = QPushButton("Save Calibration")
        self.layout.addWidget(self.save_calibration_button)

        self.stop_calibration_button = QPushButton("Stop Calibration")
        self.layout.addWidget(self.stop_calibration_button)

        self.start_measurement_button = QPushButton("Start Measurement")
        self.layout.addWidget(self.start_measurement_button)

        self.stop_measurement_button = QPushButton("Stop Measurement")
        self.layout.addWidget(self.stop_measurement_button)

