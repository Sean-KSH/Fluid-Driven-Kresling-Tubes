# CEE 345 Final Project: Fluid-Driven Kresling Tubes

A proof-of-concept Kresling tube for deployable radiators in space. We cut and scored a four-stage Kresling pattern from cellulose acetate, glued it into a tube, sealed it with epoxy, and deployed it with coolant from a PWM-controlled pump. The idea is that the same fluid that unfolds the radiator would also carry heat to it, so one pump handles both deployment and cooling.

Sean Kim, Mark Nyevgen, and Joshua Song. CEE345/CEE545 Origami Engineering, Professor G. H. Paulino, Princeton University, Fall 2026.

**[Read the final report (PDF)](docs/CEE345_Final_Report.pdf)**

![Actuation stills](drawings/png/F-4_actuation_stills.png)

## What's here

| Folder | Contents |
|---|---|
| [`docs/`](docs) | The final report (LaTeX source, PDF, and its figures), plus the original proposal and bill of materials, which both predate the current design |
| [`vpp_pump_test/`](vpp_pump_test) | Arduino sketch for PWM control, tach readback, and temperature logging, the laptop logger, the pump curve analysis, and Mac double-click launchers |
| [`vpp_pump_test/logs/`](vpp_pump_test/logs) | Measured pump data from two duty sweeps and one manual test, with plots, fits, and summaries |
| [`fabrication/`](fabrication) | The Silhouette cut file for the Kresling tube, the end cap CAD, and scripts for the rigid-panel geometry |
| [`drawings/`](drawings) | Drawing set (PDF and PNG) with editable KiCad and draw.io sources, including the report's cut pattern, circuit schematic, and actuation stills |

## Results

The sealed tube extended from about 60 mm to about 100 mm under pump flow, compared with a rigid-panel estimate of about 117 mm. The stages snapped open one at a time, as expected from the four distinct energy barriers in our MERLIN simulation. Cells 1 and 4 (the two ends) usually opened first, followed by cell 2, while cell 3 never deployed. Since all four cells share the same geometry, we attribute this order to differences in how much epoxy each cell needed. Short pressure spikes, made by switching the pump between full speed and 0% duty, deployed one cell at a time, and deployed cells stayed open afterward because each stage is bistable.

The epoxy was the only sealant we tried that both sealed the tube and let it deploy. Extra superglue bound neighboring faces together, silicone sealant kept the tube from folding, and a softer silicone peeled off the creases. The epoxy still leaked at the corners of the most-folded creases and near the end caps.

The full comparison with the MERLIN, CFD, and rigid-panel models is in the report's Discussion.

## Hardware

| Tag | Part | Connection |
|---|---|---|
| U1 | Arduino Mega 2560 | USB to the laptop for power and logging |
| P-1 | Alphacool VPP Apex pump, 12 V, 4-pin PWM + tach | Power from the 12 V adapter through its SATA plug |
| R1 | 1k | Pump PWM wire to D11 |
| R2 | 1k | Pump tach wire to D3 |
| R3 | 10k | D3 to 5V (tach pull-up) |
| J1 | 12 V isolated wall adapter | Negative terminal tied to Arduino GND |
| RT1 | 10k NTC temperature sensor on the pump outlet | A0 to GND, with a 10k fixed resistor (R4) from 5V to A0 |

R1 and R2 limit the current to a few mA if the PWM and tach wires are swapped. Nothing from the 12 V side connects to the Arduino's 5V pin. The full schematic is sheet E-1 in [`drawings/Kresling_Actuation_Drawing_Set_RevB.pdf`](drawings/Kresling_Actuation_Drawing_Set_RevB.pdf).

The fluid loop runs from the reservoir through the pump and 3/8 in ID tubing to the Kresling tube, then back to the reservoir. The tube is plumbed flow-through, with barbed fittings in 3D-printed PLA end caps at both ends. The working fluid is EK-CryoFuel premixed PC coolant with a water-based dye, so the flow and any leaks are easy to see.

## Running it

1. Install the Python packages with `pip install -r requirements.txt`.
2. Open `vpp_pump_test/vpp_pump_test.ino` in the Arduino IDE. Select **Arduino Mega or Mega 2560** and the usbmodem port, then upload.
3. Close the Serial Monitor, then either run `python vpp_pump_test/pump_logger.py` and type a duty (`50`), `sweep 5`, `stop`, or `q`, or run a full sweep with `python vpp_pump_test/pump_logger.py --sweep 5`. On a Mac, you can double-click `Run Duty Sweep.command` instead.

A sweep steps the duty from 0 to 100% in 10% steps, holding each for 5 s. It saves `logs/pump_curve_duty_rpm_<date>_<time>.csv` and makes the plot, fit, and summary automatically. To compare every sweep in `logs/`, run `python vpp_pump_test/pump_curve.py --compare`.

The sketch drives D11 at 25 kHz with Timer1, counts tach pulses on D3 (interrupt INT5) at 2 pulses per revolution, and logs the fluid temperature from the thermistor on A0.

## Pump characterization (2026-12-03)

| | Sweep 18:23 | Sweep 18:35 |
|---|---|---|
| Speed at 0% duty | 2209 RPM | 2209 RPM |
| Linear range, 10 to 70% | RPM = 23.2 x duty + 2265 | RPM = 23.2 x duty + 2272 |
| Top speed, 80% and up | 3985 RPM | 3981 RPM |

The two sweeps agree within 7 RPM at every step. For a target speed in the linear range, use duty = (RPM - 2265) / 23.2.

The pump never stops on PWM alone and idles at about 2200 RPM at 0% duty, which limited how low we could set the pressure. Its speed also flattens above 80% duty, below the 4500 RPM rating. Finally, the pump runs at full speed for about 2 s whenever the Arduino resets, because nothing drives the PWM wire during the reset. The logger lets the pump settle before a sweep, and the analysis ignores readings that are still changing.

## Kresling tube

The tube has four hexagonal stages with alternating handedness (A, B, A, B), so the end caps do not rotate relative to each other as it deploys. The panel sides are 25.4, 33.6, and 48.1 mm. The pattern was cut and scored on the Silhouette Cameo 4 from the course labs, then folded, glued, and sealed by hand. Using the rigid-panel design equations from the Kresling labs, each stage deploys to about 29.3 mm and twists about 44° between its two states. See [`fabrication/`](fabrication) for the pattern and geometry.

## Future work

- **Calibration curve and feedback control.** Add an inlet pressure sensor and a time-of-flight distance sensor, measure a pressure and length calibration curve for each tube, and use it with a PID controller to deploy the tube to a chosen number of open stages.
- **Contracting the tube.** Add a fluidic multiplexer, a set of Arduino-controlled valves that routes the main pump through a bypass back to the reservoir while a small vacuum pump draws fluid out of the tube and pulls the stages closed.
- **Leak prevention.** Compare different ways of applying epoxy on fresh tubes, tune the score depth of each crease, and seal the end caps with gaskets instead of glue.
- **Thermal tests.** Measure how much heat the tube rejects folded and deployed, using the temperature sensor already on the board and thermistors across the panels.
