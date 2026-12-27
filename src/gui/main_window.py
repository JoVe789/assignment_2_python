from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QLabel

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
