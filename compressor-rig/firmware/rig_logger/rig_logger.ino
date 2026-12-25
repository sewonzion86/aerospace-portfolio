// Compressor rig logger: BMP280 (I2C 0x76) + IR tach (HW-870 DO on D2)
// Output @115200 baud, 50 Hz:  rpm,gauge_pressure_pa
// First line after reset:      AMBIENT,<absolute_pa>   (rig OFF during this)
//
// Wiring: BMP280 VCC->3V3, GND->GND, SDA->A4, SCL->A5
//         IR  VCC->5V,  GND->GND, DO->D2   (AO unused)
// Libraries (Library Manager): "Adafruit BMP280 Library" (accept dependencies)

#include <Wire.h>
#include <Adafruit_BMP280.h>

#define IR_PIN          2
#define ARM_US          3000UL       // DO must stay HIGH this long before the next LOW counts (chatter filter).
                                     // Dark time per rev with a 5 mm mark on the RS2205 bell is ~4.7 ms at
                                     // 12,000 RPM, so real pulses pass; limit is ~18,800 RPM. Lower it if you go faster.
#define MARKS_PER_REV   1            // white marks on the shaft
#define MIN_PERIOD_US   2000UL       // ignore pulses closer than 2 ms (>30000 RPM = noise)
#define TIMEOUT_US      500000UL     // no pulse for 0.5 s -> RPM = 0
#define SAMPLE_MS       20           // 50 Hz
#define AMBIENT_N       100          // readings averaged for the ambient reference

Adafruit_BMP280 bmp;

volatile unsigned long lastPulseUs = 0;
volatile unsigned long lastPeriodUs = 0;
volatile unsigned long accPeriodUs = 0;
volatile unsigned int  accCount = 0;
volatile unsigned long totalPulses = 0;   // accepted pulses since reset (debug: printed as PULSES,<n> once a second)

volatile unsigned long lastRiseUs = 0;   // time the DO line last went HIGH (mark left the sensor)

// Fires on every DO edge (CHANGE). A mark arriving pulls DO LOW (HW-870 is active-low).
// A LOW edge only counts if DO had been HIGH for >= ARM_US first: this rejects the
// comparator chatter that a slowly moving mark edge produces (it double-counted hand passes).
void onPulse() {
  unsigned long now = micros();
  if (digitalRead(IR_PIN) == HIGH) {         // mark left: re-arm timer starts
    lastRiseUs = now;
    return;
  }
  if (now - lastRiseUs < ARM_US) return;    // HIGH too briefly -> chatter, ignore
  unsigned long period = now - lastPulseUs;
  if (period < MIN_PERIOD_US) return;
  totalPulses++;
  if (lastPulseUs != 0) {            // skip the very first pulse (no valid period yet)
    accPeriodUs += period;
    accCount++;
    lastPeriodUs = period;
  }
  lastPulseUs = now;
}

float ambientPa = 0;

void setup() {
  Serial.begin(115200);
  Wire.begin();
  Wire.setClock(400000);

  if (!bmp.begin(0x76)) {            // address confirmed with an I2C scanner
    Serial.println(F("ERROR: BMP280 not found at 0x76"));
    while (1) delay(10);
  }
  // temp x1, pressure x4, no IIR filter (filter would smear surge), no standby
  bmp.setSampling(Adafruit_BMP280::MODE_NORMAL,
                  Adafruit_BMP280::SAMPLING_X1,
                  Adafruit_BMP280::SAMPLING_X4,
                  Adafruit_BMP280::FILTER_OFF,
                  Adafruit_BMP280::STANDBY_MS_1);

  delay(1000);                       // let the sensor settle
  double sum = 0;
  for (int i = 0; i < AMBIENT_N; i++) {
    sum += bmp.readPressure();
    delay(20);
  }
  ambientPa = (float)(sum / AMBIENT_N);
  Serial.print(F("AMBIENT,"));
  Serial.println(ambientPa, 1);

  pinMode(IR_PIN, INPUT_PULLUP);     // pull-up: a loose/unconnected DO wire reads HIGH instead of floating
  attachInterrupt(digitalPinToInterrupt(IR_PIN), onPulse, CHANGE);
}

void loop() {
  static unsigned long nextMs = 0;
  unsigned long nowMs = millis();
  if (nowMs < nextMs) return;
  nextMs = nowMs + SAMPLE_MS;

  // snapshot the tach accumulators atomically, then reset them
  noInterrupts();
  unsigned long accP = accPeriodUs;
  unsigned int  accN = accCount;
  unsigned long lastP = lastPeriodUs;
  unsigned long lastT = lastPulseUs;
  accPeriodUs = 0;
  accCount = 0;
  interrupts();

  float rpm = 0;
  if (accN > 0) {
    rpm = 60.0e6f * accN / ((float)accP * MARKS_PER_REV);
  } else if (lastP > 0 && (micros() - lastT) < TIMEOUT_US) {
    rpm = 60.0e6f / ((float)lastP * MARKS_PER_REV);   // slow speed: <1 pulse per sample
  }

  float gauge = bmp.readPressure() - ambientPa;

  Serial.print(rpm, 0);
  Serial.print(',');
  Serial.println(gauge, 1);

  // once a second: total accepted IR pulses (Python logger skips this non-numeric line)
  static unsigned long nextPulseMs = 0;
  if (nowMs >= nextPulseMs) {
    nextPulseMs = nowMs + 1000;
    noInterrupts();
    unsigned long tp = totalPulses;
    interrupts();
    Serial.print(F("PULSES,"));
    Serial.println(tp);
  }
}
