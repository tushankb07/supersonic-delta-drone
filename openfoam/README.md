# OpenFOAM case

Air without friction flows past half the drone at 10 km and 0° angle of attack. The solver is `rhoCentralFoam`, which is made for shocks.

Made and run with **OpenFOAM v1912** (openfoam.com). Other versions may need small changes.

```
./run.sh narrowed coarse 8 1.3        # shape, mesh, number of cores, Mach number
```

The script makes the mesh, runs the solver and prints the forces. For an angle of attack, put `ALPHA=2` in front. `forces.py` reads the drag from the last step and needs Python with `numpy` and `pyvista`. To look at the flow, open `case.foam` in ParaView.

| Mesh | Cells | Use |
|---|---|---|
| `coarse` | 0.2 million | Quick test. The drag comes out too high |
| `medium` | 0.6 million | All results in `data/openfoam_runs.csv`. About 15 minutes for each run on 2 cores |
| `fine` | Several million | Not run yet with this setup. Needs a bigger computer |

## Setup

- **Outer box:** 22 m long, and 12 m to the side, above and below, so waves reflected from it do not reach the drone.
- **Surfaces:** air slides along them, because there is no friction.
- **Intake:** air leaves at the end of the duct at a set pressure that gives Mach 0.64 there, which is what the engine needs.
- **Tail:** a straight rod replaces the jet and the wake, so there is no base drag in these results.
- **Drag:** pressure on the surfaces plus the change in momentum of the air that goes through the intake.

## Mesh study

![Mesh on the centre plane, with small cells near the drone](../images/openfoam_mesh.png)

`data/openfoam_mesh_study.csv` comes from a separate setup at Mach 1.3, with a smaller outer box and meshes of up to 1.65 million cells. Its medium mesh gives 383 N and this one gives 388 N, so the size of the box matters little.

## A setting to watch

`rhoCentralFoam` reads `rDeltaTSmoothingCoeff` from `controlDict`. If it is in `fvSolution`, it is ignored without a warning and the default of 0.02 is used. The time step in the large outer cells is then about 100 times too small, and the run looks settled when it is not. A pressure recovery above 1 in the intake gave it away.

## Checks and limits

- At Mach 0.8 there should be almost no drag without friction. The run gives 14 N.
- At Mach 0.95 the drag was still falling by 2 to 4 % per 100 iterations at the end. At Mach 1.1 and 1.3 it changed by about 1 % or less.
- `checkMesh` finds one slightly skewed face on the medium mesh (4.08, where the limit is 4).
- Drag falls as the mesh gets finer, so these values are on the high side.
- Without friction there is no boundary layer, so any flow that shocks would separate is not shown.
