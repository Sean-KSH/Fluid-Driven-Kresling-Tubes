// vpp_pump_test.ino
// Standalone PWM speed control and RPM readout for an Alphacool VPP
// (D5-type) pump on an Arduino Mega 2560.
//
// What it does
//   - 25 kHz PWM on D11, the standard 4-pin PWM fan/pump signal.
//   - Reads the tach wire on D3 and reports RPM.
//   - Reads the pump's 10k NTC temperature sensor on A0 and reports degrees C
//     (for observing only; nothing is controlled from it yet).
//   - Ramps speed changes gently instead of jumping.
//   - Prints one CSV row per second over USB at 115200 baud.
//   - Can sweep 0 to 100% in steps to map duty to RPM (and, with the
//     testbed sensors, to pressure and flow).
//
// Wiring (Alphacool VPP Apex: SATA power plus a 4-pin fan plug that may
// carry only the tach and PWM wires)
//   Pump SATA power             -> 12 V supply, NOT the Arduino
//   12 V supply GND             -> Arduino GND (the pump's only ground is
//                                  on the SATA plug, so this is required)
//   PWM wire  --[470 ohm to 1k]-- -> D11. At 0% duty the PWM wire must read
//                                  below 0.8 V; if not, use a smaller resistor.
//   Tach wire --[1k ohm]--      -> D3, plus a 10k resistor from D3 to 5V
//   Temperature sensor (2-wire 10k NTC thermistor, no polarity):
//     5V --[10k fixed resistor]-- A0 --[thermistor]-- GND
//   The reading is a ratio of the 5V rail, so small changes in USB voltage
//   cancel out. If the sensor is unplugged or shorted the column reads nan.
// The series resistors mean nothing is damaged if the two signal wires are
// swapped by mistake. Measure both wires with a multimeter before
// connecting: if either one reads above 5.5 V, do not connect it.
//
// Before running: fill and bleed the loop. D5-type pumps are water-lubricated
// and can be damaged running dry.
//
// Serial commands (Newline line ending):
//   d 50        set duty to 50% (ramps there). A bare number, like 50, works too.
//   sweep 10    step 0, 10, ... 100% holding 10 s each, then return to 0%
//   stop        duty to 0% (the pump may keep spinning at its minimum speed)
//   ppr 2       tach pulses per revolution (D5-type pumps are usually 2)
//   toff -0.4   add an offset to the temperature reading, in C
//   ?           help

// ---------------- Settings ----------------
const uint8_t PIN_PWM  = 11;     // Timer1 output A on the Mega. Do not change.
const uint8_t PIN_TACH = 3;      // interrupt pin
const uint8_t PIN_TEMP = A0;     // thermistor divider midpoint

const uint16_t PWM_TOP = 320;    // 16 MHz / (2 * 320) = 25 kHz, phase-correct
const float START_DUTY_PCT = 0;  // duty at power-up

const float RAMP_PCT_PER_S = 20.0;   // how fast duty moves toward the target
const unsigned long PRINT_MS = 1000;

// Tach pulses closer together than this are treated as noise. At 4800 RPM
// and 2 pulses per turn, real pulses are 6.25 ms apart.
const unsigned long TACH_MIN_US = 1500;

uint8_t pulsesPerRev = 2;

// Thermistor. Most PC water-cooling sensors are 10k at 25 C with B = 3435;
// change these to match the sensor's datasheet if it says otherwise.
const float THERM_R25 = 10000.0;   // ohms at 25 C
const float THERM_B = 3435.0;      // B (beta) constant, K
const float SERIES_R = 10000.0;    // fixed resistor from 5V to A0, ohms
const uint8_t TEMP_SAMPLES = 16;   // readings averaged per report
float tempOffsetC = 0.0;           // set with the "toff" command after checking against a thermometer

// ---------------- State ----------------
float dutyPct = START_DUTY_PCT;  // what is being output now
float targetPct = START_DUTY_PCT;

volatile unsigned long tachCount = 0;
volatile unsigned long tachFirstUs = 0;
volatile unsigned long tachLastUs = 0;

bool sweeping = false;
uint8_t sweepStep = 0;
unsigned long sweepHoldMs = 10000;
unsigned long sweepStepStart = 0;

char cmdBuf[24];
uint8_t cmdLen = 0;

// ---------------- PWM ----------------
void pwmBegin() {
  pinMode(PIN_PWM, OUTPUT);
  // Timer1: phase-correct PWM, TOP = ICR1 (mode 10), no prescaler,
  // non-inverting output on OC1A (pin 11).
  TCCR1A = _BV(COM1A1) | _BV(WGM11);
  TCCR1B = _BV(WGM13) | _BV(CS10);
  ICR1 = PWM_TOP;
  OCR1A = 0;
}

void pwmWritePct(float pct) {
  pct = constrain(pct, 0.0, 100.0);
  OCR1A = (uint16_t)(pct * PWM_TOP / 100.0 + 0.5);
}

// ---------------- Tach ----------------
void tachISR() {
  unsigned long now = micros();
  if (tachCount > 0 && now - tachLastUs < TACH_MIN_US) return;   // noise
  if (tachCount == 0) tachFirstUs = now;
  tachLastUs = now;
  tachCount++;
}

// Tach frequency in Hz over the last print period, from the time between
// the first and last pulse. This is finer than counting pulses per second.
float readTachHz() {
  noInterrupts();
  unsigned long n = tachCount;
  unsigned long first = tachFirstUs;
  unsigned long last = tachLastUs;
  tachCount = 0;
  interrupts();

  if (n < 2 || last == first) return 0.0;
  return (n - 1) * 1.0e6 / (float)(last - first);
}

