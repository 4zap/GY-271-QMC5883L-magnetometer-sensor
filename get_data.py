#!/usr/bin/env python3
"""
GY-271 / QMC5883P Magnetometer

Read three-axis magnetic field measurements, calculate
total magnetic field strength and compass heading.

Platform: Raspberry Pi
Interface: I2C
Default address: 0x2C
Author: 4zap

Driver compatibility:
https://github.com/adafruit/Adafruit_CircuitPython_QMC5883P/issues/5
"""

import argparse
import logging
import math
import struct
import time



# ============================================================
# Default configuration
# ============================================================

DEFAULT_I2C_ADDRESS = 0x2C
DEFAULT_DECLINATION = 0.0
DEFAULT_HEADING_OFFSET = 0.0
DEFAULT_INTERVAL = 0.2
DEFAULT_TIMEOUT = 1.0

RETRY_INTERVAL = 5.0
DATA_READY_POLL_INTERVAL = 0.005

LOGGER = logging.getLogger("QMC5883P")


# ============================================================
# QMC5883P register configuration
# ============================================================

REG_DATA = 0x01

# Range code: (full-scale range, LSB per Gauss)
SENSOR_RANGES = {
    0: (30, 1000.0),
    1: (12, 2500.0),
    2: (8, 3750.0),
    3: (2, 15000.0),
}

MICROTESLA_PER_GAUSS = 100.0


# ============================================================
# Command-line arguments
# ============================================================

def parse_address(value):
    """Parse and validate a 7-bit I2C address."""
    try:
        address = int(value, 0)
    except ValueError:
        raise argparse.ArgumentTypeError(
            "Invalid I2C address."
        )

    if not 0x08 <= address <= 0x77:
        raise argparse.ArgumentTypeError(
            "I2C address must be between 0x08 and 0x77."
        )

    return address


def finite_number(value):
    """Accept only finite numeric values."""
    try:
        number = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(
            "A numeric value is required."
        )

    if not math.isfinite(number):
        raise argparse.ArgumentTypeError(
            "Value must be finite."
        )

    return number


def positive_interval(value):
    """Validate a positive time interval."""
    interval = finite_number(value)

    if interval <= 0:
        raise argparse.ArgumentTypeError(
            "Value must be greater than zero."
        )

    return interval


def parse_arguments():
    """Parse command-line configuration."""
    parser = argparse.ArgumentParser(
        description=(
            "Read a QMC5883P magnetometer and calculate "
            "magnetic field strength and compass headings."
        )
    )

    parser.add_argument(
        "--address",
        type=parse_address,
        default=DEFAULT_I2C_ADDRESS,
        help="I2C address (default: 0x2C)"
    )

    parser.add_argument(
        "--declination",
        type=finite_number,
        default=DEFAULT_DECLINATION,
        help="Magnetic declination in degrees (default: 0.0)"
    )

    parser.add_argument(
        "--offset",
        type=finite_number,
        default=DEFAULT_HEADING_OFFSET,
        help="Heading alignment offset in degrees (default: 0.0)"
    )

    parser.add_argument(
        "--interval",
        type=positive_interval,
        default=DEFAULT_INTERVAL,
        help="Measurement interval in seconds (default: 0.2)"
    )

    parser.add_argument(
        "--timeout",
        type=positive_interval,
        default=DEFAULT_TIMEOUT,
        help="Data-ready timeout in seconds (default: 1.0)"
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging and raw sensor output"
    )

    return parser.parse_args()


# ============================================================
# Magnetic field calculations
# ============================================================

def raw_to_microtesla(raw_value, lsb_per_gauss):
    """Convert raw sensor counts to microtesla."""
    if not math.isfinite(lsb_per_gauss) or lsb_per_gauss <= 0:
        raise ValueError("Invalid sensor sensitivity.")

    return raw_value * MICROTESLA_PER_GAUSS / lsb_per_gauss


def calculate_field_strength(x, y, z):
    """Calculate total magnetic field magnitude."""
    if not all(math.isfinite(v) for v in (x, y, z)):
        raise ValueError("Invalid magnetic field measurement.")

    return math.hypot(x, y, z)


def calculate_heading(x, y, declination=0.0, offset=0.0):
    """
    Calculate heading from horizontal magnetic field components.

    The result is normalized to the range [0, 360).
    No tilt or magnetic distortion compensation is applied.
    """
    if not all(
        math.isfinite(v)
        for v in (x, y, declination, offset)
    ):
        raise ValueError("Invalid heading calculation input.")

    if x == 0.0 and y == 0.0:
        raise ValueError("Horizontal magnetic field is zero.")

    heading = math.degrees(math.atan2(y, x))

    return (
        heading + declination % 360.0 + offset % 360.0
    ) % 360.0


# ============================================================
# Sensor configuration
# ============================================================

