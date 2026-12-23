import serial  

with serial.Serial("COM9", 115200, timeout=1) as esp:
    while True:
        packet = esp.readline()
        print(packet.decode("utf-8", errors="replace").strip())