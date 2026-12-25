/*
 * small_actuatorV2_test.ino - bench test for the small_actuatorV2 arm. It moves one joint at a time.
 * Board: Arduino UNO + CNC Shield V3. Wiring: docs/wiring.md
 * Library: AccelStepper by Mike McCauley (Library Manager). Servo comes with the IDE.
 *
 * Serial Monitor: 115200 baud, line ending "Newline".
 *   B 20    base to 20 deg          S 10    shoulder to 10 deg
 *   E 10    elbow to 10 deg         W 10    wrist pitch to 10 deg
 *   R 90    wrist roll servo, 90 = centre
 *   G 75    gripper servo           G       switch between open and closed
 *   T       test: B, S, E, W in turn, +10, -10 and back to 0 deg
 *   X       stop the move that is running
 *   Z       call the present pose zero
 *   D / O   NEMA 17 drivers off / on  (off: the shoulder DROPS, hold the arm)
 *   ?       show the angles
 *
 * There is no homing. Zero is the pose the arm has when the UNO starts, and
 * every reset (opening the Serial Monitor too) makes the present pose zero.
 */
#include <AccelStepper.h>
#include <Servo.h>

const uint8_t EN_PIN = 8, ROLL_PIN = 9, GRIP_PIN = 11;

// Gripper angles come from an earlier arm. Find your own before fitting the fingers.
const int GRIP_OPEN = 60, GRIP_CLOSED = 92;
const int ROLL_MIN = 0, ROLL_MAX = 180;

const float NEMA = 200.0 * 16;   // steps per turn, 1/16 microstepping (jumper on M2 only)
const float BYJ  = 4076.0;       // 28BYJ-48 half steps per turn of its output shaft

AccelStepper base    (AccelStepper::DRIVER, 3, 6);              // Y socket
AccelStepper shoulder(AccelStepper::DRIVER, 2, 5);              // X socket
AccelStepper elbow   (AccelStepper::HALF4WIRE, A0, A2, A1, A3); // pins as IN1, IN3, IN2, IN4
AccelStepper wrist   (AccelStepper::HALF4WIRE, 4, 12, 7, 13);   // pins as IN1, IN3, IN2, IN4
Servo roll, grip;

struct Joint {
  char key;
  AccelStepper &m;
  float stepsPerDeg;
  float speed;      // deg/s
  float accel;      // deg/s^2
  float limit;      // furthest angle from zero, both ways (deg)
  bool  coilsOff;   // switch the coils off after a move (28BYJ-48 runs hot otherwise)
};

Joint joints[] = {
  // key motor     steps per degree    speed accel limit
  { 'B', base,     NEMA * 4.8 / 360,   20,   30,   90, false },  // planetary 4.8:1
  { 'S', shoulder, NEMA * 3.0 / 360,   15,   20,   30, false },  // belt 3:1
  { 'E', elbow,    BYJ  * 4.0 / 360,   12,   20,   30, true  },  // belt 4:1
  { 'W', wrist,    BYJ  * 1.0 / 360,   30,   40,   30, true  },  // direct
};

char line[16];
uint8_t len = 0;
int gripNow = GRIP_CLOSED;

void status() {
  for (Joint &j : joints) {
    Serial.print(j.key); Serial.print(' ');
    Serial.print(j.m.currentPosition() / j.stepsPerDeg, 1); Serial.print(F("  "));
  }
  Serial.println(digitalRead(EN_PIN) ? F("NEMA off") : F("NEMA on"));
}

// Moves one joint and waits for it. Returns false if X stopped the move.
bool moveTo(Joint &j, float deg) {
  bool ok = true;
  deg = constrain(deg, -j.limit, j.limit);
  Serial.print(F("-> ")); Serial.print(j.key); Serial.print(' '); Serial.println(deg, 1);
  if (j.coilsOff) j.m.enableOutputs();
  j.m.moveTo(lround(deg * j.stepsPerDeg));
  while (j.m.run()) {
    if (ok && Serial.available() && toupper(Serial.read()) == 'X') {
      j.m.stop();                                   // slows down, then stops
      ok = false;
      Serial.println(F("STOP"));
    }
  }
  if (j.coilsOff) { delay(100); j.m.disableOutputs(); }   // let the last step settle
  return ok;
}

void test() {
  for (Joint &j : joints) {
    float start = j.m.currentPosition() / j.stepsPerDeg;
    if (fabs(start) > 0.1) { Serial.println(F("Send every joint to 0 first")); return; }
  }
  for (Joint &j : joints)
    if (!moveTo(j, 10) || !moveTo(j, -10) || !moveTo(j, 0)) return;
  Serial.println(F("Test done"));
}

// A servo gets its signal at its first command, so nothing jumps at power-on.
void servoTo(Servo &s, uint8_t pin, int deg) {
  s.write(deg);
  if (!s.attached()) s.attach(pin);
  Serial.print(F("-> servo ")); Serial.println(deg);
}

void command(char *text) {
  char key = toupper(text[0]);
  char *end;
  float value = strtod(text + 1, &end);
  bool hasValue = end != text + 1;

  for (Joint &j : joints) {
    if (key != j.key) continue;
    if (hasValue) { moveTo(j, value); status(); }
    else Serial.println(F("Give an angle, for example B 20"));
    return;
  }
  switch (key) {
    case 'R':
      if (hasValue) servoTo(roll, ROLL_PIN, constrain((int)value, ROLL_MIN, ROLL_MAX));
      else Serial.println(F("Give an angle, for example R 90"));
      break;
    case 'G':
      if (hasValue) gripNow = constrain((int)value, GRIP_OPEN, GRIP_CLOSED);
      else gripNow = (gripNow == GRIP_OPEN) ? GRIP_CLOSED : GRIP_OPEN;
      servoTo(grip, GRIP_PIN, gripNow);
      break;
    case 'T': test(); status(); break;
    case 'X': break;                                // nothing is moving
    case 'Z': for (Joint &j : joints) j.m.setCurrentPosition(0); status(); break;
    case 'D': digitalWrite(EN_PIN, HIGH); status(); break;
    case 'O': digitalWrite(EN_PIN, LOW);  status(); break;
    case '?': status(); break;
    default:  Serial.println(F("Commands: B S E W R G T X Z D O ?"));
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(EN_PIN, OUTPUT);
  digitalWrite(EN_PIN, LOW);                        // LOW = NEMA 17 drivers on
  for (Joint &j : joints) {
    j.m.setMinPulseWidth(3);                        // DRV8825 needs at least 1.9 us
    j.m.setMaxSpeed(j.speed * j.stepsPerDeg);
    j.m.setAcceleration(j.accel * j.stepsPerDeg);
    if (j.coilsOff) j.m.disableOutputs();           // AccelStepper switches them on at start
  }
  // If a NEMA 17 turns the wrong way:
  // base.setPinsInverted(true);  shoulder.setPinsInverted(true);
  Serial.println(F("small_actuatorV2 ready. ? shows the angles"));
  status();
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (len) { line[len] = 0; len = 0; command(line); }
    } else if (len < sizeof(line) - 1) {
      line[len++] = c;
    }
  }
}
