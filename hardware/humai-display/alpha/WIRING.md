# Humai Lean hybrid alpha: wiring (v0.2)

> **Confidential: for internal use only.** Do not share outside the Humai team.

This document matches `PARTS.md`, `ASSEMBLY.md` and `cad/humai_alpha.py`
v0.2. Pin names come from the vendors' published pin maps (December 2026).
Anything still unproven is listed in section 9; test those items on the bench
before anything goes into a housing.

## 0. What changed while working out the wiring

Working through the real pin maps showed two problems in the earlier plan:

1. **The dock amplifier had no usable input.** The Louder-ESP32-mini takes
   only digital I2S, and its firmware runs the TAS5805M bridged in mono. It
   has no line input, so neither the tablet nor the Bluetooth plug-in could
   feed it as drawn. New audio path: **all dock audio goes through the
   ReSpeaker XVF3800**. The tablet plays to the XVF3800 over USB, and the
   XVF3800's own LM48511 amplifier drives the two 40 mm drivers. Bluetooth
   audio from the plug-in goes into a small USB sound card. The tablet mixes
   it and sends it back out through the XVF3800. This also gives the echo
   canceller a reference for _everything_ the dock plays, Bluetooth music
   included, so the wake word keeps working while music plays. The Louder
   board is dropped. EQ and limiting for the small drivers move to PipeWire
   on the ROCK 4D.
2. **The coil driver needed 6.5 V or more.** The DRV8871 needs at least
   6.5 V, but the supercaps give 5 V. A bucking coil only needs one polarity
   (it cancels the magnet, it never has to boost it), so two logic-level
   MOSFETs replace the H-bridge.

Bonus: Bluetooth audio now only works while the tablet is docked, because
the tablet does the mixing. That is exactly the behaviour you asked for.

## 1. Block diagram

```mermaid
flowchart LR
  subgraph TABLET
    BAT[2S 21700 pack] --- FUSE1[Fuse 7.5 A] --- IP[IP2368 charger]
    USBC[Side USB-C] --> IP
    FUSE1 --> BA[Buck A 5 V 5 A]
    FUSE1 --> BB[Buck B 5 V 3 A]
    BA --> ROCK[ROCK 4D]
    BA --> LCD[Display driver]
    BA --> C6T[XIAO C6 tablet]
    BA --> RAD[LD2450 radar]
    BB --> EDGE[RGBW edge strip]
    BB --> IR[IR LEDs]
    BB --> AMP[MAX98357A]
    ROCK -- HDMI ribbon --> LCD
    LCD -- touch USB --> ROCK
    CAM[USB camera] --> ROCK
    ROCK -- I2S --> AMP --> SPK[Tablet speaker]
    MICS[2x I2S mics] -- I2S --> ROCK
    C6T --- RAD
    C6T --- EDGE
    C6T --- IR
    QT1[Loop touch] --> C6T
  end
  subgraph POGO[Pogo 8 pins]
    P[5V 5V GND D- D+ GND LOOP MUTE]
  end
  subgraph DOCK
    PD[USB-C PD 15 V trigger] --> BT[Buck T 5 V 5 A] --> P
    PD --> BD[Buck D 5 V 3 A]
    HUB[USB hub] --> XVF[XVF3800 mic array]
    HUB --> SND[PCM2902 sound card]
    XVF -- JST speaker out --> DRV[2x 40 mm drivers]
    PLUG[Olimex ESP32-ADF plug-in] -- line out --> SND
    C6D[XIAO C6 dock] --> COIL[4 coil magnets]
    CAP[Supercaps 2x10 F] --> COIL
    C6D --- BASE[RGBW base strip]
    C6D --- AIR[SCD41 SGP41 SHT45 BMP390]
    HALL[Hall sensor] --> C6D
    QT2[Dock touch] --> C6D
    C6D -- enable --> PLUG
  end
  ROCK -- USB --> P -- USB --> HUB
  QT1 -- LOOP --> P -- LOOP --> C6D
```

## 2. Pogo connector (Adafruit 5469, 8 pins, 2.2 mm)

