from queue import Empty
from collections import deque
import math

class DataProcessor:
    IDLE = "IDLE"
    CALIBRATING = "CALIBRATING"
    MEASURING = "MEASURING"
    
    def __init__(self, input_queue):
       
        self.input_queue = input_queue
        self.state = self.IDLE
        self.zero_offset = 0
        self.pending_zero_offset = None
        self.latest_raw_adc = None
        self.buffer_size = 1000
        self.timestamp = deque(maxlen=self.buffer_size)
        self.angles = deque(maxlen=self.buffer_size)
        

    def start_calibration(self):
        if self.state == self.IDLE:
            self.pending_zero_offset = None
            self.state = self.CALIBRATING

    def set_zero_offset(self, raw_adc_value):
        if self.state == self.CALIBRATING and raw_adc_value is not None:
            self.pending_zero_offset = raw_adc_value

    def save_calibration(self):
        if (
            self.state == self.CALIBRATING
            and self.pending_zero_offset is not None
        ):
            self.zero_offset = self.pending_zero_offset
            self.pending_zero_offset = None
            self.state = self.IDLE

    def stop_calibration(self):
        if self.state == self.CALIBRATING:
            self.pending_zero_offset = None
            self.state = self.IDLE

    def start_measurement(self):
        if self.state == self.IDLE:
            self.state = self.MEASURING

    def stop_measurement(self):
        if self.state == self.MEASURING:
            self.state = self.IDLE

    def get_statistics(self):
        if not self.angles:
            return None, None, None, None

        current = self.angles[-1]
        minimum = min(self.angles)
        maximum = max(self.angles)
        rms = math.sqrt(sum(a * a for a in self.angles)/len(self.angles))

        return current, minimum, maximum, rms

    def get_histogram(self, bin_count=20):
        if not self.angles:
            return [], []

        lowest = min(self.angles)
        highest = max(self.angles)

        if lowest == highest:
            return [lowest], [len(self.angles)]

        bin_width = (highest - lowest) / bin_count
        counts = [0] * bin_count

        for angle in self.angles:
            index = int((angle - lowest) / bin_width)
            if index >= bin_count:
                index = bin_count - 1
            counts[index] += 1

        centers = [
            lowest + (index + 0.5) * bin_width
            for index in range(bin_count)
        ]
        return centers, counts

    def process_pending_readings(self):
        results = []

        while True:
            try:
                timestamp_ms, raw_adc_value, status_flag = self.input_queue.get_nowait()
            except Empty:
                break

            self.latest_raw_adc = raw_adc_value

            if self.state != self.MEASURING:
                continue

            calibrated_raw = (raw_adc_value - self.zero_offset) % 4096
            angle = calibrated_raw * 360.0 / 4096.0
            self.timestamp.append(timestamp_ms)
            self.angles.append(angle)

            results.append((timestamp_ms, raw_adc_value, angle, status_flag))

        return results

   