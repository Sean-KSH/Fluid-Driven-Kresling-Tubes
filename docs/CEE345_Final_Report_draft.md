# CEE 345 Final Project Report

*Working draft exported from the team's report doc on December 8, 2026. The doc is the editable copy; this file is a snapshot.*

> **Draft notes (delete before submitting).** Text in \[brackets\] is a placeholder. *Italic lines* are guidance. The course asks for introduction, development, results, conclusion, and lessons learned, plus the social need and team roles. Report due **December 10**; poster and Trade Show **December 17**. The layout follows a PNAS research article, since our model paper is Rao et al. (2).

---

# &#91;Working title: Kresling Origami as a Building Block for Soft Fluidic Circuits\]

**Sean Kim**¹, **Mark Nyevgen**², **Joshua Song**¹

¹Department of Electrical and Computer Engineering, Princeton University. ²Department of Civil and Environmental Engineering, Princeton University.

Final project, CEE345/CEE545 Origami Engineering, Professor G. H. Paulino. December 10, 2026.

## Abstract

Multistable origami can store information in its fold state. Recent work showed that a stack of Kresling cells with different energy barriers can be driven through all 16 of its stable configurations by a single external magnet (2). We ask whether the same idea works with fluid instead of a magnetic field, so that a pump becomes the single external energy source and the Kresling cell becomes an element of a soft fluidic circuit. We describe a lumped circuit model in which tubing acts as a resistor and a Kresling cell acts as a nonlinear capacitor whose snap-through gives it memory, and we propose three circuit architectures built from it: a one-bit memory cell, a threshold-programmed array, and a cell-gated valve. As a first step we built the actuation platform. An Alphacool VPP Apex pump is driven by a 25 kHz PWM signal from an Arduino Mega, and its speed follows PWM duty in a straight line from 10 to 70% duty at 23.2 RPM per percent, with two sweeps agreeing within 7 RPM. We laser-cut a four-stage hexagonal Kresling tower from acetate, with adjacent stages of opposite handedness, and sealed it with rigid joints kept off the fold lines. From the flat pattern, each stage should deploy to about 29 mm and fold flat. \[Actuation result: the tower extended \_\_ mm at \_\_% duty and completed \_\_ cycles without a leak that stopped the test.\] Applications include deployable radiators for data centers in space, programmable fluidic switches, and soft robots controlled by fluidic circuits.

**Significance.** Soft robots usually need electronic valves for every actuator, which adds weight, wiring, and points of failure. Fluidic circuits move some of that control into the fluid network itself. Kresling origami cells are a natural fit because they can be multistable, they enclose a volume, and their switching pressure depends on geometry that can be designed. This report sets up a circuit framework for Kresling cells driven by one programmable pump and builds and characterizes the hardware for the first experiments.

**Keywords:** Kresling origami | fluidic actuation | soft fluidic circuits | multistability | deployable radiators

## 1. Introduction

The Kresling pattern folds a thin cylinder into a ring of triangular panels that contracts and twists along its axis (1). Depending on its geometry, a Kresling cell can be bistable, with a stable folded state and a stable deployed state separated by an energy barrier. That makes each cell a mechanical bit. Rao et al. stacked four Kresling cells, gave each one a different energy barrier, and placed a single magnet at one end. By designing the strength and direction of magnetic pulses together with those barriers, they drove the stack through all 16 of its stable configurations and could reset it to a known state (2). This builds on earlier work that used magnetic fields to actuate Kresling robots without tethers (3). A main idea of that work is to keep the energy source outside the robot.

Magnetic actuation needs a field source near the structure and a magnet mounted on it. Fluid offers a different route. A pump can be placed far from the structure, fluid can be routed through tubing to many cells, and the fluid network can carry logic as well as power. Soft bistable valves have been used to build fluidic NOT, AND, and OR gates, latches, and shift registers with no electronics (4, 5), and a fully soft robot has been run by a fluidic circuit alone (6). Kresling cells have also been driven by fluid pressure and by tendons, where their multistability coordinated peristaltic locomotion without a digital controller (7) and gave a soft robotic arm reconfigurable bending (8). Pneumatic Kresling actuators have been run under feedback control (9), and Kresling-based metamaterials can be deployed and collapsed on demand with tunable stiffness (10). More broadly, fluid-driven origami can act as an artificial muscle (11) and can morph shape and tune stiffness through the fluid it holds (12).

