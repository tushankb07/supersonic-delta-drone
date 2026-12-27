#!/bin/bash
# Runs the drone in OpenFOAM at one or more Mach numbers at 10 km.
#
#   ./run.sh <narrowed|plain> <coarse|medium|fine> <cores> <Mach> [<Mach> ...]
#   e.g.  ./run.sh narrowed coarse 8 1.3
#
# The mesh is made once. Each Mach number then gets its own folder and starts from scratch.
# The results in ../data/openfoam_runs.csv came from:
#
#   ./run.sh narrowed medium 2 1.3 1.1 0.95 0.8
#   ./run.sh plain medium 2 1.3 1.1 0.95
#   ALPHA=2 ./run.sh narrowed medium 2 1.3        # angle of attack, degrees
set -e
cd "$(dirname "$0")"; ROOT=$PWD
SHAPE=${1:-narrowed}; MESH=${2:-coarse}; CORES=${3:-2}; shift 3 || true
MACHS=${*:-1.3}
STEPS=${STEPS:-900}                         # iterations, in hundreds
ALPHA=${ALPHA:-0}
MPI="mpirun -np $CORES"
MESHED=$ROOT/runs/${SHAPE}_$MESH

# Air at 10 km, and the back pressure in the intake for this Mach number.
# The back pressure gives Mach 0.64 at the end of the duct, which is what the engine needs.
conditions() { awk -v M="$1" -v A="$ALPHA" 'BEGIN {
    p = 26436; T = 223.15; U = M*sqrt(1.4*287.05*T); p0 = p*(1+0.2*M*M)^3.5
    if (M > 1) p0 *= (2.4*M*M/(2+0.4*M*M))^3.5 * (2.4/(2.8*M*M-0.4))^2.5
    A *= atan2(0,-1)/180
    printf "// Mach %s at 10 km\npInf   %g;\nTInf   %g;\nUInf   (%.2f 0 %.3f);\npExit  %.0f;\n", M, p, T, U*cos(A), U*sin(A), 0.7587*p0
    Td = T*(1+0.2*M*M)/1.0819
    printf "// Air inside the duct at the start\nTduct  %.1f;\nUduct  (%.1f 0 0);\n", Td, 0.64*sqrt(1.4*287.05*Td) }'; }

if [ ! -f "$MESHED/log.checkMesh" ]; then
    echo "== Making the $MESH mesh for the $SHAPE fuselage"
    mkdir -p runs; cp -r case "$MESHED"; cd "$MESHED"
    mv "constant/triSurface/drone_$SHAPE.stl" constant/triSurface/drone.stl
    rm -f constant/triSurface/drone_*.stl
    cp "$ROOT/mesh_levels/$MESH" system/meshLevels
    sed -i "s/^numberOfSubdomains.*/numberOfSubdomains  $CORES;/; s/n (1 1 [0-9]*)/n (1 1 $CORES)/" system/decomposeParDict
    conditions 1.3 > constant/conditions
    blockMesh > log.blockMesh
    surfaceFeatureExtract > log.surfaceFeatureExtract
    decomposePar > log.decomposePar
    $MPI snappyHexMesh -overwrite -parallel > log.snappyHexMesh
    $MPI checkMesh -parallel > log.checkMesh
    grep -E "^ *cells:|skewness|Mesh OK" log.checkMesh
fi

for M in $MACHS; do
    RUN=${MESHED}_M$M; [ "$ALPHA" = 0 ] || RUN=${RUN}_${ALPHA}deg
    echo "== Mach $M, $ALPHA deg"
    rm -rf "$RUN"; cp -r "$MESHED" "$RUN"; cd "$RUN"; rm -f log.*
    conditions "$M" > constant/conditions
    for d in processor*; do rm -rf "$d"/[0-9]*; cp -r 0.orig "$d/0"; done
    sed -i -E "s/^endTime .*/endTime            $STEPS;/" system/controlDict
    $MPI setFields -parallel > log.setFields
    $MPI rhoCentralFoam -parallel > log.rhoCentralFoam
    tail -n 6 log.rhoCentralFoam | grep ExecutionTime || true
    python3 "$ROOT/forces.py" . "$M" "$ALPHA" || echo "forces.py needs Python with numpy and pyvista"
done
