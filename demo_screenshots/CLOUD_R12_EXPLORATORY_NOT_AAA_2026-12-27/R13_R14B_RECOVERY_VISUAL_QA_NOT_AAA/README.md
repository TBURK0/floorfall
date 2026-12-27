# R13/R14B recovery visual QA — NOT AAA

Partial read-only visual verification after cloud recovery: 3 of 4 views completed. All are newly rendered actual 1920×1080 RGB PNGs, not restored original PNG byte streams. Independent full PNG decode and CRC passed for each. The matched camera receipts are adjacent.

- **STREET_EYE**: 2,522,459 bytes, CRC 324; new PNG SHA-256 `6a95d3d2d0daa1ebe8a62d293c8a5a76a9329c32f9112c35f30efb9719ae77fb`; decoded RGB pixel SHA-256 `7da959c82ae2437cabfc61f1e72a1497cbca936f765a6c47c30fddfdf7d88abb`. Recovery comparison confirmed decoded pixels match the previously verified original STREET_EYE.
- **CANYON_STREET**: 2,184,658 bytes, CRC 283; new PNG SHA-256 `eed6b018171eb545c537193f7e9e0b74dd37b537d60eb5ed2f83c91e422adf89`; decoded RGB pixel SHA-256 `6c0db062cb2f1d78792d85c099c7e2cca201f08d1b16c1922f8dc54041c4d01d`. Decoded pixels differ from the prior original CANYON_STREET. Do not represent this as pixel-identical restoration.
- **ROAD_DETAIL**: 2,668,692 bytes, CRC 342; new PNG SHA-256 `e0e5d870f98a1952832989b12170a7c80aa87c284e4b1d2f3112c8840b52738f`; decoded RGB pixel SHA-256 `618abd87194bd3b09ff6fafd69f69e63ef04bc74c8bdc26773ca87782d63fac5`. Recovery comparison confirmed decoded pixels match the previously verified original ROAD_DETAIL.

The remaining fourth view and final recovery receipt are pending. No full historical verification, final art score, AAA or Roblox/native admission is claimed.
