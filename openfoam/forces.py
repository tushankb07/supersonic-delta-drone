# Reads the last step of an OpenFOAM run and prints wave drag, lift and intake pressure recovery.
# usage: python forces.py runs/narrowed_medium_M1.3 1.3 [angle of attack in degrees]
import sys
import numpy as np
import pyvista as pv

case, mach = sys.argv[1], float(sys.argv[2])
angle = np.radians(float(sys.argv[3])) if len(sys.argv) > 3 else 0
p_air, T_air, R = 26436, 223.15, 287.05                 # air at 10 km
speed = mach * np.sqrt(1.4 * R * T_air)

# Open the case
open(case + "/case.foam", "w").close()
reader = pv.POpenFOAMReader(case + "/case.foam")
reader.case_type = "decomposed"
reader.cell_to_point_creation = False
reader.enable_all_patch_arrays()
reader.set_active_time_value(reader.time_values[-1])
surfaces = reader.read()["boundary"]

# Pressure force on the walls = sum of (pressure - air pressure) x area x direction
force = np.zeros(3)
for name in ("fuselage", "lifting", "intake", "duct"):
    wall = surfaces[name].compute_normals(auto_orient_normals=False, consistent_normals=False).compute_cell_sizes()
    push = (wall.cell_data["p"] - p_air) * wall.cell_data["Area"]
    force += 2 * (push[:, None] * wall.cell_data["Normals"]).sum(axis=0)      # x 2 because only half is modelled

# The air going through the intake also changes momentum, so its share is added
out = surfaces["ductExit"].compute_cell_sizes()
p, T, U, area = (out.cell_data[k] for k in ("p", "T", "U", "Area"))
flow = p / (R * T) * U[:, 0] * area                     # kg/s through each face
force[0] += 2 * np.sum((p - p_air) * area + flow * U[:, 0]) - 2 * flow.sum() * speed * np.cos(angle)

drag = force[0] * np.cos(angle) + force[2] * np.sin(angle)
lift = force[2] * np.cos(angle) - force[0] * np.sin(angle)
total_pressure = p * (1 + 0.2 * (U**2).sum(axis=1) / (1.4 * R * T))**3.5
recovery = np.average(total_pressure, weights=flow) / (p_air * (1 + 0.2 * mach**2)**3.5)
print(f"Wave drag {drag:.1f} N, lift {lift:.1f} N, pressure recovery {recovery:.3f}")
