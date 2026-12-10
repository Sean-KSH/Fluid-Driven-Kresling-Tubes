"""Control the VPP pump test sketch and log its RPM and temperature to a CSV file.

  python pump_logger.py                 (finds the Arduino's port on its own)
  python pump_logger.py --port /dev/cu.usbmodem1101 --out apex_test.csv
  python pump_logger.py --sweep 5       (0 to 100% in 10% steps, 5 s each, then stops)

On a Mac, double-clicking "Start Pump Logger.command" runs this.

While it runs, type a command and press Enter:
  50          set duty to 50%
  sweep 10    0 to 100% in 10% steps, 10 s each
  stop        duty to 0%
  ppr 2       tach pulses per revolution
  toff -0.4   temperature offset in C (after checking against a thermometer)
  ?           the sketch's help
  q           quit (sets the pump to 0% first)

Every row the sketch prints (once a second) goes into the CSV with the
laptop's clock time. Logs go in the logs folder next to this script. Commands and messages are saved in the same file, in the
note column, so you can see when each change happened.

Close the Arduino IDE's Serial Monitor first; only one program can use the
port at a time. Needs pyserial: pip install pyserial
"""

import argparse
import csv
import os
import sys
import threading
import time
from datetime import datetime

BAUD = 115200
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)   # use the bundled pyserial in this folder if there is no installed one

ARDUINO_VIDS = {0x2341, 0x2A03, 0x1A86, 0x0403, 0x10C4}   # Arduino, Arduino.org, CH340, FTDI, CP210x


def find_port(list_ports):
    """Return the most likely Arduino port, or None."""
    ports = list(list_ports.comports())
    good = [p for p in ports if p.vid in ARDUINO_VIDS]
    if not good:
        good = [p for p in ports if any(k in (p.device or "").lower()
                                        for k in ("usbmodem", "usbserial", "wchusbserial", "ttyacm", "ttyusb"))]
    good = [p for p in good if not (p.device or "").startswith("/dev/tty.")] or good   # prefer cu.* on a Mac
    if len(good) > 1:
        print("More than one possible Arduino port: " + ", ".join(p.device for p in good))
        print("Using %s. Pass --port to pick another." % good[0].device)
    return good[0].device if good else None
