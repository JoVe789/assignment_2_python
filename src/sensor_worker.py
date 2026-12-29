import serial
from multiprocessing import Process

def parse_packet(line):
    line = line.strip()

    if not line.startswith("$PEND,"):
        raise ValueError("Not a PEND packet")
    if line.count("*") != 1:
        raise ValueError("Expected one checksum separator")
    
    payload, checksum = line[1:].split("*")
    calculated_checksum = 0
    for character in payload:
        calculated_checksum ^= ord(character)
    received_checksum = int(checksum, 16)
    if calculated_checksum != received_checksum:
        raise ValueError("Checksum mismatch")

    fields = payload.split(",")
    if len(fields) != 4 or fields[0] != "PEND":
        raise ValueError("Unexpected packet fields")

    timestamp_ms = int(fields[1])
    raw_adc_value = int(fields[2])
    status_flag = int(fields[3])

    return timestamp_ms, raw_adc_value, status_flag

class SensorWorker(Process):
    def __init__(self, port, output_queue, logger=None):
        super().__init__()
        self.port = port
        self.output_queue = output_queue
        self.logger = logger

    def run(self):
        with serial.Serial(self.port, 115200, timeout=1) as esp:
            while True:
                raw_line = esp.readline()

                if not raw_line:
                    continue
                
                line = raw_line.decode("ascii").strip()
            

                try:
                    reading = parse_packet(line)
                except ValueError as error:
                    print(f"Ignoring invalid packet: {error}")
                    continue

                timestamp_ms, raw_adc_value, status_flag = reading

                self.output_queue.put(reading)

