# WiTscale S200/S220 Bluetooth Body Scale

Home Assistant integration for WiTscale S200 and S220 Bluetooth body scales.

## Features

✅ **Automatic Bluetooth Discovery** - No manual configuration needed  
✅ **Real-time Weight Monitoring** - See weight changes as they happen  
✅ **Multiple Unit Support** - kg, lb, and stone (st)  
✅ **RSSI Signal Monitoring** - Check Bluetooth connection quality  

## Sensors

- **Weight** - Final stable reading when measurement completes
- **Weight Realtime** - Continuous updates (disabled by default)
- **Unit** - Current scale unit setting (kg/lb/st)
- **RSSI** - Bluetooth signal strength

## Compatibility

- ✅ **WiTscale S200** - Fully tested
- ⚠️ **WiTscale S220** - Expected to work (same protocol, not tested)

## Limitations

**Note:** Body composition data (fat %, muscle mass, bone mass, water %, BMI) is not currently implemented. Only weight measurements are supported.

## Requirements

- Home Assistant 2024.11 or newer
- Bluetooth adapter (built-in or USB dongle)
- Or ESP32 running ESPHome Bluetooth Proxy

## Setup

1. Ensure Bluetooth is enabled in Home Assistant
2. Step on your scale to wake it up
3. Go to Settings → Devices & Services
4. Click "+ Add Integration"
5. Search for "WiTscale S200/S220"
6. Select your scale from discovered devices

## Support

For issues, questions, or feature requests, please visit the [GitHub repository](https://github.com/ivoh95/witscale-homeassistant).
