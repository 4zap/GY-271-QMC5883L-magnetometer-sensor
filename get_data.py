#!/usr/bin/env python3

import time, math
import board, busio
from adafruit_qmc5883p import QMC5883P

#open i2c bus
i2c = busio.I2C(board.SCL, board.SDA)

# Sensor at 0x2c
sensor = QMC5883P(i2c, address=0x2C)

MAG_DECL_DEG = 3.0  

print("QMC5883P ready@ 0x2C – STRG+C quit.")
while True:
    x, y, z = sensor.magnetic

    oflow = sensor.overflow
    drdy  = sensor.data_ready

    # Heading 
    h = math.degrees(math.atan2(y, x))
    if h < 0: h += 360.0
    h = (h + MAG_DECL_DEG) % 360.0

    print(f"Bx={x:8.2f} µT  By={y:8.2f} µT  Bz={z:8.2f} µT  "
          f"DRDY={drdy}  OFLOW={oflow}  Heading={h:6.2f}°")
    time.sleep(0.2)
