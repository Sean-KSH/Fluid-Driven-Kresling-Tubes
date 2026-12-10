# CEE 345 Final Project: Kresling Actuation

A proof-of-concept Kresling tower, cut from acetate sheet and sealed into a tube, that is deployed by coolant from a PWM-controlled pump. The goal is a deployable radiator where the same fluid both unfolds the structure and carries heat. An Arduino Mega 2560 sets the pump speed over the pump's 4-pin PWM wire and reads the speed back from its tach wire, so each PWM duty setting can be mapped to a pump speed. The working fluid is CryoFuel coolant; early tests use water with food coloring so flow and leaks are easy to see.

Team: Mark, Sean, Josh. Princeton University, Fall 2026.

![Pump curve](drawings/png/T-1_pump_curve.png)

## What's here

| Folder | Contents |
|---|---|
| [`vpp_pump_test/`](vpp_pump_test) | Arduino sketch for PWM control and tach readback, the laptop logger, the pump curve analysis, and Mac double-click launchers |
| [`vpp_pump_test/logs/`](vpp_pump_test/logs) | Measured data: two duty sweeps and one manual test, with plots, fits, and summaries |
| [`fabrication/`](fabrication) | The cut file for the four-stage Kresling tower and a script that computes its folded geometry |
| [`drawings/`](drawings) | Drawing set (PDF and PNG), with editable KiCad and draw.io sources, plus the report figures (E-1 circuit, H-1 fluid loop, T-1 pump curve, F-1 cut pattern, F-3 energy model) |
| [`docs/`](docs) | Final report (LaTeX source and PDF), plus the original proposal and bill of materials (both predate the current design) |

## Hardware

| Tag | Part | Connection |
|---|---|---|
| U1 | Arduino Mega 2560 | USB to the laptop for power and logging |
| P-1 | Alphacool VPP Apex pump, 12 V, 4-pin PWM + tach | Power from the 12 V adapter through its SATA plug |
| R1 | 1k | Pump PWM wire to D11 |
| R2 | 1k | Pump tach wire to D3 |
| R3 | 10k | D3 to 5V (tach pull-up) |
| J1 | 12 V isolated wall adapter | Negative terminal tied to Arduino GND |
| RT1 | 10k NTC temperature sensor on the pump | A0 to GND, with a 10k fixed resistor (R4) from 5V to A0 |

R1 and R2 limit the current to a few mA if the PWM and tach wires are swapped. Nothing from the 12 V side connects to the Arduino's 5V pin. The full schematic is sheet E-1 in [`drawings/Kresling_Actuation_Drawing_Set_RevB.pdf`](drawings/Kresling_Actuation_Drawing_Set_RevB.pdf).

## Running it

1. Install the Python packages: `pip install -r requirements.txt`
2. Open `vpp_pump_test/vpp_pump_test.ino` in the Arduino IDE. Select **Arduino Mega or Mega 2560** and the usbmodem port, then upload.
3. Close the Serial Monitor, then either:
   - run `python vpp_pump_test/pump_logger.py` and type a duty (`50`), `sweep 5`, `stop`, or `q`; or
   - run a full sweep with `python vpp_pump_test/pump_logger.py --sweep 5` (on a Mac, double-click `Run Duty Sweep.command`).

A sweep steps the duty from 0 to 100% in 10% steps, holding each for 5 s. It saves `logs/pump_curve_duty_rpm_<date>_<time>.csv` and makes the plot, fit, and summary automatically. To compare every sweep in `logs/`, run `python vpp_pump_test/pump_curve.py --compare`.

The sketch drives D11 at 25 kHz with Timer1 and counts tach pulses on D3 (interrupt INT5), at 2 pulses per revolution.

## Results so far (2026-12-03)

| | Sweep 18:23 | Sweep 18:35 |
|---|---|---|
| Speed at 0% duty | 2209 RPM | 2209 RPM |
| Linear range, 10 to 70% | RPM = 23.2 x duty + 2265 | RPM = 23.2 x duty + 2272 |
| Top speed, 80% and up | 3985 RPM | 3981 RPM |

The two sweeps agree within 7 RPM at every step. For a target speed in the linear range, use duty = (RPM - 2265) / 23.2.

- **The pump never stops on PWM alone.** It idles at about 2200 RPM at 0% duty.
- **It tops out below its 4500 RPM rating.** Speed flattens above 80% duty. Adapter voltage sag under load is one possible cause; that hasn't been checked yet.
- **It runs at full speed for about 2 s whenever the Arduino resets,** because nothing drives the PWM wire during the reset. The logger lets the pump settle before a sweep, and the analysis ignores readings that are still changing.

These sweeps are the initial setup check and were run with water.

## Kresling tower

Four hexagonal stages with alternating handedness, cut from acetate sheet on the Silhouette cutter we used in the course labs (a laser-cut version is planned). With rigid panels each stage deploys to about 29.4 mm and folds flat, twisting 45.4° between the two states. See [`fabrication/`](fabrication) for the pattern and geometry.

## Open items

- Actuation tests on the sealed tower: lowest duty that moves it, repeatability, and leaks.
- How the tower is plumbed (flow through or dead-ended).
- Pressure and flow measurement, to turn the duty-to-RPM curve into pressure.
- Heat exchange design and thermal tests.