def get_sensor_sensitivity(sensor):
    """Determine sensitivity from the configured sensor range."""

    range_code = sensor.range

    if range_code not in SENSOR_RANGES:
        raise ValueError(
            f"Unsupported sensor range code: {range_code}"
        )

    range_gauss, sensitivity = SENSOR_RANGES[range_code]

    LOGGER.info(
        "Sensor range: +/- %d Gauss.",
        range_gauss
    )

    LOGGER.info(
        "Sensor sensitivity: %.0f LSB/Gauss.",
        sensitivity
    )

    return sensitivity


# ============================================================
# Raw sensor access
# ============================================================

def wait_for_data(sensor, timeout):
    """Wait for new sensor data with a bounded timeout."""

    deadline = time.monotonic() + timeout

    while True:
        if sensor.data_ready:
            return

        remaining = deadline - time.monotonic()

        if remaining <= 0:
            raise TimeoutError(
                f"No sensor data received within {timeout:.3f} s."
            )

        time.sleep(
            min(DATA_READY_POLL_INTERVAL, remaining)
        )


def read_raw_data(sensor, timeout):
    """
    Read three signed 16-bit values directly from the sensor.

    Avoid the driver's magnetic property because of the
    reported Gauss/microtesla conversion issue.

    Avoid magnetic_raw because its data-ready polling
    may block indefinitely.
    """

    wait_for_data(sensor, timeout)

    overflow_before = sensor.overflow

    buffer = bytearray(6)

    with sensor.i2c_device as i2c:
        i2c.write_then_readinto(
            bytes([REG_DATA]),
            buffer
        )

    overflow_after = sensor.overflow

    if overflow_before or overflow_after:
        LOGGER.warning(
            "Sensor overflow. Measurement discarded."
        )
        return None

    return struct.unpack("<hhh", buffer)


# ============================================================
# Sensor monitoring
# ============================================================

def monitor_sensor(sensor, args):
    """Read, convert and display magnetometer measurements."""

    sensitivity = get_sensor_sensitivity(sensor)

    while True:

        raw_data = read_raw_data(
            sensor,
            args.timeout
        )

        if raw_data is None:
            time.sleep(args.interval)
            continue

        raw_x, raw_y, raw_z = raw_data

        try:
            x = raw_to_microtesla(raw_x, sensitivity)
            y = raw_to_microtesla(raw_y, sensitivity)
            z = raw_to_microtesla(raw_z, sensitivity)

            total = calculate_field_strength(x, y, z)

            heading = calculate_heading(
                x,
                y,
                args.declination,
                args.offset
            )

        except (ValueError, TypeError) as error:
            LOGGER.warning(
                "Invalid measurement: %s",
                error
            )
            time.sleep(args.interval)
            continue

        LOGGER.debug(
            "Raw sensor data: X=%d Y=%d Z=%d",
            raw_x,
            raw_y,
            raw_z
        )

        print(
            f"Bx={x:8.2f} µT  "
            f"By={y:8.2f} µT  "
            f"Bz={z:8.2f} µT  "
            f"Btotal={total:7.2f} µT  "
            f"Heading={heading:6.2f}°",
            flush=True
        )

        time.sleep(args.interval)


# ============================================================
# Main application
# ============================================================

def main():
    """Initialize the sensor and manage its lifecycle."""

    args = parse_arguments()

    import board
    import busio
    from adafruit_qmc5883p import QMC5883P


    logging.basicConfig(
        level=logging.DEBUG if args.debug else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    print("QMC5883P Magnetometer")
    print("-" * 48)
    print(f"I2C address : 0x{args.address:02X}")
    print(f"Declination : {args.declination:+.2f}°")
    print(f"Offset      : {args.offset:+.2f}°")
    print(f"Interval    : {args.interval:.3f} s")
    print(f"Timeout     : {args.timeout:.3f} s")
    print("Field units : Microtesla (µT)")
    print("Press Ctrl+C to exit.")
    print("-" * 48, flush=True)

    try:
        while True:
            i2c = None

            try:
                LOGGER.info("Initializing I2C interface.")

                i2c = busio.I2C(board.SCL, board.SDA)

                sensor = QMC5883P(
                    i2c,
                    address=args.address
                )

                LOGGER.info("QMC5883P sensor ready.")

                monitor_sensor(sensor, args)

            except (OSError, RuntimeError, ValueError) as error:
                LOGGER.error(
                    "Sensor or I2C error: %s",
                    error
                )

            finally:
                if i2c is not None:
                    try:
                        i2c.deinit()
                    except Exception as error:
                        LOGGER.debug(
                            "I2C cleanup error: %s",
                            error
                        )

            LOGGER.info(
                "Retrying in %.1f seconds.",
                RETRY_INTERVAL
            )

            time.sleep(RETRY_INTERVAL)

    except KeyboardInterrupt:
        LOGGER.info("Program stopped by user.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
