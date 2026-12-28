# GY-271 Magnetometer – QMC5883P on Raspberry Pi

![Python](https://img.shields.io/badge/Python-3-blue)
![Platform](https://img.shields.io/badge/Platform-Raspberry%20Pi-red)
![Interface](https://img.shields.io/badge/Interface-I2C-green)
![Sensor](https://img.shields.io/badge/Sensor-QMC5883P-orange)

A lightweight Python example for reading magnetic field measurements and calculating compass headings using a QMC5883P magnetometer connected to a Raspberry Pi.

## Background

GY-271 magnetometer modules are widely available from online marketplaces. However, the product description does not always match the actual sensor installed on the board.

Some modules advertised as QMC5883L contain a QMC5883P instead. Although these sensors serve a similar purpose, they use different I²C addresses and register maps and require compatible software drivers.

This repository was created to help users identify these modules and operate the QMC5883P using Python and the Adafruit CircuitPython library.

## Features

- Three-axis magnetic field measurements in microtesla (µT)
- Compass heading calculation from 0° to 360°
- Configurable magnetic declination
- Data-ready status monitoring
- Magnetic sensor overflow monitoring
- Continuous terminal output
- Lightweight implementation suitable for Raspberry Pi

## Sensor Identification

The GY-271 designation alone does not reliably identify the installed magnetometer chip.

The following table lists the typical 7-bit I²C addresses of commonly encountered sensor variants:

| Sensor | I²C address |
|---|---|
| HMC5883L | `0x1E` |
| QMC5883L | `0x0D` |
| QMC5883P | `0x2C` |

An I²C address of `0x2C` is a strong indication that the module contains a QMC5883P rather than a QMC5883L. The address alone, however, is not definitive proof of the sensor type.

This project specifically targets the **QMC5883P**.

## Hardware Requirements

- Raspberry Pi with an accessible I²C interface
- GY-271 or compatible QMC5883P magnetometer module
- Jumper wires
- Raspberry Pi OS
- Python 3

## Wiring

Connect the magnetometer to the Raspberry Pi as follows:

| Sensor pin | Raspberry Pi | Physical pin |
|---|---|---|
| VCC | 3.3 V | Pin 1 |
| SDA | GPIO 2 / SDA | Pin 3 |
| SCL | GPIO 3 / SCL | Pin 5 |
| GND | Ground | Pin 6 |

Use a 3.3 V-compatible module and verify its pinout before connecting it.

The Raspberry Pi GPIO interface is not 5 V tolerant.

## Enable I²C

Open the Raspberry Pi configuration utility:

```bash
sudo raspi-config
```

Navigate to:

```text
Interface Options → I2C → Enable
```

Install the required I²C utilities:

```bash
sudo apt update
sudo apt install -y i2c-tools python3-pip
```

Scan the default I²C bus:

```bash
i2cdetect -y 1
```

A connected QMC5883P will typically appear at address `0x2C`.

Example:

```text
     0  1  2  3  4  5  6  7  8  9  a  b  c  d  e  f
00:          -- -- -- -- -- -- -- -- -- -- -- -- --
10: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
20: -- -- -- -- -- -- -- -- -- -- -- -- 2c -- -- --
30: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
40: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
50: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
60: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
70: -- -- -- -- -- -- -- --
```

## Installation

Clone this repository:

```bash
git clone https://github.com/4zap/GY-271-QMC5883L-magnetometer-sensor.git

cd GY-271-QMC5883L-magnetometer-sensor
```

### Python Dependencies

This project uses the following Adafruit libraries:

- Adafruit Blinka
- Adafruit CircuitPython QMC5883P

### Raspberry Pi OS Bookworm and Newer

Recent versions of Raspberry Pi OS use an externally managed Python environment in accordance with PEP 668.

The recommended installation method is a Python virtual environment:

```bash
sudo apt install -y python3-venv

python3 -m venv --system-site-packages .venv

source .venv/bin/activate

python -m pip install adafruit-blinka \
    adafruit-circuitpython-qmc5883p
```

Alternatively, experienced users who intentionally maintain a system-wide Python installation can use:

```bash
sudo python3 -m pip install --break-system-packages \
    adafruit-blinka \
    adafruit-circuitpython-qmc5883p
```

**Note:** The system-wide installation bypasses Python package management protections and may interfere with operating system packages.

Choose one installation method, not both.

## Usage

Run the Python example:

```bash
python3 get_data.py
```

If you installed the dependencies in a virtual environment, activate it before running the script.

The program continuously reads the magnetic field along all three sensor axes and calculates a compass heading.

Press `Ctrl+C` to terminate the program.

### Example Output

```text
QMC5883P ready@ 0x2C – STRG+C quit.
Bx=   24.81 µT  By=   20.60 µT  Bz=  -41.32 µT  DRDY=True  OFLOW=False  Heading= 42.71°
```

The values above are illustrative.

### Output Parameters

| Parameter | Description |
|---|---|
| Bx | Magnetic field along the X-axis in µT |
| By | Magnetic field along the Y-axis in µT |
| Bz | Magnetic field along the Z-axis in µT |
| DRDY | Sensor data-ready status |
| OFLOW | Sensor overflow status |
| Heading | Calculated heading in degrees, including configured declination |

The default measurement output interval is 200 milliseconds, corresponding to approximately five output updates per second.

The actual sensor sampling rate is independent of this output interval.

## Heading Calculation

The heading is calculated from the horizontal magnetic field components using the two-argument arctangent function:

```python
heading = math.degrees(math.atan2(y, x))
heading = (heading + MAG_DECL_DEG) % 360.0
```

The result is normalized to a range from 0° to less than 360°.

The physical sensor orientation and axis alignment determine how the calculated heading relates to the actual direction of the device.

## Magnetic Declination

Magnetic declination, also known as magnetic variation, is the angular difference between magnetic north and true north.

It varies depending on geographic location and time.

To configure magnetic declination, modify the following parameter in `get_data.py`:

```python
MAG_DECL_DEG = 3.0
```

Use positive values for east declination and negative values for west declination.

The default value is an example and should be adjusted for the intended location.

Magnetic declination can be calculated using the NOAA Magnetic Field Calculator:

https://www.ngdc.noaa.gov/geomag/calculators/magcalc.shtml

## Calibration and Accuracy

Magnetometers are sensitive to their installation environment.

Measurement accuracy can be affected by:

- Permanent magnets
- Electric motors
- Loudspeakers
- High-current electrical wiring
- Ferromagnetic materials
- Nearby electronic equipment
- Sensor mounting orientation
- Hard-iron and soft-iron distortions

For accurate heading measurements, the magnetometer should be calibrated in its final installation position.

The current implementation does not include hard-iron calibration, soft-iron compensation or tilt compensation.

The sensor should therefore be kept approximately horizontal when calculating a heading.

## Troubleshooting

| Problem | Possible cause or solution |
|---|---|
| No I²C device detected | Check wiring, power supply and I²C configuration |
| Sensor detected at `0x0D` | The module may contain a QMC5883L |
| Sensor detected at `0x1E` | The module may contain an HMC5883L |
| Sensor detected at `0x2C` | The module may contain a QMC5883P |
| Python module not found | Install the required Adafruit libraries in the active Python environment |
| Externally managed environment error | Use the virtual environment installation method |
| Incorrect heading | Check sensor orientation, calibration and magnetic declination |
| Unstable measurements | Check for nearby magnetic interference |
| OFLOW=True | The sensor reports an overflow condition |

## Potential Applications

- Electronic compass prototypes
- Marine instrumentation experiments
- Robotics
- Embedded Linux projects
- Magnetic field monitoring
- Educational projects
- DIY navigation instruments

## Technical Limitations

This repository provides a basic magnetometer example intended for development, experimentation and educational purposes.

The current implementation is not a calibrated or certified navigation instrument.

It must not be used as the sole source of heading information for marine navigation or other safety-critical applications.

## References and Acknowledgements

This project uses the Adafruit CircuitPython QMC5883P driver.

- [Adafruit QMC5883P Triple-Axis Magnetometer Guide](https://learn.adafruit.com/adafruit-qmc5883p-triple-axis-magnetometer)
- [Adafruit CircuitPython QMC5883P Library](https://github.com/adafruit/Adafruit_CircuitPython_QMC5883P)
- [Adafruit Blinka](https://github.com/adafruit/Adafruit_Blinka)
- [NOAA Magnetic Field Calculator](https://www.ngdc.noaa.gov/geomag/calculators/magcalc.shtml)
- [PEP 668 – Externally Managed Python Environments](https://peps.python.org/pep-0668/)

## Author

Developed and maintained by [4zap](https://github.com/4zap).

Contributions, suggestions and reports of hardware compatibility issues are welcome.

## Project Status

Functional proof of concept.

Further improvements may include sensor calibration, configurable command-line parameters, structured data output and improved error handling.
