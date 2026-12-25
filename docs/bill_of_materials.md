# Bill of materials

Printed parts are in `cad/stl/`.

| Part | Specification | Qty | Used for |
|---|---|---|---|
| NEMA 17 stepper | 42BYGH603, 0.52 N·m holding, 5 mm shaft | 2 | Base, shoulder |
| 28BYJ-48 stepper | 5 V, geared | 2 | Elbow, wrist pitch |
| MG90 / MG90S servo | Metal gear | 2 | Wrist roll, gripper |
| AS5600 encoder board | With 6 x 2.5 mm diametric magnet | 1 | Shoulder position |
| Microswitch | Mini SPDT, about 20 x 10 x 6.4 mm | 2 | Homing, elbow and wrist |
| Ball bearing 625ZZ | 5 x 16 x 5 mm | 4 | Shoulder (2), elbow, turntable |
| GT2 pulley | 20T and 60T, 5 mm bore, 6 mm belt | 1 each | Shoulder |
| GT2 pulley | 12T and 48T, 5 mm bore, 6 mm belt | 1 each | Elbow |
| GT2 closed belt | 220 mm | 1 | Shoulder |
| GT2 closed belt | 160 mm | 1 | Elbow |
| M5 threaded rod | 47 mm and 79 mm | 1 each | Shoulder and elbow shafts |
| M5 nut | ISO 4032 | 2 | Elbow shaft |
| M3 socket head screw | x6 (6), x8 (12), x10 (12), x20 (1), x25 (2), x30 (1) | 34 | Motors, base, covers |
| M3 set screw | x4 and x6 | 1 each | Wrist bracket, L1 hub |
| M3 nylock nut | ISO 10511 | 1 | Finger pivot |
| M2 screw | x8 (6), x12 (4) | 10 | Servos, encoder, microswitches |
| M2 nut | ISO 4032 | 4 | Servos |

## Electronics

| Part | Specification | Qty | Used for |
|---|---|---|---|
| Arduino UNO | ATmega328P | 1 | Runs the test program |
| CNC Shield V3 | For Arduino UNO | 1 | Holds the two DRV8825, brings out the pins |
| DRV8825 driver | With heatsink | 2 | Base and shoulder NEMA 17 |
| ULN2003 board | For 28BYJ-48 | 2 | Elbow and wrist pitch |
| Power supply | 12 V, 5 A | 1 | CNC shield and buck converter |
| Buck converter | 12 V to 5 V, 3 A or more | 1 | 28BYJ-48 motors and servos |
| Electrolytic capacitor | 470 µF, 16 V or more | 1 | Across the 5 V rail, near the servos |
| Jumper cap | 2.54 mm | 2 | M2 under the X and Y sockets (1/16 step) |
| Dupont wires | Female to female | about 20 | ULN2003 and servo signals |

Connections: [wiring.md](wiring.md)

This list follows the design notes. Check the quantities against the CAD before ordering.