The magnets only mate one way round, so the pin order below is fixed. Pin 1
is at the left when you look at the tablet back in its docked position. The
ground pins sit either side of the USB pair.

| Pin | Signal | Tablet side                                     | Dock side                                  |
| --- | ------ | ----------------------------------------------- | ------------------------------------------ |
| 1   | VBUS   | Schottky SS54 → IP2368 VBUS; divider → C6 D10   | Buck T 5 V                                 |
| 2   | VBUS   | (same as 1)                                     | (same as 1)                                |
| 3   | GND    | GND                                             | GND                                        |
| 4   | USB D− | ROCK 4D USB (port 3 pads), via USBLC6-2 TVS     | USB hub upstream D−                        |
| 5   | USB D+ | (same as 4)                                     | USB hub upstream D+                        |
| 6   | GND    | GND                                             | GND                                        |
| 7   | LOOP   | AT42QT1011 #1 OUT via 1 kΩ (high = loop held)   | 100 kΩ pull-down → dock C6 D1              |
| 8   | MUTE   | Mute slide, pole B (low = muted), 10 kΩ pull-up | 100 kΩ pull-up to 3.3 V → dock C6 GPIO4 \* |

\* GPIO4 is a pad on the back of the XIAO (MTMS), see section 6.

Power over the pogo is **5 V only**, with up to 1.5 A per VBUS pin. Adafruit
publishes no current rating for this connector, so measure it before
trusting it (section 9). 5 V is the one voltage the IP2368 always accepts
without PD negotiation.

## 3. Tablet power

| From                 | To                                    | Wire     | Notes                                                    |
| -------------------- | ------------------------------------- | -------- | -------------------------------------------------------- |
| Battery +            | Fuse 7.5 A (mini blade or PTC)        | 0.75 mm² | Fuse as close to the pack as possible                    |
| Fuse                 | IP2368 BAT+, Buck A in, Buck B in     | 0.5 mm²  | XT30 between pack and harness so it unplugs at the hatch |
| Battery −            | IP2368 BAT−, buck GND                 | 0.75 mm² | Single star ground at the IP2368                         |
| Battery +            | 330 kΩ / 100 kΩ divider → C6 D0       | thin     | 8.4 V → 1.95 V for the ADC                               |
| Side USB-C           | IP2368 module USB-C                   | —        | The module's own receptacle; charging only               |
| Pogo VBUS            | SS54 Schottky → IP2368 VBUS           | 0.5 mm²  | Diode stops a side charger feeding the dock              |
| Buck A 5 V           | ROCK 4D 40-pin pins 2 and 4           | 0.5 mm²  | Or the USB-C power pads, see section 9                   |
| Buck A 5 V           | Display driver 5 V (touch cable VBUS) | 0.5 mm²  | Touch cable: data to ROCK, VBUS from Buck A              |
| Buck A 5 V           | LD2450 5 V, C6 5 V pin                | thin     |                                                          |
| Buck B 5 V           | Edge strip (+1000 µF at the strip)    | 0.5 mm²  | Firmware caps the strip at 1.5 A                         |
| Buck B 5 V           | MAX98357A VIN, IR LED string          | thin     |                                                          |
| C6 3V3 pin           | VEML7700, LSM6DSOX, AT42QT1011, TSOP  | thin     | About 30 mA total                                        |
| ROCK 4D 3V3 (pin 17) | Mute slide pole A → both mic VDD      | thin     | Muted = mics have no power, a hardware cut               |

Power budget: Buck A peaks at about 4.5 A (ROCK 4D up to 3 A under load,
display 0.9 A, radar and C6 0.3 A). Buck B peaks at about 2.5 A with the
strip capped. The IP2368 has to be reconfigured from 4S to 2S with its
cell-count resistor. Also check that its C-port **discharge output** is off,
or the tablet will try to power whatever is plugged into the side port.

## 4. ROCK 4D (40-pin header and USB pads)

Pin functions are from Radxa's ROCK 4D GPIO page. The audio uses SAI3 (mux
M1), which needs a device-tree overlay (section 9).