Our question is whether a Kresling cell can serve as the basic element of a fluidic circuit, the way a bistable valve does in soft digital logic, with one programmable pump in the role that the single magnet plays in (2). We see three applications:

1. **Deployable radiators for space data centers.** This was the motivation for our original proposal and is the main social need behind the project. Data centers have become critical infrastructure for AI, and they face environmental concerns, limited land, and strain on the power grid. Companies including Google, SpaceX, and Meta have proposed data centers in orbit, and Google has sent a prototype to orbit to test AI chips there (13). In space, heat can only leave by radiation, and radiated power scales with radiator area, so a space data center needs very large radiators that still fit in a launch vehicle. Origami has a long record in deployable space structures because it packs large areas into small volumes (14). Origami panels with fluid channels have been used for radiant cooling on Earth, but at about 100 W (15). If the same fluid that deploys a Kresling radiator also carries the heat, one pump could both deploy the structure and cool it.
2. **Programmable fluidic switches and memory.** A bistable cell that holds its state without power can store a bit, and a cell that pinches or opens a tube can switch flow.
3. **Soft robots built on fluidic circuits.** Arrays of cells with designed thresholds could sequence motion from a single pressure input, which reduces the number of valves and wires a soft robot needs.

In this report we (i) describe a lumped fluidic circuit model of a Kresling cell and three circuit architectures built from it (Section 2), (ii) build and characterize a PWM-controlled pump as the programmable source (Sections 3 and 4.1), and (iii) fabricate, seal, and test a laser-cut acetate Kresling tower as the first element of these circuits (Sections 3 and 4.2 to 4.3). We set this success criterion before testing: *the laser-cut acetate Kresling visibly actuates under pump control, survives repeated cycles, and has no leak that prevents the demonstration.*

