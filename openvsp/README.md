# OpenVSP model

Open `drone.vsp3` in OpenVSP 3.57 or newer. All lengths are in metres.

| Part | Main dimensions |
|---|---|
| Fuselage | 4.30 long. Diameter 0.270 ahead of the wing, 0.246 at the waist, 0.324 at the engine, 0.170 at the tail |
| Wing | Starts 1.70 from the nose. Root chord 1.103, tip chord 0.132, half span 0.971, sweep 45° |
| Fin | Starts 3.20 from the nose. Span 0.53, root chord 0.78, tip chord 0.30, sweep 50° |
| Intake | Lip 1.75 from the nose. Opening 0.172 × 0.094, 0.025 below the fuselage |
| Wedge | In the gap above the intake |

The wing and fin use a NACA 65A aerofoil, 3 % thick.

## VSPAERO settings

Only the wing and fin are solved, as thin surfaces.

| Setting | Value |
|---|---|
| Reference area, span, chord | 1.20, 1.942, 0.745 |
| Moment reference position | x = 2.161, the centre of gravity with full fuel |
| Mach | 0.2, 0.8 and 1.3 |
| Angle of attack | 0°, 1° and 2° |

The results are in `data/vspaero.csv`.

![Lift and pitching moment at Mach 1.3](../images/lift_and_moment.png)
