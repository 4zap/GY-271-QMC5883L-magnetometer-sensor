# GY-271-QMC5883L 
GY-271 QMC5883L connected to a raspberry pi to build a compass app or measuring magnetic fields



GY-271 QMC5883L magenetometer sensor is sold at some marketplaces, but it is a QMC5883P! 

```bash
i2cdetect -y 1
```

i2cdetect will output 0x2C as address. Clear sign, its a P, not L. 

There is a adafruit library available https://learn.adafruit.com/adafruit-qmc5883p-triple-axis-magnetometer?view=all

To read this sensor from i2c bus via python just install

```bash
sudo pip3 install adafruit-blinka adafruit-circuitpython-qmc5883p
```

to get it running. Use get_data.py to read sensor and print values in terminal.

Adjust magnetic variation for nautic applications according to your current geo location at line 12
```python
MAG_DECL_DEG = 3.0
```
You can calculate this variation at https://www.ngdc.noaa.gov/geomag/calculators/magcalc.shtml