| Pin | Function       | Connects to                                                    |
| --- | -------------- | -------------------------------------------------------------- |
| 2   | 5 V            | Buck A 5 V                                                     |
| 4   | 5 V            | Buck A 5 V                                                     |
| 6   | GND            | GND                                                            |
| 8   | UART0 TX debug | 3-pin service header (TX, RX, GND), 1500000 baud               |
| 10  | UART0 RX debug | Service header                                                 |
| 13  | GPIO2_C0       | Volume up (to 3.3 V via 1 kΩ when pressed; internal pull-down) |
| 22  | GPIO2_D7       | Volume down (same)                                             |
| 16  | GPIO2_B6       | MUTE net (low = muted)                                         |
| 18  | GPIO2_B7       | Power button as `gpio-keys` KEY_POWER (sleep/wake)             |
| 17  | 3.3 V          | Mute slide pole A → mic VDD                                    |
| 19  | SAI3_LRCK_M1   | MAX98357A LRC, both mics WS                                    |
| 23  | SAI3_SCLK_M1   | MAX98357A BCLK, both mics SCK                                  |
| 21  | SAI3_SDO_M1    | MAX98357A DIN                                                  |
| 24  | SAI3_SDI_M1    | Both mics SD (shared line)                                     |
| 9   | GND            | MAX98357A GND, mic GND                                         |

After the USB/Ethernet stacks come off, solder short twisted pairs to the
free pads:

| USB port pads  | Device                                          |
| -------------- | ----------------------------------------------- |
| USB 2.0 port 1 | Waveshare touch (D+, D−, GND; VBUS from Buck A) |
| USB 2.0 port 2 | OV5693 USB camera (D+, D−, GND, 5 V)            |
| USB 3.0 port   | Pogo pins 4/5 (only the USB 2 pair D+/D−)       |
| HDMI           | Flat HDMI ribbon → display driver board         |

Audio details:

- **Mics (2 × INMP441):** mic L has L/R tied to GND, mic R has L/R tied to
  VDD. Both share SCK, WS and SD. Run the bus at 48 kHz, 32-bit slots (the
  INMP441 supports up to 50 kHz).
- **MAX98357A:** GAIN through 100 kΩ to VIN gives 3 dB, the lowest
  setting. The micro speaker is rated 1 W, so also set a software limit.
  SD_MODE stays as fitted on the breakout ((L+R)/2 mono).
- **Docked:** when the XVF3800 shows up over USB, PipeWire makes it the
  default sink and source; the MAX98357A and the tablet mics go idle.
  The PCM2902 capture is looped into the same sink.

## 5. XIAO ESP32-C6, tablet

D-pin to GPIO mapping from Seeed's pin map. GPIO3 and GPIO14 are the RF
switch (leave them on the internal antenna); GPIO9 is the boot pin.

