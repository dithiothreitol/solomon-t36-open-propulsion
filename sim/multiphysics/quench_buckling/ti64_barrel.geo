// Gmsh 3D geometry script for SOLOMON-T36 40 K Ti-6Al-4V Inter-Coil Compression Barrel
// Generates mesh compatible with ElmerGrid -> elmer_quench_buckling.sif:
//   gmsh -3 ti64_barrel.geo -o ti64_barrel.msh -format msh2
//   ElmerGrid 14 2 ti64_barrel.msh -out ti64_barrel_mesh
//
// Dimensions match verified CAD (cad/verify_cad_geometry.py):
//   R_in = 0.228 m, R_out = 0.234 m (t = 6 mm, R_mean = 0.231 m), L = 0.130 m (z = 1.110..1.240 m)

SetFactory("OpenCASCADE");

R_in = 0.228;
R_out = 0.234;
L_ax = 0.130;

Cylinder(1) = {0, 0, 0, 0, 0, L_ax, R_out};
Cylinder(2) = {0, 0, 0, 0, 0, L_ax, R_in};
BooleanDifference{ Volume{1}; Delete; }{ Volume{2}; Delete; }

// Physical volume and axial end surfaces matching Boundary Condition 1 and 2 in Elmer .sif
Physical Volume("Ti6Al4V_Compression_Barrel_40K", 1) = {1};
s_bot[] = Surface In BoundingBox{-0.25, -0.25, -1e-4, 0.25, 0.25, 1e-4};
s_top[] = Surface In BoundingBox{-0.25, -0.25, L_ax - 1e-4, 0.25, 0.25, L_ax + 1e-4};
Physical Surface("C2_Bobbin_Fixed_End", 1) = {s_bot[]};
Physical Surface("C3_Bobbin_Axial_Load", 2) = {s_top[]};

Mesh.CharacteristicLengthMin = 0.0025;
Mesh.CharacteristicLengthMax = 0.0060;
Mesh.ElementOrder = 2;