DATA_COLS = ["time_ms", "target_pct", "duty_pct", "tach_hz", "rpm", "temp_c"]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--port", help="Arduino serial port (default: found automatically)")
    p.add_argument("--out", help="CSV file to write (default: logs/pump_log_<date>_<time>.csv)")
    p.add_argument("--quiet", action="store_true", help="do not print each row, only messages")
    p.add_argument("--no-stop", action="store_true", help="leave the pump running when you quit")
    p.add_argument("--sweep", type=float, metavar="SECONDS",
                   help="run one sweep, 0 to 100%% in 10%% steps holding SECONDS each, then quit")
    args = p.parse_args()

    try:
        import serial
        from serial.tools import list_ports
    except ImportError:
        sys.exit("pyserial is missing. Install it with: pip install pyserial")

    if not args.port:
        args.port = find_port(list_ports)
        if not args.port:
            sys.exit("No Arduino found. Check the USB cable, then try again.")
        print("Arduino on " + args.port)

    if args.out:
        out = args.out
    else:
        os.makedirs(os.path.join(HERE, "logs"), exist_ok=True)
        prefix = "pump_curve_duty_rpm_" if args.sweep else "pump_log_"
        out = os.path.join(HERE, "logs", datetime.now().strftime(prefix + "%Y%m%d_%H%M%S.csv"))
    try:
        ser = serial.Serial(args.port, BAUD, timeout=0.5)
    except serial.SerialException as e:
        sys.exit("Could not open %s: %s\nIs the Serial Monitor still open?" % (args.port, e))
    time.sleep(2.0)   # the Mega resets when the port opens

    f = open(out, "w", newline="")
    writer = csv.writer(f)
    writer.writerow(["pc_time"] + DATA_COLS + ["note"])
    lock = threading.Lock()
    running = True
    rows = [0]
    data = []                       # parsed rows, for the sweep summary
    sweep_done = threading.Event()

    def log(fields=None, note=""):
        stamp = datetime.now().isoformat(timespec="milliseconds")
        with lock:
            writer.writerow([stamp] + (fields or [""] * len(DATA_COLS)) + [note])
            f.flush()

    def reader():
        while running:
            try:
                raw = ser.readline()
            except Exception:
                break
            line = raw.decode(errors="replace").strip()
            if not line:
                continue
            if line.startswith("#"):
                log(note=line[1:].strip())
                print("  [arduino] " + line[1:].strip())
                if "sweep done" in line:
                    sweep_done.set()
                continue
            if line.startswith("time_ms"):
                continue   # the sketch's own header
            parts = line.split(",")
            if len(parts) == len(DATA_COLS) - 1:
                parts.append("")   # older sketch without the temperature column
            if len(parts) != len(DATA_COLS):
                log(note="unparsed: " + line)
                continue
            log(parts)
            rows[0] += 1
            try:
                data.append([float(v) if v else float("nan") for v in parts])
            except ValueError:
                pass
            if not args.quiet:
                print("  %s  duty %5s%%  (target %5s%%)  %6s rpm  %6s C"
                      % (datetime.now().strftime("%H:%M:%S"), parts[2], parts[1], parts[4], parts[5] or "-"))

    t = threading.Thread(target=reader, daemon=True)
    t.start()

    try:
        if args.sweep:
            hold = max(1, int(round(args.sweep)))
            print("Logging to %s." % out)
            print("Sweep: 0 to 100%% in 10%% steps, %d s each (about %d s). Ctrl+C stops it."
                  % (hold, 11 * hold))
            # The pump runs at full speed while the Arduino resets (nothing
            # drives the PWM wire), so set 0% and let it slow down first.
            log(note="sent: 0 (settle before sweep)")
            ser.write(b"0\n")
            print("Letting the pump settle at 0% ...")
            t_end = time.time() + 15
            while time.time() < t_end:
                time.sleep(1)
                recent = [r[4] for r in data[-3:]]
                if len(recent) == 3 and max(recent) - min(recent) <= max(10, 0.01 * max(recent)) \
                        and len(data) >= 4:
                    break
            start_row = len(data)
            log(note="sent: sweep %d" % hold)
            ser.write(("sweep %d\n" % hold).encode())
            if not sweep_done.wait(11 * hold + 30):
                print("The sweep did not report done in time. Check the connection.")
            sweep_summary(data[start_row:], out)
            time.sleep(0.5)
            with lock:
                f.flush()
            try:
                import pump_curve
                pump_curve.analyze(out)
            except Exception as e:
                print("Could not make the pump curve plot (%s). Run: python pump_curve.py" % e)
            return
        print("Logging to %s. Type a duty (0-100) or a command, q to quit." % out)
        while True:
            cmd = input().strip()
            if not cmd:
                continue
            if cmd.lower() in ("q", "quit", "exit"):
                break
            log(note="sent: " + cmd)
            ser.write((cmd + "\n").encode())
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        if not args.no_stop:
            try:
                ser.write(b"stop\n")
                log(note="sent: stop (on quit)")
                time.sleep(0.3)
            except Exception:
                pass
        running = False
        time.sleep(0.6)
        ser.close()
        f.close()
        print("Saved %d rows to %s" % (rows[0], out))


def sweep_summary(rows, out):
    """Average RPM at each duty step from settled readings only (same rule
    as pump_curve.py)."""
    import pump_curve
    st = pump_curve.steps_from([dict(zip(DATA_COLS, r)) for r in rows])
    if not st:
        print("No settled rows to summarize.")
        return
    path = out[:-4] + "_summary.csv" if out.endswith(".csv") else out + "_summary.csv"
    print("\n  duty %   mean rpm   min    max   samples")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["duty_pct", "mean_rpm", "min_rpm", "max_rpm", "samples"])
        for s in st:
            w.writerow([s["duty_pct"], round(s["mean_rpm"], 1), s["min_rpm"], s["max_rpm"], s["samples"]])
            print("  %6.0f   %8.0f   %5.0f  %5.0f   %d" % (s["duty_pct"], s["mean_rpm"], s["min_rpm"],
                                                         s["max_rpm"], s["samples"]))
    print("Summary saved to %s" % path)


if __name__ == "__main__":
    main()