// ---------------- Temperature ----------------
// Average several ADC readings, convert to the thermistor's resistance, then
// to temperature with the B-parameter equation:
//   1/T = 1/T25 + ln(R/R25)/B   (T in kelvin)
float readTempC() {
  long sum = 0;
  for (uint8_t i = 0; i < TEMP_SAMPLES; i++) sum += analogRead(PIN_TEMP);
  float adc = sum / (float)TEMP_SAMPLES;
  if (adc < 5 || adc > 1018) return NAN;          // open or shorted sensor
  float r = SERIES_R * adc / (1023.0 - adc);      // thermistor is on the low side
  float invT = 1.0 / 298.15 + log(r / THERM_R25) / THERM_B;
  return 1.0 / invT - 273.15 + tempOffsetC;
}

// ---------------- Commands ----------------
void printHelp() {
  Serial.println(F("# d <0-100>   set duty in % (or just type the number)"));
  Serial.println(F("# sweep <s>   0 to 100% in 10% steps, <s> seconds each (default 10)"));
  Serial.println(F("# stop        duty to 0%"));
  Serial.print(F("# ppr <1-4>   tach pulses per revolution, now "));
  Serial.println(pulsesPerRev);
  Serial.print(F("# toff <C>    temperature offset in C, now "));
  Serial.println(tempOffsetC, 2);
  Serial.println(F("# ?           this help"));
}

void startSweep(unsigned long holdS) {
  if (holdS == 0) holdS = 10;
  sweepHoldMs = holdS * 1000UL;
  sweepStep = 0;
  sweepStepStart = millis();
  sweeping = true;
  targetPct = 0;
  Serial.print(F("# sweep started, "));
  Serial.print(holdS);
  Serial.println(F(" s per step"));
}

void runCommand(char *line) {
  Serial.print(F("# > "));
  Serial.println(line);

  char *arg = line;
  while (*arg && *arg != ' ') arg++;
  while (*arg == ' ') arg++;

  bool bareNumber = (line[0] >= '0' && line[0] <= '9') || line[0] == '.';
  if (line[0] == 'd' || line[0] == 'D' || bareNumber) {
    float pct = atof(bareNumber ? line : arg);
    if (pct < 0 || pct > 100) {
      Serial.println(F("# duty must be 0 to 100"));
      return;
    }
    sweeping = false;
    targetPct = pct;
  } else if (strncmp(line, "sweep", 5) == 0) {
    startSweep((unsigned long)atol(arg));
  } else if (strncmp(line, "stop", 4) == 0) {
    sweeping = false;
    targetPct = 0;
  } else if (strncmp(line, "ppr", 3) == 0) {
    int p = atoi(arg);
    if (p >= 1 && p <= 4) pulsesPerRev = p;
    Serial.print(F("# pulses per rev = "));
    Serial.println(pulsesPerRev);
  } else if (strncmp(line, "toff", 4) == 0) {
    tempOffsetC = atof(arg);
    Serial.print(F("# temperature offset = "));
    Serial.println(tempOffsetC, 2);
  } else if (line[0] == '?') {
    printHelp();
  } else {
    Serial.println(F("# unknown command, send ? for help"));
  }
}

void handleSerial() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (cmdLen > 0) {
        cmdBuf[cmdLen] = '\0';
        runCommand(cmdBuf);
        cmdLen = 0;
      }
    } else if (cmdLen < sizeof(cmdBuf) - 1) {
      cmdBuf[cmdLen++] = c;
    }
  }
}

// ---------------- Sweep and ramp ----------------
void updateSweep(unsigned long now) {
  if (!sweeping || now - sweepStepStart < sweepHoldMs) return;
  sweepStepStart = now;
  sweepStep++;
  if (sweepStep > 10) {
    sweeping = false;
    targetPct = 0;
    Serial.println(F("# sweep done"));
    return;
  }
  targetPct = sweepStep * 10.0;
}

void updateRamp(float dtS) {
  float maxStep = RAMP_PCT_PER_S * dtS;
  float diff = targetPct - dutyPct;
  if (diff > maxStep) diff = maxStep;
  if (diff < -maxStep) diff = -maxStep;
  dutyPct += diff;
  pwmWritePct(dutyPct);
}

// ---------------- Main ----------------
void setup() {
  Serial.begin(115200);
  pwmBegin();
  pwmWritePct(dutyPct);

  pinMode(PIN_TACH, INPUT_PULLUP);   // add an external 10k to 5V as well
  attachInterrupt(digitalPinToInterrupt(PIN_TACH), tachISR, FALLING);

  Serial.println(F("# VPP pump test ready. Send ? for commands."));
  Serial.println(F("time_ms,target_pct,duty_pct,tach_hz,rpm,temp_c"));
}

void loop() {
  static unsigned long lastRamp = millis();
  static unsigned long lastPrint = millis();
  unsigned long now = millis();

  handleSerial();
  updateSweep(now);

  if (now - lastRamp >= 20) {
    updateRamp((now - lastRamp) / 1000.0);
    lastRamp = now;
  }

  if (now - lastPrint >= PRINT_MS) {
    lastPrint = now;
    float hz = readTachHz();
    float rpm = hz * 60.0 / pulsesPerRev;
    Serial.print(now);
    Serial.print(',');
    Serial.print(targetPct, 1);
    Serial.print(',');
    Serial.print(dutyPct, 1);
    Serial.print(',');
    Serial.print(hz, 2);
    Serial.print(',');
    Serial.print(rpm, 0);
    Serial.print(',');
    float tc = readTempC();
    if (isnan(tc)) Serial.println(F("nan"));
    else Serial.println(tc, 2);
  }
}
