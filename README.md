# WiTscale S200/S220 Bluetooth Body Scale Integration

Home Assistant custom integration for WiTscale S200 and S220 Bluetooth body scales.

[![GitHub Release](https://img.shields.io/github/release/ivoh95/witscale-homeassistant.svg?style=flat-square)](https://github.com/ivoh95/witscale-homeassistant/releases)
[![License](https://img.shields.io/github/license/ivoh95/witscale-homeassistant.svg?style=flat-square)](LICENSE)

## Features

- **Automatic Discovery**: Scales are automatically discovered via Bluetooth
- **Real-time Weight Monitoring**: Two sensor modes available
  - **Weight Sensor**: Shows the last stable reading (when scale finishes measuring)
  - **Realtime Weight Sensor**: Shows continuous updates (disabled by default)
- **Multiple Unit Support**: 
  - Kilograms (kg)
  - Pounds (lb)
  - Stone (st) - British imperial units
- **RSSI Signal Strength**: Monitor Bluetooth signal quality

## Supported Models

- **WiTscale S200**: Fully tested and supported
- **WiTscale S220**: Expected to work but not tested (uses same Bluetooth protocol)

**Note**: Body composition measurements (body fat %, muscle mass, bone mass, etc.) are not currently implemented. Only weight measurements are supported.

## Requirements

- Home Assistant with Bluetooth support
- WiTscale S200/S220 body scale

## Installation

### Manual Installation

1. Copy the `bluetooth_body_scale` folder to your Home Assistant `custom_components` directory:
   ```
   <config>/custom_components/bluetooth_body_scale/
   ```

2. Restart Home Assistant

3. Go to Settings → Devices & Services → Add Integration
4. Search for "WiTscale S200/S220"
5. Select your scale from the discovered devices

## Weight Unit Conversion

The integration automatically handles unit conversions:

## Limitations

- **Body Composition Data**: Fat percentage, muscle mass, bone mass, water percentage, and BMI are not implemented
- **S220 Model**: Not tested, but should work as it uses the same Bluetooth protocol

## License

This integration is provided as-is for personal use with WiTscale scales.
