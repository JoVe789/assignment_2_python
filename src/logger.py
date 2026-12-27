import csv

class DataLogger:
    def __init__(self, filename):
        self.file = open(filename, "w", newline="")
        self.writer = csv.writer(self.file)
        self.writer.writerow(["timestamp_ms", "raw_adc_value", "angle", "status_flag"])

    def log_reading(self, timestamp_ms, raw_adc_value, angle, status_flag):
        self.writer.writerow([timestamp_ms, raw_adc_value, angle, status_flag])

    def close(self):
        self.file.close()