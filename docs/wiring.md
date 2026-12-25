# Wiring

An Arduino UNO with a CNC Shield V3 drives all six motors. The sketch is [firmware/small_actuatorV2_test/small_actuatorV2_test.ino](../firmware/small_actuatorV2_test/small_actuatorV2_test.ino).

![Wiring overview](../media/wiring.png)

## Pins

| Joint | Driver | UNO pins | Where on the shield |
|---|---|---|---|
| Shoulder, NEMA 17 | DRV8825, X socket | STEP D2, DIR D5 | X socket |
| Base, NEMA 17 | DRV8825, Y socket | STEP D3, DIR D6 | Y socket |
| Both NEMA 17 | Enable, LOW = on | D8 | EN, already wired on the shield |
| Elbow, 28BYJ-48 | ULN2003 #1, IN1 to IN4 | A0, A1, A2, A3 | Abort, Hold, Resume, CoolEn |
| Wrist pitch, 28BYJ-48 | ULN2003 #2, IN1 to IN4 | D4, D7, D12, D13 | Z.STEP, Z.DIR, SpnEn, SpnDir |
| Wrist roll, MG90 servo | None | D9 | X end stop, signal pin |
| Gripper, MG90 servo | None | D11 | Z end stop, signal pin |

Not used by the test program:

- **D10** (Y end stop) is the only free digital pin. The two homing switches can share it, wired in parallel to GND, if the joints are homed one at a time.
- **A4 and A5** (SDA, SCL) are kept for the AS5600 encoder.
- **D0 and D1** are the USB serial port.

## Prepare the shield

Do this with all power off.

1. Leave the **Z and A sockets empty**. Their pins drive ULN2003 #2.
2. Remove every jumper from the block that selects the A axis.
3. Put one jumper on **M2** under the X socket and one under the Y socket. M2 alone gives 1/16 step on a DRV8825.
4. Fit the two DRV8825 so that the EN pin of the module meets the EN pin of the shield. Go by the pin names, not by the position of the trimmer. A driver the wrong way round burns.
5. Do not use the E-STOP header. It is tied to the UNO reset.

Pin colours differ between shield copies. Check each signal pin against the UNO pin with a multimeter in continuity mode.

## Power

- **12 V** goes to the screw terminal of the shield. The shield has no protection against reversed polarity, so measure the wires first.
- **5 V** for the two ULN2003 boards and the two servos comes from the buck converter, not from the UNO.
- **All grounds are joined:** 12 V supply, buck converter, shield, ULN2003 boards and servos.
- Put the 470 µF capacitor across the 5 V rail with its minus stripe on GND.
- Never plug in or unplug a motor while the 12 V is on. It can destroy the driver.

## Set the motor current

With the drivers fitted and the NEMA 17 motors **not** connected:

1. Limit the 12 V supply to about 0.3 A if it allows it, then switch on.
2. Measure the voltage between the trimmer of the driver and GND, and set it to about **0.58 V**.
3. Switch off and repeat for the second driver.

On modules with 0.1 Ω sense resistors (marked R100) the current is 2 x Vref, so 0.58 V gives about 1.16 A. Check the resistors on yours. If a motor or driver gets too hot to touch, go down to 0.50 V.

## First test

1. Install **AccelStepper** (Mike McCauley) from the Library Manager and upload the sketch.
2. Start with the motors on the bench, not in the arm. Connect one motor at a time, with the power off.
3. Open the Serial Monitor at **115200 baud**, line ending **Newline**, and send `?`.
4. Send `B 10`, `B 0`, `S 10`, `S 0`, `E 10`, `E 0`, `W 10`, `W 0`. If a NEMA 17 turns the wrong way, uncomment its `setPinsInverted` line.
5. Send `R 90` before you fit the wrist roll servo horn, so that it sits at the centre of its travel. Find the open and closed angles of the gripper with the fingers off, and write them in `GRIP_OPEN` and `GRIP_CLOSED`.
6. Assemble the arm, place it by hand well away from its end stops, power it and send `T`. Each stepper joint moves by 10° both ways and returns.

| Command | Action |
|---|---|
| `B 20`, `S 10`, `E 10`, `W 10` | Move base, shoulder, elbow or wrist pitch to that angle |
| `R 90` | Wrist roll servo, 0 to 180 |
| `G`, `G 75` | Open or close the gripper, or go to an angle |
| `T` | Test all four stepper joints in turn |
| `X` | Stop the move that is running |
| `Z` | Make the present pose zero |
| `D`, `O` | NEMA 17 drivers off, on |
| `?` | Show the angles |

- **There is no homing.** Angles count from the pose at power-on, and every reset starts again from zero. Opening the Serial Monitor resets the UNO.
- The sketch limits the base to ±90° and the other joints to ±30° from that pose. The limits do not know where the real end stops are.
- `D` lets the shoulder drop. Hold the arm first.
- In an emergency, cut the 12 V and hold the arm. `X` only stops the steppers, with a short ramp.
- The 28BYJ-48 coils switch off after each move to keep the motors cool, so only the motor's own gearbox holds those joints at rest.
- The wrist pitch motor may twitch at reset, because D13 blinks while the UNO starts.
