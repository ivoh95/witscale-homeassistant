"""Constants for the WiTscale S200/S220 integration."""

DOMAIN = "bluetooth_body_scale"

# Manufacturer ID for WiTscale S200/S220 (0xF3CE = 62414)
MANUFACTURER_ID = 62414

# Unit constants
UNIT_KG = "kg"
UNIT_LB = "lb"
UNIT_ST = "st"

UNIT_MAP = {
    0: UNIT_KG,
    1: UNIT_LB,
    2: UNIT_ST,
}
