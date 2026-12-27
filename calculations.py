# Hand calculations for the drone at Mach 1.3 and 10 km.
# Needs only Python. Run:  python calculations.py
from math import asin, cos, degrees, pi, radians

# ---- Flight condition ----
M = 1.3                      # Mach number
rho = 0.4127                 # air density at 10 km, kg/m3
a = 299.5                    # speed of sound at 10 km, m/s
V = M * a                    # speed, m/s
q = 0.5 * rho * V**2         # dynamic pressure, Pa
print(f"Speed {V:.0f} m/s, dynamic pressure {q/1000:.1f} kPa")

# ---- Drone ----
S = 1.20                     # wing area, m2
chord = 0.745                # mean chord, m
L = 4.30                     # length, m
A_max = 0.0823               # largest cross-section area, m2 (from OpenVSP)
A_max_plain = 0.0921         # the same without the narrowed fuselage
S_wet = 6.07                 # surface area, m2 (from OpenVSP)
mass = 161                   # kg, with 28 kg of fuel left
x_cg = 2.161                 # centre of gravity with full fuel, m from the nose

# ---- Wing sweep: is the leading edge inside the Mach cone? ----
mach_angle = degrees(asin(1 / M))
M_normal = M * cos(radians(45))
print(f"Mach angle {mach_angle:.1f} deg, Mach number normal to the 45 deg edge {M_normal:.2f}")

# ---- Intake: pressure kept through one normal shock ----
recovery = (2.4*M**2 / (2 + 0.4*M**2))**3.5 * (2.4 / (2.8*M**2 - 0.4))**2.5
print(f"Intake pressure recovery {100*recovery:.1f} %")

# ---- Lift needed: lift = weight ----
W = mass * 9.81
CL = W / (q * S)
print(f"Lift coefficient needed {CL:.3f}")

# ---- Drag ----
# Wave drag: 2 x the ideal (Sears-Haack) body. Textbooks give a factor of 1.8 to 2.2.
wave = 2.0 * (9*pi/2) * (A_max / L)**2 * q
wave_plain = 2.0 * (9*pi/2) * (A_max_plain / L)**2 * q
friction = 0.0024 * S_wet * q          # turbulent friction coefficient x surface area
base_and_gaps = 90                     # allowance, N
lift_slope = 0.1492 / radians(2)       # VSPAERO: CL is 0.1492 at 2 deg
drag_from_lift = CL**2 / lift_slope * q * S
drag = wave + friction + base_and_gaps + drag_from_lift
print(f"Drag: wave {wave:.0f} + friction {friction:.0f} + base and gaps {base_and_gaps}"
      f" + lift {drag_from_lift:.0f} = {drag:.0f} N")
print(f"Wave drag saved by narrowing the fuselage {wave_plain - wave:.0f} N")

thrust = 1165                          # estimate for an assumed small turbojet, N
print(f"Spare thrust {thrust - drag:.0f} N, lift/drag {W/drag:.1f}")

# ---- Stability: is the neutral point behind the centre of gravity? ----
# Lift slope (per rad) and position (m) of the nose and the intake, from slender-body theory
nose, x_nose = 0.095, 0.864
intake, x_intake = 0.024, 1.75
for mach, CL_2deg, Cm_0, Cm_2deg in ((0.2, 0.1088, 0.0011, -0.0170),       # wing and fin, from VSPAERO
                                     (0.8, 0.1293, 0.0011, -0.0228),
                                     (1.3, 0.1492, 0.0011, -0.0459)):
    wing = CL_2deg / radians(2)
    x_wing = x_cg - (Cm_2deg - Cm_0) / CL_2deg * chord
    x_np = (wing*x_wing + nose*x_nose + intake*x_intake) / (wing + nose + intake)
    print(f"Mach {mach}: neutral point {x_np:.2f} m, static margin {100*(x_np - x_cg)/chord:.0f} %")
