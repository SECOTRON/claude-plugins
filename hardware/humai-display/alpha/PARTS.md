# Humai Lean hybrid alpha: parts list (1 unit)

> **Confidential: for internal use only.** Do not share outside the Humai team.

Researched 15 December 2026. Prices change and several listings were cached:
check stock and price before ordering.

Price tags: **F** = found on a listing, **F$** = found in USD and converted at
$1 ≈ €0.86 (add VAT/import where the listing was ex-tax), **F£** = found in GBP
and converted at £1 ≈ €1.17, **EST** = estimate.

## Tablet

| Part                 | Product                                           | Where                                                                                                                               | €         | Qty   | Notes                                                                     |
| -------------------- | ------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | --------- | ----- | ------------------------------------------------------------------------- |
| Compute (bench)      | Radxa CM4 (RK3576) 4 GB/32 GB, Wi-Fi 6/BT 5.4     | Radxa AliExpress store                                                                                                              | ~73 F$    | 1     | No EU stockist found                                                      |
| Carrier (bench)      | Radxa CM4 IO Board                                | [radxa.com](https://radxa.com/products/io-board/cm4-io-board)                                                                       | ~27 F$    | 1     | Only carrier with documented DSI for this module; too big for the shell   |
| Compute (in shell)   | Radxa ROCK 4D 4 GB (RK3576)                       | [TinyTronics](https://www.tinytronics.nl/en/development-boards/single-board-computers/radxa-rock-4d-rk3576-4gb)                     | 52 F      | 1     | Same SoC, HDMI out. Remove the Ethernet/USB stacks to get under ~12 mm    |
| Display              | Waveshare 10.1DP-CAPLCD, 1280×800 IPS, HDMI       | [The Pi Hut](https://thepihut.com/products/10-1inch-capacitive-touch-display)                                                       | ~84 F£    | 1     | Touch over USB. Driver board adds 8–12 mm, fine in the 30 mm alpha        |
| Bluetooth card (opt) | Intel AX210NGW M.2 2230                           | [geizhals.de](https://geizhals.de/2473190)                                                                                          | 14 F      | 1     | Needs an E-key adapter on these boards; antennas ~€8 EST                  |
| Battery              | Overlander 2S 4500 mAh 21700 Li-ion (33 Wh)       | [Overlander](https://overlander.co.uk/4500mah-7-4v-2s-li-ion-battery.html)                                                          | ~32 F£    | 1     | Add a 2S BMS (~€3 EST) if the pack has none                               |
| Charger / power      | IP2368 100 W USB-C module + 2S→5 V 5 A buck       | [ShillehTek](https://shillehtek.com/products/ip2368-bidirectional-100w-fast-charging-module)                                        | ~15 F$ +8 | 1     | Reconfigure from 4S to 2S. Not a true power path: test run-while-charging |
| Zigbee + sensors MCU | Seeed XIAO ESP32-C6                               | [Kiwi Electronics](https://www.kiwi-electronics.com/en/seeed-studio-290)                                                            | 6.88 F    | 1     |                                                                           |
| Radar                | HLK-LD2450                                        | [OpenELAB](https://openelab.com/products/hilink-ld2450-motion-tracking-radar)                                                       | ~7.65 F$  | 1     |                                                                           |
| Light sensor         | Adafruit VEML7700                                 | Berrybase                                                                                                                           | 4.90 F    | 1     |                                                                           |
| Motion sensor        | Adafruit LSM6DSOX                                 | Berrybase                                                                                                                           | 11.90 F   | 1     |                                                                           |
| Speaker + amp        | 1 W micro speaker ~28 mm + Adafruit MAX98357A     | [The Pi Hut](https://thepihut.com/products/adafruit-i2s-3w-class-d-amplifier-breakout-max98357a)                                    | ~3 + 6.70 | 1     | Speaker EST                                                               |
| Microphones          | 2× I2S MEMS breakout (SPH0645/INMP441)            | —                                                                                                                                   | 14 EST    | 2     |                                                                           |
| Camera               | Waveshare OV5693 5 MP USB camera (B)              | [Waveshare](https://www.waveshare.com/product/raspberry-pi/cameras/usb-cameras.htm)                                                 | ~21.50 F$ | 1     |                                                                           |
| Edge light           | SK6812 RGBW strip 60/m, 1 m + PMMA + opal film    | [The Pi Hut](https://thepihut.com/products/flexible-rgbw-led-strip-neopixel-ws2812-sk6812-compatible-60-led-metre)                  | ~17 + 10  | 1     | Strip is 10–12 mm wide: needs the light ring layer                        |
| IR                   | 3× 940 nm LED + TSOP38238                         | Reichelt / Mouser                                                                                                                   | 4 EST     | 1 set |                                                                           |
| Loop touch           | SparkFun AT42QT1011 breakout                      | [SparkFun](https://www.sparkfun.com/sparkfun-capacitive-touch-breakout-at42qt1011.html)                                             | ~5.20 F$  | 1     | Expect tuning through knit                                                |
| Pogo connector       | Adafruit 5469 magnetic 8-pin pair, 2.2 mm pitch   | [Jameco](https://www.jameco.com/z/5469-Adafruit-Industries-Diy-Magnetic-Connector-Straight-8-Contact-Pins-2-2mm-Pitch_2524991.html) | ~11.30 F$ | 1     | Check the current rating per pin                                          |
| Buttons, plates      | Tact switches, rocker, slide switch, steel plates | —                                                                                                                                   | 14 EST    | 1 set |                                                                           |

## Dock

| Part                     | Product                                                                       | Where                                                                                                                | €         | Qty   | Notes                                                                                  |
| ------------------------ | ----------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- | --------- | ----- | -------------------------------------------------------------------------------------- |
| Mic array                | Seeed ReSpeaker XVF3800 USB 4-Mic                                             | Seeed (~$49.99)                                                                                                      | ~55 F$    | 1     | 99 mm round                                                                            |
| USB hub + sound card     | FE1.1s 4-port USB 2.0 hub module + PCM2902 USB sound card with stereo line in | AliExpress                                                                                                           | ~11 EST   | 1     | Replaces the Louder-ESP32-mini: it has no line input (see WIRING.md section 0)         |
| Drivers                  | Dayton CE40P-8                                                                | [Soundimports](https://www.soundimports.eu/en/dayton-audio-ce40p-8.html)                                             | 8.25 F    | 2     | 2 W RMS: limit gain in DSP                                                             |
| Passive radiator         | Dayton ND65-PR                                                                | [Soundimports](https://www.soundimports.eu/en/nd65-pr.html)                                                          | 24.95 F   | 1     |                                                                                        |
| Zigbee MCU               | Seeed XIAO ESP32-C6                                                           | Kiwi Electronics                                                                                                     | 6.88 F    | 1     |                                                                                        |
| CO₂                      | Adafruit SCD-41                                                               | [The Pi Hut](https://thepihut.com/products/adafruit-scd-41-ndir-co2-temperature-and-humidity-sensor-stemma-qt-qwiic) | ~52.70 F£ | 1     |                                                                                        |
| VOC/NOx                  | Adafruit SGP41                                                                | Jameco                                                                                                               | ~22.30 F$ | 1     |                                                                                        |
| Temp/humidity            | Adafruit SHT45                                                                | Berrybase                                                                                                            | 13.75 F   | 1     |                                                                                        |
| Pressure                 | Adafruit BMP390                                                               | [Adafruit](https://www.adafruit.com/product/4816)                                                                    | ~9.40 F$  | 1     |                                                                                        |
| RGBW light               | SK6812 RGBW strip 1 m                                                         | The Pi Hut                                                                                                           | ~17 F£    | 1     |                                                                                        |
| Hall sensor              | Hall sensor breakout                                                          | —                                                                                                                    | 4 EST     | 1     |                                                                                        |
| Dock touch               | SparkFun AT42QT1011 breakout                                                  | SparkFun                                                                                                             | ~5.20 F$  | 1     | Touch area on the dock top                                                             |
| Coil magnets             | 4× N52 20×10×3, steel cups, 0.3 mm enamel wire                                | —                                                                                                                    | 22 EST    | 1 set | Wound by hand                                                                          |
| Coil driver + capacitors | 2 × AO3400A MOSFET, 2 × SS34 diode + 2 × 10 F 2.7 V supercaps with balancing  | DigiKey / Mouser                                                                                                     | ~12 EST   | 1     | MOSFETs replace the DRV8871, which needs ≥ 6.5 V; sized for a 2 A × 2 s release at 5 V |
| Ballast                  | Steel plate 150×40×6 mm, laser cut                                            | Local metal shop                                                                                                     | 15 EST    | 1     |                                                                                        |
| Feet, PD trigger         | Silicone feet, 15 V USB-C PD trigger board                                    | —                                                                                                                    | 8 EST     | 1     |                                                                                        |

## Bluetooth plug-in (bought by the customer in the Founders edition)

| Part        | Product                                             | Where                                                                                                                                                                                                                          | €       | Qty | Notes                                                                          |
| ----------- | --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------- | --- | ------------------------------------------------------------------------------ |
| Audio board | Olimex ESP32-ADF (ESP32-WROVER, 8 MB PSRAM, ES8388) | [TinyTronics](https://www.tinytronics.nl/en/development-boards/microcontroller-boards/with-wi-fi/olimex-esp32-adf-audio-development-board-including-2x3w-speakers) / [Olimex](https://olimex.com/Products/IoT/ESP32/ESP32-ADF) | 22–27 F | 1   | Bluetooth audio + BLE proxy at once needs custom ESP-IDF firmware. Test early. |

## Housings, mechanics, power

| Part                                                                                                                                  | €       | Notes                                                |
| ------------------------------------------------------------------------------------------------------------------------------------- | ------- | ---------------------------------------------------- |
| Tablet shell + bezel + light ring, MJF                                                                                                | ~65 EST | JLC3DP PA12, about $0.275/g                          |
| Dock shell + base, MJF                                                                                                                | ~85 EST |                                                      |
| Shipping + import VAT for prints                                                                                                      | ~25 EST |                                                      |
| Aluminium heat spreader, laser cut                                                                                                    | ~45 EST |                                                      |
| Knit fabric, conductive yarn, clips                                                                                                   | ~30 EST | Acoustically transparent fabric                      |
| Screws + M2.5 heat-set inserts kit                                                                                                    | ~20 EST |                                                      |
| Flat HDMI ribbon kit + 15 cm USB cable for touch                                                                                      | ~12 EST | A normal HDMI cable does not fit in the 30 mm tablet |
| Screws, inserts, VHB tape, silicone (see ASSEMBLY.md)                                                                                 | ~25 EST |                                                      |
| Power and signal small parts: 3 more bucks, 15 V PD trigger, fuses, 2 × 74AHCT1G125, SS54, USBLC6-2, AO3400A, resistors, XT30, JST-PH | ~35 EST | Full list per net in WIRING.md                       |
| 65 W USB-C PD charger                                                                                                                 | ~30 EST |                                                      |
| Cables: USB-C, JST, FFC, wire                                                                                                         | ~40 EST |                                                      |

## Totals

| Group                      | €           |
| -------------------------- | ----------- |
| Tablet                     | ≈ 460       |
| Dock                       | ≈ 331       |
| Bluetooth plug-in          | ≈ 27        |
| Housings and mechanics     | ≈ 270       |
| Power and cables           | ≈ 105       |
| **Total**                  | **≈ 1,193** |
| +15 % contingency          | ≈ 179       |
| **Total with contingency** | **≈ 1,372** |

## Known risks

1. No compact carrier is proven for the Radxa CM4. Bring it up on the Radxa IO
   Board; in the shell use the ROCK 4D (same RK3576) over HDMI.
2. A 1280×800 DSI panel with an RK3576 driver isn't sold off the shelf, so the
   alpha uses the HDMI Waveshare panel.
3. Bluetooth audio plus the BLE proxy on one classic ESP32 needs custom
   firmware, and proxy scanning slows while audio streams.
4. Capacitive sensing through knit will need tuning.
5. The IP2368 board is a power-bank chip: test running the board while
   charging, under load.
6. Adafruit publishes no current rating for the pogo connector; the alpha
   puts 3 A at 5 V through two pins. Bench-test it (WIRING.md section 9).
