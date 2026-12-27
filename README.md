# Supersonic delta-wing drone

Conceptual design and aerodynamic study of a small target drone that flies at **Mach 1.3 at 10 km**. The shape is built in OpenVSP, the lift comes from VSPAERO, and the wave drag is worked out by hand and checked in OpenFOAM.

<p align="center"><img src="images/drone_spin.gif" width="720" alt="The drone turning round, showing the delta wing, single fin and belly intake"></p>

| | |
|---|---|
| Length, span | 4.30 m, 1.94 m |
| Wing | 45° delta, 1.20 m², NACA 65A003 (3 % thick) |
| Launch mass | 178 kg, with 45 kg of fuel |
| Drag at Mach 1.3 | 885 N |
| Thrust at Mach 1.3 | 1,165 N (estimate), about 30 % to spare |
| Static margin | 11 % at Mach 0.2, 27 % at Mach 1.3 |

## Narrowing the fuselage saves 14 to 21 % of the wave drag

Wave drag depends on how smoothly the total cross-section area changes along the body. The wing adds area, so the fuselage is narrowed beside it. This is the **area rule**. Both fuselages below hold almost the same volume.

<p align="center"><img src="images/area_rule.png" width="620" alt="Cross-section area along the length. The narrowed fuselage has a lower peak, 823 against 921 square centimetres"></p>

Both shapes were run in OpenFOAM without friction. The narrowed one has less drag at every speed where both were tested.

<p align="center"><img src="images/transonic_wave_drag.png" width="620" alt="Drag without friction against Mach number for both fuselages"></p>

| Mach | Plain | Narrowed | Saved |
|---|---|---|---|
| 0.95 | 167 N | 133 N | 34 N (21 %) |
| 1.1 | 321 N | 275 N | 46 N (14 %) |
| 1.3 | 457 N | 388 N | 68 N (15 %) |

The hand formula predicts a saving of 82 N at Mach 1.3. The Mach 0.95 values are the least certain, because those runs had not fully settled.

## The flow changes completely through Mach 1

<p align="center"><img src="images/openfoam_mach_number.png" width="720" alt="Local Mach number on the centre plane at Mach 0.95, 1.1 and 1.3"></p>

At Mach 0.95 only small pockets of air are supersonic. At Mach 1.1 and 1.3 there are shocks from the nose, intake, fin and tail. The blue area is air slowed by the shock at the intake lip.

## Hand calculations and CFD agree fairly well

| At Mach 1.3 | Hand formula or VSPAERO | OpenFOAM | Difference |
|---|---|---|---|
| Wave drag | 324 N | 350 N (finest mesh) | 8 % |
| Intake pressure recovery | 97.9 % | 97.5 to 97.9 % | under 1 % |
| Lift slope of the whole drone | 4.39 per radian | 3.88 per radian | 12 % |
| Neutral point | 2.36 m from the nose | 2.39 m | 1 % of length |

<p align="center"><img src="images/mesh_study.png" width="620" alt="Wave drag falls from 422 to 383 to 350 N as the mesh gets finer"></p>

The drag still falls as the mesh gets finer, so 350 N is probably a little high. As another check, there should be almost no drag at Mach 0.8 without friction, and OpenFOAM gives 14 N.

## Drag at Mach 1.3

| Part | Drag | How it was found |
|---|---|---|
| Skin friction | 456 N | Friction coefficient × surface area from OpenVSP |
| Wave drag | 324 N | Twice the ideal body of the same length and area |
| Base and small gaps | 90 N | Allowance |
| Drag due to lift | 16 N | VSPAERO lift slope |
| **Total** | **885 N** | |

## Why it looks like this

- **45° delta wing.** At Mach 1.3 the Mach cone has a half angle of 50.3°. The leading edge lies inside it, so the air normal to the edge is only at Mach 0.92 and wave drag stays low.
- **Thin symmetric aerofoil.** Wave drag of a wing grows with thickness squared. No camber is needed, because the lift coefficient is only 0.042.
- **Simple intake.** One normal shock at a sharp lip loses 2 % of the pressure at Mach 1.3, so a ramp is not worth the weight.
- **Gap above the intake.** It keeps slow air near the fuselage out of the engine.

## Files

| File or folder | Contents |
|---|---|
| [`calculations.py`](calculations.py) | The hand calculations, step by step. Run it with `python calculations.py` |
| [`openvsp/`](openvsp/README.md) | The 3D model, its main dimensions and the VSPAERO settings |
| [`openfoam/`](openfoam/README.md) | The CFD case and how to run it |
| `data/` | Results from VSPAERO and OpenFOAM |

<p align="center"><img src="images/openvsp_model.png" width="620" alt="The model open in OpenVSP"></p>

## Limits

- The engine is assumed, and its thrust is an estimate. Most small turbojets are made for speeds below Mach 1.
- The CFD has no friction, so it does not show how shocks affect the boundary layer.
- At 0° the CFD shows a downward force, probably from the belly intake. It is about 260 N at Mach 1.3 and 850 N at Mach 0.95, which is half the weight. A little more angle of attack makes up for it.
- Masses are estimates, and the strength of the 3 % thick wing has not been checked.

## Next steps

- CFD with friction at Mach 1.3
- A finer mesh, to see where the wave drag settles
- Strength check of the wing

## Tools

OpenVSP 3.57.1 with VSPAERO, OpenFOAM v1912, and Python for the hand calculations and graphs.

## Licence

[MIT](LICENSE)