*Change from the proposal.* Our proposal (October 27) planned a Miura-ori radiator actuated and cooled by the same fluid, with thermal simulations and a sensor-based digital twin. During development we switched to Kresling cells \[confirm the team's reasons; suggested: a Kresling cell is a closed tube that already encloses the fluid, and its multistability gives it the memory needed for fluidic circuits\]. We also narrowed the scope to actuation. Heat transfer testing and the digital twin are now future work (Section 6.2).

## 2. Fluidic circuit framework

### 2.1 Electrical analogy

We describe the system with the usual analogy between hydraulic and electrical circuits (Table 1). Pressure plays the role of voltage and volumetric flow rate plays the role of current.

**Table 1.** Electrical and fluidic circuit elements and their counterparts in our system.

| Electrical element | Fluidic element | In our system |
| --- | --- | --- |
| Voltage | Pressure, P | Pressure inside tubing and cells |
| Current | Volumetric flow rate, Q | Coolant flow through the loop |
| Ground | Reference pressure | Open reservoir at atmospheric pressure |
| Voltage source | Pump | VPP Apex pump, set by PWM duty |
| Resistor | Narrow or long tubing | Tubing between pump and each cell, sized on purpose |
| Capacitor | Compliant chamber | Kresling cell, whose volume changes with fold state |
| Latch or Schmitt trigger | Element with hysteresis | Bistable Kresling cell that snaps at one pressure and returns at a lower one |
| Switch or transistor | Pressure-controlled valve | Tube pinched or released by a Kresling cell's motion |
| Diode | Check valve | Check valve on the return line \[if used\] |

For laminar flow through a tube of length L and inner diameter d, the pressure drop is

> ΔP = Rₕ Q, with Rₕ = 128 μ L / (π d⁴) (Eq. 1)

where μ is the fluid viscosity (16). Because Rₕ scales with 1/d⁴, halving the tube diameter raises its resistance sixteen times, so the tube size is the easiest knob for setting resistance.

A Kresling cell stores fluid, so it acts as a capacitor with compliance C = dV/dP. Its volume V depends on its height h. If the cell moves slowly and its ends are free to rotate relative to each other, the work done by the fluid equals the strain energy U stored in the creases and panels, P dV = dU, which gives

> P(h) = (dU/dh) / (dV/dh) (Eq. 2)

For a bistable cell, U(h) has two minima, so P(h) is not monotonic. As pressure rises, the cell extends until it reaches the peak of P(h), at a pressure we call P\_up, and then snaps open. As pressure falls, it stays open until it passes a lower pressure P\_down and snaps closed. The band between P\_down and P\_up is hysteresis, and it is what lets a cell store a bit. For comparison, the soft bistable valve in (5) snaps at about 110 mbar and returns at about 25 mbar. Charging a cell through tubing of resistance Rₕ takes a time on the order of

> τ = Rₕ C (Eq. 3)

so a short pressure pulse reaches cells with small τ but not cells behind long or narrow tubing.

### 2.2 The pump as a programmable pressure source

The VPP Apex is a centrifugal pump. For a centrifugal pump, the pump affinity laws say that the pressure it can build against a closed outlet scales with the square of its speed N (16). Using our measured speed fit (Section 4.1), we can estimate the relative pressure head at each duty, H/H\_max ≈ (N/N\_max)² with N\_max = 3985 RPM (Table 2).

**Table 2.** Estimated relative pressure head against PWM duty. These values come from the affinity law and our speed fit; we have not measured them, and they still need to be checked with a pressure sensor.

| PWM duty (%) | Measured or fitted speed (RPM) | Estimated head, H/H\_max |
| --- | --- | --- |
| 0 | 2209 (measured) | 0.31 |
| 10 | 2497 | 0.39 |
| 20 | 2729 | 0.47 |
| 30 | 2961 | 0.55 |
| 40 | 3193 | 0.64 |
| 50 | 3425 | 0.74 |
| 60 | 3657 | 0.84 |
| 70 | 3889 | 0.95 |
| 80 to 100 | 3985 (measured) | 1.00 |

This has two consequences for circuit design. First, PWM gives us a pressure "dial" from about 31% to 100% of the pump's maximum head, with a nearly even spacing between 10% and 70% duty. Second, the pump never stops under PWM control, so it cannot bring a cell below about 31% of maximum head. A cell whose return pressure P\_down sits below that floor can only be reset by venting it, for example with a valve to the reservoir. The pump gives us two control inputs: amplitude, set by duty, and duration, set by how long a duty step is held compared with τ. These play the same roles as the strength and timing of the magnetic pulses in (2).

### 2.3 Circuit architectures

We propose three circuits, from simplest to most complex (Fig. 2 and Table 3).

**A. One-bit memory cell.** Pump, restrictor, one bistable Kresling cell, and a vent valve to the reservoir. Raising the duty above the level that gives P\_up sets the bit (the cell snaps open). The cell holds that state with the pump at low duty. Opening the vent, or lowering the pressure below P\_down if that is above the pump's floor, resets it. Measuring the set and reset duties gives the cell's hysteresis band in terms of PWM duty.

**B. Threshold-programmed array.** Several cells branch off one manifold. Each cell i has its own snap pressure P\_up,i, set by its geometry, and its own inlet restrictor Rₕ,i. Slowly ramping the duty snaps the cells in order of P\_up,i. A short pulse snaps only the cells whose τᵢ is short enough to charge in time. With amplitude and duration as inputs, one pump selects which cells open, the fluidic counterpart of the energy barriers and magnetic pulses in (2). N cells have 2ᴺ possible states, so four cells have 16, the same number as in (2); which of these can be reached from a given start depends on the thresholds and time constants we design. Our current prototype is the series version of this idea. Its four stages share one internal volume and so see the same pressure, but they have the same geometry, so the order in which they snap is set by small fabrication differences rather than by design. Giving each stage its own geometry would make that order programmable, the same step from identical to designed energy barriers that (2) takes with magnets.

**C. Cell-gated valve.** When a Kresling cell contracts and twists, it can pinch a soft tube that runs past it, or uncover a port. The state of cell A then controls flow to cell B. This is a fluidic switch. Pinching tubes is how the soft valves in (4, 5) build NOT, AND, and OR gates, and chaining switches in series gives sequencing without electronics, as in the peristaltic Kresling robot of (7).

![Kresling fluidic circuits A, B, C](../drawings/png/F-2_fluidic_circuits.png)

**Figure 2.** Proposed fluidic circuits built from Kresling cells. (A) A single bistable cell stores one bit; a vent valve resets it. (B) Cells with different snap pressures and inlet restrictors on one manifold let one pump select which cells open. (C) The fold state of cell A pinches or opens the tube feeding cell B.

**Table 3.** Proposed Kresling fluidic circuits.

| Architecture | Elements | What it shows | Application | Status |
| --- | --- | --- | --- | --- |
| A. One-bit memory | Pump, restrictor, 1 bistable cell, vent valve | Hysteresis band, state held without input | Fluidic memory, latching switch | \[Planned / tested\] |
| B. Threshold array | Pump, manifold, N cells with different P\_up,i and Rₕ,i | One input selecting among 2ᴺ states | Programmable deployment, sequenced soft robot motion | \[Planned\] |
| C. Cell-gated valve | Pump, cell A pinching the tube to cell B | One cell switching flow to another | Fluidic logic, sequencing without electronics | \[Planned\] |

## 3. Materials and methods

### 3.1 Kresling cell design

Our pattern (file `Kresling_Array_Option_3_ABAB`, drawn in Silhouette Studio) is a tower of four hexagonal (n = 6) Kresling stages laid out on one flat sheet, with a glue tab along one side, tabs along both ends, and two separate hexagonal end caps (Fig. 3). Adjacent stages have opposite handedness, in the order A, B, A, B. Each panel is a triangle with sides a = 25.4 mm (the polygon edge), b = 33.6 mm, and c = 48.1 mm. In the flat sheet each stage is 31.8 mm tall, and its top vertices are offset 10.7 mm sideways from its bottom vertices.

If the panels stay rigid, a bottom vertex of a stage connects to two neighboring top vertices through the diagonals b and c, so

> b² = h² + 2R²(1 − cos θ), c² = h² + 2R²\[1 − cos(θ + 2π/n)\] (Eq. 4)

where R is the polygon radius, h is the stage height, and θ is the twist between the top and bottom polygons. Subtracting the two gives sin(θ + π/n) = (c² − b²) / (4R² sin(π/n)), which has two solutions. For our pattern, with R = a = 25.4 mm for a hexagon, they are θ = 37.3° with h = 29.4 mm (deployed) and θ = 82.7° with h ≈ 0 (folded flat). These are the only two heights where the panels fit without stretching. Anywhere in between, the panels have to strain, and that strain is the energy barrier that can make a stage bistable. Whether our acetate stages actually hold the folded state is one of the things we check in testing (Table 6). Between the two states each stage twists 45.4°. Because adjacent stages have opposite handedness, their twists cancel when all four stages fold together, so the two end caps do not rotate relative to each other, which keeps the tubing at the ends from being twisted. If only one stage snaps, the ends do rotate by about 45°. With ideal rigid panels, the tower goes from about 118 mm tall to flat; the real folded height is set by the acetate thickness and how tightly the folds close.

**Table 4.** Kresling tower geometry. Values marked "estimate" come from Eq. 4 with rigid panels.

| Parameter | Value |
| --- | --- |
| Pieces | Tower sheet with glue tab and end tabs, plus 2 hexagonal end caps |
| Number of stages | 4, alternating handedness (A, B, A, B) |
| Polygon sides, n | 6 |
| Polygon edge a (equal to radius R for a hexagon) | 25.4 mm |
| Panel diagonals b and c | 33.6 mm and 48.1 mm |
| Stage height in the flat sheet | 31.8 mm |
| Deployed stage height | 29.4 mm (estimate) |
| Folded stage height | about 0, flat-foldable (estimate) |
| Twist between folded and deployed | 45.4° per stage (estimate) |
| Deployed tower height | about 118 mm (estimate) |
| Flat sheet size | about 167 mm × 153 mm |
| Mountain folds | Polygon edges and short diagonals (b) |
| Valley folds | Long diagonals (c) |
| Acetate thickness | \[ \] mm |
| How fold lines were made | \[laser scored at low power, dashed cut, or creased by hand\] |

![Laser-cut Kresling tower pattern](../drawings/png/F-1_kresling_pattern.png)

**Figure 3.** Laser-cut pattern for the four-stage tower, with stages labeled by handedness, the glue and end tabs, and the two hexagonal end caps. Green lines are cuts, red lines are mountain folds (polygon edges and short diagonals), and blue lines are valley folds (long diagonals), following the colors in our cut file.

### 3.2 Fabrication

We built the first acetate prototype in three steps. (i) *Cutting.* We cut the pattern in Fig. 3 from acetate sheet on a laser cutter \[model, power, and speed; how the fold lines were made\]. (ii) *Test piece.* Before cutting a full tower we cut and folded a few representative panels to check that the laser cut cleanly without melting the edges and that the acetate folded without cracking or tearing at the creases. (iii) *Dry assembly.* We closed the sheet into a tower with the glue tab, attached the hexagonal end caps with the end tabs, and moved it by hand without epoxy to confirm that it could extend, contract, and twist without the seam or end caps blocking the folds. If the acetate cracked at the creases or resisted folding, the fold method or the sheet had to change before a sealed build \[what we decided\].

**Figure 4.** \[Test piece and dry-assembled cell.\]

### 3.3 Sealing

The cell has four leak paths: the closing seam, each end, the tubing connection, and any holes or damaged creases. Sealing and folding work against each other, because a material that seals well tends to stiffen whatever it covers. We therefore put epoxy only where a rigid joint is acceptable, such as the end caps and the tubing fitting, and kept it off fold lines and moving panels. We tested epoxy adhesion on acetate scraps and settled how the tubing attaches and how the ends close before final assembly \[what we used for the seam, end caps, and fitting\].

**Figure 5.** \[Sealed cell with each leak path labeled.\]

### 3.4 Pump and control hardware

The pump is an Alphacool VPP Apex (12 V, 4-pin PWM with tach output) (17), powered by a 12 V wall adapter whose negative terminal is tied to the Arduino ground. An Arduino Mega 2560 drives the pump's PWM input at 25 kHz from Timer1 on pin D11 and counts tach pulses on pin D3 (two pulses per revolution). The datasheet does not give the pinout of the signal cable, so we identified the PWM and tach wires with a multimeter. A 1 kΩ resistor sits in series with each signal line so that swapping the wires by mistake cannot damage the Arduino, and a 10 kΩ pull-up to 5 V gives the open-collector tach output a clean signal (Fig. 6). The working fluid is CryoFuel \[confirm product name\], a premixed coolant made for computer liquid-cooling loops like the ones this pump is built for. For early tests we used water with food coloring instead, so that flow into the cell and any leaks are easy to see. Fluid runs from a reservoir through the pump to the Kresling tower and back (Fig. 7) \[confirm whether fluid flows through the tower or the tower is dead-ended\]. The pump is lubricated by the fluid it moves and should not run dry, so the loop is filled and bled before the pump starts.

![Pump control schematic](../drawings/png/E-1_pump_control_schematic.png)

**Figure 6.** Pump control schematic (drawing E-1). R1 and R2 are 1 kΩ series resistors on the PWM and tach lines; R3 is the 10 kΩ tach pull-up.

![Hydraulic circuit](../drawings/png/H-1_hydraulic_circuit.png)

**Figure 7.** Hydraulic circuit (drawing H-1).

### 3.5 Pump characterization

A Python logger on a laptop sets the duty over USB serial and records duty and pump speed once per second. For each sweep we let the pump settle, then stepped the duty from 0 to 100% in 10% steps, holding each step for 5 s. Readings that were still changing at the start of a step were dropped. We fit a line to the speed in the linear range and found the range automatically as the longest run of steps with similar slopes. We ran two sweeps on December 3, 12 minutes apart.

### 3.6 Actuation tests

We tested in stages, from no pump to repeated cycles (Table 7): manual motion with no pumping, a leak check with gentle air pressure after the seals cured, first powered actuation starting at low duty and increasing slowly, and repeatability over several extend and release cycles. To measure the hysteresis band for architecture A, we step the duty up in \[5\]% steps until the cell snaps open (the set duty, D\_up), then step it down until it snaps closed (the reset duty, D\_down) or vent it if it does not. We marked two points on the cell and filmed a side view to measure extension. We had no pressure sensor, so we report the PWM setting and the motion we observed rather than calling duty a pressure. We avoided running the pump for long against a blocked or fully extended cell.

## 4. Results

### 4.1 Pump characterization

As a first check of the setup, we measured how pump speed follows PWM duty. The two sweeps agreed within 7 RPM at every step (Table 5, Fig. 8). The pump never fully stops under PWM control and idles near 2209 RPM at 0% duty. Speed rises in a straight line from 10% to 70% duty and levels off near 3985 RPM from 80% up, below the rated 4500 RPM \[possibly due to adapter voltage sag; not yet checked\]. Within the linear range, the duty for a target speed is duty = (RPM − 2265) / 23.2. We also found that the pump runs at full speed for about 2 s whenever the Arduino resets, because nothing drives the PWM line during the reset; this corrupted the first step of one early sweep until we added a settling period. These sweeps were run with water; we expect a similar curve with coolant \[check\].

**Table 5.** Pump speed against PWM duty.

|  | Sweep 1 | Sweep 2 |
| --- | --- | --- |
| Speed at 0% duty | 2209 RPM | 2209 RPM |
| Linear range, 10 to 70% duty | RPM = 23.2 × duty + 2265 | RPM = 23.2 × duty + 2272 |
| Top speed, 80% duty and up | 3985 RPM | 3981 RPM |

![Pump curve](../vpp_pump_test/logs/pump_curve_comparison.png)

**Figure 8.** Pump speed against PWM duty for two sweeps on December 3. Speed is linear from 10 to 70% duty and flat from 80% up.

### 4.2 Fabrication

**Table 6.** Fabrication checks.

| Check | Result |
| --- | --- |
| Laser cut quality in acetate (clean edges, no melting, fold lines intact) | \[ \] |
| Folding at creases (cracking, tearing, springback) | \[ \] |
| Dry assembly: extend, contract, twist by hand | \[ \] |
| Epoxy adhesion on acetate scraps | \[ \] |
| Each stage holds its folded state by hand (bistable)? | \[ \] |
| Measured deployed tower height vs. 118 mm estimate | \[ \] mm |

### 4.3 Actuation

**Table 7.** Staged actuation tests.

| Test | What we did | What we recorded | Result |
| --- | --- | --- | --- |
| Manual motion | Moved the assembled cell by hand, no pumping | Binding, cracking, range of motion | \[ \] |
| Leak check | Gentle air pressure after the seals cured | Where air escaped; whether the cell held its shape briefly | \[ \] |
| First powered actuation | Started at low duty and increased slowly | Lowest duty that produced visible motion; any unexpected deformation | \[ \] |
| Repeatability | Several extend and release cycles at a working duty | Whether motion matched each cycle, whether it returned, whether leaks developed | \[ \] |
| Hysteresis (architecture A) | Duty stepped up, then down | Set duty D\_up and reset duty D\_down | \[ \] |

**Table 8.** Cell extension against PWM duty. Speeds come from the fit in Table 5.

| PWM duty (%) | Pump speed (RPM) | Extension between marks (mm) | Cycles completed | Notes |
| --- | --- | --- | --- | --- |
| 20 | 2729 | \[ \] | \[ \] | \[ \] |
| 30 | 2961 | \[ \] | \[ \] | \[ \] |
| 40 | 3193 | \[ \] | \[ \] | \[ \] |
| 50 | 3425 | \[ \] | \[ \] | \[ \] |

**Figure 9.** \[Video stills of the cell folded and extended, from the side.\]

## 5. Discussion

### 5.1 What the results show

*For each contribution in Section 1, say whether it was met, partly met, or not met, and why. Compare against the success criterion. Include failed trials.*

&#91;Discussion\]

### 5.2 Applications

**Deployable radiators.** In architecture B, a radiator panel made of many cells could deploy in stages as the heat load rises, with the cells that open first set by their thresholds. If the actuating fluid also carries heat, deployed area and coolant flow rise together. For use in orbit, the working fluid has to stay liquid in vacuum over the radiator's temperature range, and the seals have to be hermetic.

**Programmable switches.** Architectures A and C give a latching fluidic switch: a cell that stays open or closed with no power, and that can pinch or open a line to another device.

**Soft robotics.** A threshold array lets one pump line drive a sequence of motions, which could cut the number of valves and wires a soft robot needs, in the spirit of (6) and (7).

### 5.3 Limitations

We have tested one tower, and its four stages are identical, so it cannot yet show a programmed snap order. We have no pressure sensor, so the relative pressures in Table 2 are estimates from the affinity law and are not measurements. The geometry in Table 4 assumes rigid panels, while acetate panels bend. The pump cannot go below about 31% of its maximum head under PWM, so resetting a cell may require a vent valve. Acetate may fatigue at the creases over many cycles \[observed?\]. Our coolant is made for computers on Earth; a radiator in orbit would need a working fluid chosen for vacuum and the temperatures there.

## 6. Conclusions and future work

### 6.1 Conclusions

*One paragraph once results are in: what we built, whether it met the success criterion, and what it shows about Kresling cells as fluidic circuit elements.*

&#91;Conclusions\]

### 6.2 Future work

- **Programmable geometry, patterns, and materials.** Design cells with different polygon counts, heights, twist angles, sheet thicknesses, and materials so their snap pressures and hysteresis bands are spread out and distinct. This is what makes the circuits in Section 2.3 programmable.
- **Multi-cell circuits.** Build and test architectures B and C, starting with two cells on one manifold with different inlet restrictors.
- **Pressure sensing.** Add a pressure sensor so PWM settings map to measured pressure and Table 2 can be checked.
- **Thermal radiation tests.** Finish the heat exchange design and measure how heat rejection changes with deployed state, as planned in the original proposal.
- **Closed-loop control.** Set fold state from fluid temperature automatically, with a digital twin to correct for sensor drift.

## 7. Lessons learned

- **Match the pattern to how it will be actuated.** We moved from Miura-ori to Kresling after asking how the fluid would get in and stay in, not only how the structure folds. \[Expand.\]
- **Sealing and folding pull against each other.** We had to decide where rigid joints were allowed before building anything. \[What the build taught us.\]
- **Test the material before the design.** A small crease test in acetate told us \[ \] before we committed to a full sealed cell.
- **Datasheets leave things out.** The pump's datasheet gave neither the signal pinout nor a performance curve, so we measured both and wired the circuit so a mistake could not damage anything.
- **Startup behavior shows up in data.** The pump runs at full speed while the Arduino resets, which corrupted part of one sweep until we found it.
- **Narrow the scope early.** The proposal combined actuation, cooling, sensing, and a digital twin. Focusing on actuation first let us finish one part well. \[Teamwork notes.\]

## Author contributions

All authors worked together on the initial origami design, including folding geometry, material selection, dimensions, and configuration. S.K. (junior, ECE major, MSE minor) designed and built the pump control electronics, wrote the Arduino and logging code, characterized the pump, and prepared the drawing set \[edit as needed\]. M.N. (first-year PhD student, CEE; BSME, NJIT) led the fluid-driven actuation mechanism, sealing, mechanical fabrication, and the heat exchange design \[edit as needed\]. J.S. (junior, ECE major) \[role\]. All authors wrote the report.

## Acknowledgments

We thank Professor Glaucio H. Paulino and the CEE345/CEE545 course staff \[names\] for guidance.

## Data availability

Code, raw pump data, analysis scripts, and drawings are at github.com/Sean-KSH/cee345-kresling-actuation. *The repository is private; make it public or add the graders before submitting.*

## References

1. B. Kresling, "Natural twist buckling in shells: From the hawkmoth's bellies to the deployable Kresling-pattern and cylindrical Miura-ori" in *Proceedings of the 6th International Conference on Computation of Shell and Spatial Structures* (IASS-IACM, Ithaca, NY, 2008).
2. Y. Rao, T. Zhao, K. Manos, M. Chen, G. H. Paulino, \[title\]. *Proc. Natl. Acad. Sci. U.S.A.* (2026). https://doi.org/10.1073/pnas.2615316123. \[Confirm title and author order.\]
3. L. S. Novelino, Q. Ze, S. Wu, G. H. Paulino, R. Zhao, Untethered control of functional origami microrobots with distributed actuation. *Proc. Natl. Acad. Sci. U.S.A.* 117, 24096–24101 (2020).
4. P. Rothemund *et al.*, A soft, bistable valve for autonomous control of soft actuators. *Sci. Robot.* 3, eaar7986 (2018).
5. D. J. Preston *et al.*, Digital logic for soft devices. *Proc. Natl. Acad. Sci. U.S.A.* 116, 7750–7759 (2019).
6. M. Wehner *et al.*, An integrated design and fabrication strategy for entirely soft, autonomous robots. *Nature* 536, 451–455 (2016).
7. P. Bhovad, J. Kaufmann, S. Li, Peristaltic locomotion without digital controllers: Exploiting multi-stability in origami to coordinate robotic motion. *Extreme Mech. Lett.* 32, 100552 (2019).
8. J. Kaufmann, P. Bhovad, S. Li, Harnessing the multistability of Kresling origami for reconfigurable articulation in soft robotic arms. *Soft Robot.* 9, 212–223 (2022).
9. I. A. Mensah *et al.*, Hold 'em and fold 'em: Towards human-scale, feedback-controlled soft origami robots. arXiv:2401.04650 (2024).
10. Z. Zhai, Y. Wang, H. Jiang, Origami-inspired, on-demand deployable and collapsible mechanical metamaterials with tunable stiffness. *Proc. Natl. Acad. Sci. U.S.A.* 115, 2032–2037 (2018).
11. S. Li, D. M. Vogt, D. Rus, R. J. Wood, Fluid-driven origami-inspired artificial muscles. *Proc. Natl. Acad. Sci. U.S.A.* 114, 13132–13137 (2017).
12. S. Li, K. W. Wang, Fluidic origami: A plant-inspired adaptive structure with shape morphing and stiffness tuning. *Smart Mater. Struct.* 24, 105031 (2015).
13. T. Nash, Google's Project Suncatcher prototype heads to orbit for AI chip tests. *Unite.AI* (24 September 2026).
14. S. Yue, A review of origami-based deployable structures in aerospace engineering. *J. Phys. Conf. Ser.* 2459, 012137 (2023).
15. J. Grinham *et al.*, Origami microfluidics for radiant cooling with small temperature differences in buildings. *Appl. Energy* 277, 115610 (2020).
16. F. M. White, *Fluid Mechanics* (McGraw-Hill, ed. 7, 2011).
17. Alphacool, VPP Apex pump datasheet. https://download.alphacool.com/legacy/datasheet/ENG\_13339\_Alphacool\_VPP\_Apex\_Pump\_datasheet.pdf.

## Supplementary materials

- **S1. Drawing set:** Kresling Actuation Drawing Set, Rev B (cover, pump control schematic, hydraulic circuit, pump characterization).
- **S2. Code and data:** Arduino sketch, logger, pump curve analysis, and raw sweep data (see Data availability).
- **S3. Laser cut file:** `Kresling_Array_Option_3_ABAB.studio3` (Silhouette Studio) in [`fabrication/`](../fabrication).
- **S4. Original proposal and bill of materials:** in the repository's `docs/` folder. Both predate the switch to Kresling cells.
- **S5. Video:** \[actuation video\].
