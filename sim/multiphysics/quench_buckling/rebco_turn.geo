// Gmsh 1D/3D turn geometry script for SOLOMON-T36 40 K REBCO + 200 um OFHC Cu Quench Transient
// Generates mesh compatible with ElmerGrid -> elmer_quench_transient.sif:
//   gmsh -1 rebco_turn.geo -o rebco_turn.msh -format msh2
//   ElmerGrid 14 2 rebco_turn.msh -out rebco_turn_mesh
//
// Half-length symmetry domain x in [0, 1.20] m matching solver_quench_buckling.py (96 segments)

L_half = 1.20;
lc = 0.0125;

Point(1) = {0.0, 0.0, 0.0, lc};
Point(2) = {L_half, 0.0, 0.0, lc};
Line(1) = {1, 2};

Physical Curve("REBCO_Cu_Composite_Turn", 1) = {1};
Physical Point("Symmetry_Hotspot_Center", 1) = {1};
Physical Point("Insulated_Far_End", 2) = {2};