| XIAO | GPIO | Function                                          | Notes                                                |
| ---- | ---- | ------------------------------------------------- | ---------------------------------------------------- |
| D0   | 0    | ADC: battery voltage (divider)                    |                                                      |
| D1   | 1    | MUTE net in                                       | 10 kΩ pull-up to 3.3 V on the tablet                 |
| D2   | 2    | LOOP in (AT42QT1011 #1 OUT)                       | Same line goes to pogo 7 via 1 kΩ                    |
| D3   | 21   | Edge strip data → 74AHCT1G125 (5 V) → 330 Ω       | SK6812 needs ≥ 3.5 V high at 5 V                     |
| D4   | 22   | I2C SDA: VEML7700 (0x10), LSM6DSOX (0x6A)         | 4.7 kΩ pull-ups (on the breakouts)                   |
| D5   | 23   | I2C SCL                                           |                                                      |
| D6   | 16   | UART TX → LD2450 RX                               | 256000 baud; boot log goes to the radar, harmless    |
| D7   | 17   | UART RX ← LD2450 TX                               |                                                      |
| D8   | 19   | IR TX (RMT) → 100 Ω → AO3400A gate, 100 kΩ to GND | 3 × 940 nm in series + 10 Ω from 5 V, ~100 mA pulses |
| D9   | 20   | IR RX (RMT) ← TSOP38238 OUT                       | TSOP on 3.3 V, 100 Ω + 4.7 µF on its supply          |
| D10  | 18   | DOCKED in ← pogo VBUS via 10 kΩ / 20 kΩ           | 5 V → 3.3 V                                          |

Loop electrode: the conductive yarn in the knit loop runs to a short wire at
the loop clip, then to the AT42QT1011 SNSK input. Keep that wire under
50 mm and away from the LED strip.

## 6. XIAO ESP32-C6, dock

| XIAO     | GPIO | Function                                                 | Notes                                                        |
| -------- | ---- | -------------------------------------------------------- | ------------------------------------------------------------ |
| D0       | 0    | ADC: supercap voltage, 100 kΩ / 100 kΩ divider           | 5 V → 2.5 V                                                  |
| D1       | 1    | LOOP in (pogo 7)                                         | 100 kΩ pull-down: undocked reads "not held"                  |
| D2       | 2    | Spare                                                    |                                                              |
| D3       | 21   | Base strip data → 74AHCT1G125 → 330 Ω                    | About 12 LEDs, capped at 0.6 A                               |
| D4       | 22   | I2C SDA: SCD41 0x62, SGP41 0x59, SHT45 0x44, BMP390 0x77 | STEMMA QT chain inside the sensor chamber                    |
| D5       | 23   | I2C SCL                                                  |                                                              |
| D6       | 16   | PLUGIN_EN out → plug-in GPIO                             | Boot log toggles it briefly; plug-in ignores pulses < 100 ms |
| D7       | 17   | Hall sensor in (DRV5032, open drain)                     | 10 kΩ pull-up                                                |
| D8       | 19   | Coil pair L: AO3400A gate                                | 100 Ω series, 100 kΩ pull-down                               |
| D9       | 20   | Coil pair R: AO3400A gate                                | Same                                                         |
| D10      | 18   | Dock touch in (AT42QT1011 #2 OUT)                        | Electrode: copper tape under the knit top                    |
| pad MTMS | 4    | MUTE in (pogo 8)                                         | 100 kΩ pull-up: undocked reads "not muted"                   |
| pad MTDO | 7    | Status LED → 330 Ω → GND                                 | Optional; the XVF3800 LED ring also shows state              |

The coil gates deliberately avoid D6/D7: those pins carry the UART0 boot log
and would pulse the magnets every time the dock restarts. GPIO4 is a
strapping pin, but it is only read at reset, and the 100 kΩ pull-up gives
the default level.

### Coil magnets

```text
5 V ──10 Ω 3 W──┬── supercap + (2 × 10 F 2.7 V in series, balancing resistors 2 × 1 kΩ)
                │
                ├── coil 1 ─┬─ coil 2 ─┐  (pair L in parallel, SS34 flyback across the pair)
                │           └──────────┤
                │                  AO3400A drain, source → GND, gate ← C6 D8
                └── pair R: same, gate ← C6 D9
```

- Release rule in firmware: LOOP high **and** the tablet is docked (hall
  sensor) → both gates on for at most 2 s, then off until LOOP goes low.
  The tablet just rests on the table, so a misfire only loosens it; it
  cannot drop.
- Wind each coil to about 5 Ω, so 1 A per coil at 5 V and 2 A per pair. The
  AO3400A handles 5.7 A.
- **Polarity matters:** energise one coil and check the hold on a strike
  plate. If it holds _harder_, swap that coil's two leads.

## 7. Dock power and USB

| From                      | To                                                                         | Notes                                               |
| ------------------------- | -------------------------------------------------------------------------- | --------------------------------------------------- |
| Rear USB-C                | PD trigger board, set to **15 V**                                          | 15 V is mandatory on every PD charger above 27 W    |
| PD trigger 15 V           | Fuse 5 A → Buck T and Buck D inputs                                        |                                                     |
| Buck T 5 V 5 A            | Pogo pins 1/2                                                              | Only the tablet                                     |
| Buck D 5 V 3 A            | USB hub 5 V, C6 5 V pin, plug-in 5 V, base strip, supercap charge resistor |                                                     |
| USB hub upstream          | Pogo pins 4/5 (D−/D+) and GND                                              | FE1.1s 4-port module                                |
| Hub port 1                | ReSpeaker XVF3800 USB-C (short cable)                                      | Powers the XVF3800 too                              |
| Hub port 2                | PCM2902 USB sound card                                                     |                                                     |
| Hub port 3                | Spare: service and firmware flashing                                       |                                                     |
| Olimex ESP32-ADF line out | PCM2902 line in (L, R, GND)                                                | Short screened cable                                |
| XVF3800 JST speaker       | Driver L and driver R                                                      | Start in series (16 Ω); parallel (4 Ω) if too quiet |
| C6 3V3                    | Sensors, hall, AT42QT1011 #2                                               | SCD41 peaks at 175 mA: add 100 µF at the chamber    |

Driver wiring: in series the LM48511 cannot overdrive the 2 W drivers. In
parallel it can, so add a PipeWire limiter first. Each driver's polarity
must match (both + to the same side), otherwise the bass cancels.

## 8. Wire and connector conventions

- Power: red = 5 V, orange = battery/15 V, black = GND. Signals: any other
  colour, with a heat-shrink label at both ends.
- Connectors: XT30 for the battery, JST-PH 2.0 for boards that unplug
  (radar, strips, coils, sensors), soldered joints for everything else.
- Twist USB pairs and keep them under 100 mm on each side of the pogo.
- One star ground per housing: at the IP2368 in the tablet, at the PD
  trigger in the dock.

## 9. Still to prove on the bench (before it goes in the housing)

| #   | Item                                                    | How to test                                                                                                     |
| --- | ------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| 1   | Pogo current: 3 A through two pins                      | 3 A load for 30 min; voltage drop < 0.25 V and pins < 50 °C                                                     |
| 2   | USB 2.0 high speed through the pogo and hub             | `lsusb -t` shows 480M; no errors in `dmesg` while recording. Fallback: a full-speed-only hub                    |
| 3   | IP2368 charges from 5 V on VBUS without CC negotiation  | Lab supply on VBUS; watch the charge current                                                                    |
| 4   | IP2368 discharge output can be disabled                 | Plug a phone into the side port; it must not charge                                                             |
| 5   | ROCK 4D runs from 5 V on header pins 2/4 at full load   | stress-ng + NPU load; no brown-outs                                                                             |
| 6   | Device-tree overlay for SAI3 M1 (amp + mics)            | `aplay -l` / `arecord -l` list the card; record and play                                                        |
| 7   | XVF3800 uses its USB playback as the echo reference     | Play music, say the wake word; check detection                                                                  |
| 8   | ROCK 4D power button: on-board pads or `gpio-keys` only | Look for power-key pads on the board                                                                            |
| 9   | Coil hold and release force with the 2 s pulse          | Spring scale on the tablet loop                                                                                 |
| 10  | Mute of the dock mics                                   | The alpha mutes the XVF3800 in software (ROCK 4D sends the mute command); a hardware cut is for the product PCB |
| 11  | Olimex ESP32-ADF: a free GPIO for PLUGIN_EN             | Choose on the extension header when writing its firmware                                                        |
| 12  | USB hub + PCM2902 fit the 45 × 35 × 12 mm cradle        | Measure the bare boards (`AMP` in the CAD)                                                                      |

Sources: [Radxa ROCK 4D GPIO](https://docs.radxa.com/en/rock4/rock4d/hardware-use/pin-gpio),
[Seeed XIAO ESP32-C6](https://wiki.seeedstudio.com/xiao_esp32c6_getting_started/),
[Seeed ReSpeaker XVF3800](https://wiki.seeedstudio.com/respeaker_xvf3800_introduction/),
[Louder-ESP32-mini](https://www.tindie.com/products/sonocotta/louder-esp32-mini/),
[Adafruit 5469](https://www.adafruit.com/product/5469).
