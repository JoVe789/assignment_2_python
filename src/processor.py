from multiprocessing import Process
from collections import deque
import math

class Processor(Process):
    IDLE = "IDLE"
    CALIBRATING = "CALIBRATING"
    MEASURING = "MEASURING"
    
    def __init__(self, input_queue, output_queue):
        super().__init__()
        self.input_queue = input_queue
        self.output_queue = output_queue
        self.state = self.IDLE
        self.zero_offset = 0
        self.buffer_size = 1000
        self.timestamp = deque(maxlen=self.buffer_size)
        self.angles = deque(maxlen=self.buffer_size)

    def start_calibration(self):
        self.state = self.CALIBRATING

    def set_zero_offset(self, raw_adc_value):
        if self.state == self.CALIBRATING:
            self.zero_offset = raw_adc_value

    def save_calibration(self):
        if self.state == self.CALIBRATING:
            self.state = self.IDLE

    def start_measurement(self):
        self.state = self.MEASURING

    def stop_measurement(self):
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

    def run(self):
        while True:
            timestamp_ms, raw_adc_value, status_flag = self.input_queue.get()
            
            if self.state != self.MEASURING:
                continue
            
            angle = raw_adc_value - self.zero_offset
            self.timestamp.append(timestamp_ms)
            self.angles.append(angle)
            result = (timestamp_ms, raw_adc_value, angle, status_flag)
            self.output_queue.put(result)