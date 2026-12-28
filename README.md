# GY-271 Magnetometer – QMC5883P on Raspberry Pi

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Python Tests](https://github.com/4zap/GY-271-QMC5883L-magnetometer-sensor/actions/workflows/tests.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3-blue)
![Platform](https://img.shields.io/badge/Platform-Raspberry%20Pi-red)
![Interface](https://img.shields.io/badge/Interface-I2C-green)
![Sensor](https://img.shields.io/badge/Sensor-QMC5883P-orange)
![Status](https://img.shields.io/badge/Status-Development-yellow)

A lightweight Python application for reading magnetic
field measurements and calculating compass headings
using a QMC5883P magnetometer connected to a Raspberry Pi.

## Background

GY-271 magnetometer modules are widely available from
online marketplaces. However, the product description
does not always match the actual sensor installed on
the board.

Some modules advertised as QMC5883L contain a QMC5883P
instead. These sensors use different I2C addresses
and register maps and require compatible software drivers.

This project helps users identify and operate QMC5883P
magnetometer modules using Python and the Adafruit
CircuitPython library.

## Features

- Three-axis magnetic field measurements in microtesla
- Independent raw sensor data conversion
- Automatic sensor sensitivity detection
- Total magnetic field magnitude calculation
- Compass heading calculation from 0 to 360 degrees
- Configurable magnetic declination
- Configurable heading alignment offset
- Configurable I2C address
- Configurable measurement interval
- Data-ready status monitoring
- Configurable data-ready timeout
- Sensor overflow monitoring
- Automatic retry after detected I2C errors
- Optional debug logging
- Graceful shutdown using Ctrl+C
- Lightweight implementation
- 23 hardware-independent unit tests
- Continuous integration with GitHub Actions

## Sensor Identification

The GY-271 designation alone does not reliably identify
the magnetometer chip installed on the module.

| Sensor | Typical I2C address |
|--------|---------------------|
| HMC5883L | `0x1E` |
| QMC5883L | `0x0D` |
| QMC5883P | `0x2C` |

An I2C address of `0x2C` is a strong indication that
the module contains a QMC5883P rather than a QMC5883L.

The address alone is not definitive proof of the sensor
type. The Adafruit driver additionally verifies the
QMC5883P chip ID during initialization.

This project specifically targets the QMC5883P.

## Hardware Requirements

- Raspberry Pi with an accessible I2C interface
- GY-271 or compatible QMC5883P magnetometer module
- Jumper wires
- Raspberry Pi OS
- Python 3

## Wiring

| Sensor pin | Raspberry Pi | Physical pin |
|------------|--------------|--------------|
| VCC | 3.3 V | Pin 1 |
| SDA | GPIO 2 / SDA | Pin 3 |
| SCL | GPIO 3 / SCL | Pin 5 |
| GND | Ground | Pin 6 |

Verify the pinout of your specific module before
connecting it.

Use a 3.3 V-compatible module. Raspberry Pi GPIO
pins are not 5 V tolerant.

## Enable I2C

Open the Raspberry Pi configuration utility:

```bash
sudo raspi-config
```

Navigate to:

    Interface Options -> I2C -> Enable

Install the required system packages:

```bash
sudo apt update
sudo apt install -y git i2c-tools python3-pip python3-venv
```

Scan the default I2C bus:

```bash
i2cdetect -y 1
```

Example output:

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

The QMC5883P typically appears at address `0x2C`.

## Installation

Clone this repository:

```bash
git clone https://github.com/4zap/GY-271-QMC5883L-magnetometer-sensor.git

cd GY-271-QMC5883L-magnetometer-sensor
```

### Python Dependencies

This project uses:

- Adafruit Blinka
- Adafruit CircuitPython QMC5883P

### Raspberry Pi OS Bookworm and Newer

Recent versions of Raspberry Pi OS use externally
managed Python environments in accordance with PEP 668.

The recommended installation method is a virtual
Python environment:

```bash
python3 -m venv --system-site-packages .venv

source .venv/bin/activate

python -m pip install -r requirements.txt
```

### Alternative: System-wide Installation

Experienced users who intentionally maintain a
system-wide Python installation can use:

```bash
sudo python3 -m pip install --break-system-packages -r requirements.txt
```

Warning: This method bypasses Python package management
protections and may interfere with operating system
packages.

Choose one installation method, not both.

## Usage

Start the application:

```bash
python3 get_data.py
```

If a virtual environment was used during installation,
activate it before running the application.

Display all available command-line options:

```bash
python3 get_data.py --help
```

### Command-line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--address` | I2C address | `0x2C` |
| `--declination` | Magnetic declination in degrees | `0.0` |
| `--offset` | Heading alignment offset in degrees | `0.0` |
| `--interval` | Output interval in seconds | `0.2` |
| `--timeout` | Data-ready timeout in seconds | `1.0` |
| `--debug` | Debug logging and raw sensor output | Disabled |
| `--help` | Display command-line help | |

### Examples

Use a magnetic declination of 3 degrees:

```bash
python3 get_data.py --declination 3.0
```

Apply a heading alignment offset:

```bash
python3 get_data.py --offset 90
```

Change the output interval to one second:

```bash
python3 get_data.py --interval 1
```

Enable debug logging:

```bash
python3 get_data.py --debug
```

Combine multiple options:

```bash
python3 get_data.py --declination 3.0 --offset 90 --interval 1
```

Press Ctrl+C to terminate the application.

## Output Parameters

| Parameter | Description |
|-----------|-------------|
| Bx | Magnetic field along the X-axis (µT) |
| By | Magnetic field along the Y-axis (µT) |
| Bz | Magnetic field along the Z-axis (µT) |
| Btotal | Total magnetic field magnitude (µT) |
| Heading | Calculated heading in degrees |

The default output interval is 200 milliseconds,
corresponding to approximately five updates per second.

The actual sensor sampling rate is independent of
the application output interval.

See Known Issues and Driver Compatibility below
for important information about magnetic field units.

## Heading Calculation

The heading is calculated using the horizontal
magnetic field components:

```python
heading = math.degrees(math.atan2(y, x))

heading = (heading + declination + offset) % 360.0
```

The result is normalized to a range from zero
to less than 360 degrees.

The physical sensor orientation and axis alignment
determine how the calculated heading relates to
the actual direction of the device.

## Magnetic Declination

Magnetic declination, also known as magnetic variation,
is the angular difference between magnetic north
and true north.

It varies depending on geographic location and time.

Use positive values for east declination and negative
values for west declination.

The default value is zero degrees.

The appropriate local value can be calculated using
the NOAA Magnetic Field Calculator:

https://www.ngdc.noaa.gov/geomag/calculators/magcalc.shtml

## Calibration and Accuracy

Magnetometers are sensitive to their installation
environment.

Measurement accuracy can be affected by:

- Permanent magnets
- Electric motors
- Loudspeakers
- High-current electrical wiring
- Ferromagnetic materials
- Nearby electronic equipment
- Sensor mounting orientation
- Hard-iron distortions
- Soft-iron distortions

For accurate heading measurements, the magnetometer
should be calibrated in its final installation position.

The current implementation does not include hard-iron
calibration, soft-iron compensation or tilt compensation.

The sensor should therefore be kept approximately
horizontal when calculating a heading.

## Known Issues and Driver Compatibility

### Incorrect magnetic field units in Adafruit driver 1.0.4

During hardware testing, a unit conversion issue was
identified in the Adafruit CircuitPython QMC5883P driver.

The magnetic property returns values in Gauss instead
of the documented microtesla (µT).

The missing conversion factor is 100.

This issue was reproduced on a Raspberry Pi using a
physical QMC5883P magnetometer.

#### Hardware Test Results

Test environment:

- Raspberry Pi OS
- Python 3.11
- Adafruit QMC5883P driver version 1.0.4
- QMC5883P magnetometer at I2C address 0x2C
- Sensor range: ±8 Gauss
- Sensitivity: 3750 LSB/Gauss

Example measurements:

| Axis | Raw value | Driver output | Corrected value (µT) |
|------|----------:|--------------:|---------------------:|
| X | -1089 | -0.2936 | -29.04 |
| Y | -443 | -0.1211 | -11.81 |
| Z | -1891 | -0.4899 | -50.43 |

The raw values and driver output were obtained from
consecutive measurements, so minor differences
are expected.

Ten consecutive corrected measurements produced
total magnetic field magnitudes between 56.63 µT
and 59.38 µT.

These values are physically plausible, but absolute
sensor accuracy has not been independently calibrated.

#### Upstream Bug Report

Reported upstream by 4zap:

https://github.com/adafruit/Adafruit_CircuitPython_QMC5883P/issues/5

#### Implemented Workaround

To avoid dependency on the driver's unit conversion,
this project calculates magnetic field values
directly from raw sensor measurements.

The conversion is based on the configured sensor range:

```python
microtesla = raw_value * 100.0 / lsb_per_gauss
```

This approach also prevents double conversion if the
upstream driver is corrected in a future release.

The workaround has been successfully tested on physical
QMC5883P hardware using Adafruit driver version 1.0.4.

Magnetic field measurements are now reported in microtesla.

Compass heading calculations using atan2 are unaffected
by a uniform positive scaling factor.

## Troubleshooting

| Problem | Possible cause or solution |
|---------|----------------------------|
| No I2C device detected | Check wiring, power and I2C configuration |
| Device at 0x0D | Module may contain a QMC5883L |
| Device at 0x1E | Module may contain an HMC5883L |
| Device at 0x2C | Module may contain a QMC5883P |
| Python module not found | Install the required dependencies |
| Externally managed environment | Use the virtual environment installation method |
| Incorrect heading | Check orientation, calibration and declination |
| Unstable measurements | Check for magnetic interference |
| Sensor overflow | Check for strong magnetic fields |
| Unexpectedly low field values | See the known driver unit conversion issue |

## Potential Applications

- Electronic compass prototypes
- Marine instrumentation experiments
- Robotics
- Embedded Linux projects
- Magnetic field monitoring
- Educational projects
- DIY navigation instruments

## Technical Limitations

This project is intended for development,
experimentation and educational purposes.

The current implementation is not a calibrated
or certified navigation instrument.

It must not be used as the sole source of heading
information for marine navigation or other
safety-critical applications.

## References and Acknowledgements

This project uses the Adafruit CircuitPython
QMC5883P driver.

- [Adafruit QMC5883P Guide](https://learn.adafruit.com/adafruit-qmc5883p-triple-axis-magnetometer)
- [Adafruit CircuitPython QMC5883P](https://github.com/adafruit/Adafruit_CircuitPython_QMC5883P)
- [Adafruit Blinka](https://github.com/adafruit/Adafruit_Blinka)
- [Adafruit Issue #5](https://github.com/adafruit/Adafruit_CircuitPython_QMC5883P/issues/5)
- [NOAA Magnetic Field Calculator](https://www.ngdc.noaa.gov/geomag/calculators/magcalc.shtml)
- [PEP 668](https://peps.python.org/pep-0668/)

## Author

Developed and maintained by
[4zap](https://github.com/4zap).

Contributions, suggestions and hardware compatibility
reports are welcome.

## Project Status

Active development.

The basic implementation has been tested on physical
QMC5883P hardware connected to a Raspberry Pi.

Planned improvements:

- Sensor calibration
- Structured data output
- Further hardware compatibility testing

## Testing and Validation

The project includes 23 hardware-independent unit tests.

Run the test suite:

    python3 -m unittest discover -s tests -v

Local test result: 23 of 23 tests passed.

GitHub Actions is configured to test Python 3.10 through
3.14 on every push and pull request.

Hardware validation completed on a Raspberry Pi:

- Direct sensor register access
- Magnetic field conversion to microtesla
- Total magnetic field magnitude
- Compass heading calculation
- Unavailable I2C device handling
- Automatic initialization retries
- Graceful shutdown

Data-ready timeout handling was successfully tested
using a simulated sensor.

Physical overflow testing, recovery after sensor
disconnection and long-term stability testing remain
pending.

The tested Adafruit driver version is pinned to 1.0.4
in requirements.txt.

## License

This project is licensed under the MIT License.

See the [LICENSE](LICENSE) file for details.

Copyright (c) 2026 4zap.
