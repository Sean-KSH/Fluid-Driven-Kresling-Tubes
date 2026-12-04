VPP Apex pump test
==================

1. Upload the sketch (once):
   Open vpp_pump_test.ino in the Arduino IDE.
   Tools > Board > Arduino Mega or Mega 2560. Tools > Port > the usbmodem port.
   Click Upload. Then close the Serial Monitor if it is open.

2. Run the logger:
   Double-click "Start Pump Logger.command".
   It finds the Arduino by itself and saves a CSV in the logs folder.

   Type a duty and press Enter:   50        (sets 50%)
   Other commands:                sweep 10  (0 to 100% in 10% steps, 10 s each)
                                  stop      (0%)
                                  ppr 2     (tach pulses per revolution)
                                  q         (quit; sets 0% first)

3. Duty sweep (one click):
   Double-click "Run Duty Sweep.command".
   It steps 0, 10, 20 ... 100% holding each for 5 s, then sets 0% and stops.
   Saves the full log and a _summary.csv with the average RPM at each step,
   then runs pump_curve.py, which makes a .png plot and a _fit.json with the
   duty-to-RPM line. Sweep files are named pump_curve_duty_rpm_<date>_<time>.

   To redo the plot for any sweep:  python pump_curve.py logs/<file>.csv

   If macOS says it cannot open a .command file, right-click it and choose Open.

Wiring (see the sketch header for details):
   Pump SATA power -> 12 V supply. Supply ground -> Arduino GND.
   PWM wire -> 1k -> D11.   Tach wire -> 1k -> D3, and 10k from D3 to 5V.

Needs pyserial (and numpy + matplotlib for the plots):
   pip install -r ../requirements.txt
