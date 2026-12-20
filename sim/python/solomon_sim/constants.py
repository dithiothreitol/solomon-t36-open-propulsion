"""Physical constants and locked baseline geometry for SOLOMON-T36 and SOLOMON-15."""

import math
from dataclasses import dataclass

PI = math.pi
MU0 = 4.0 * PI * 1.0e-7
EPS0 = 8.8541878e-12
C0 = 2.99792458e8
QE = 1.602176634e-19
ME = 9.1093837e-31
M_AR = 39.948 * 1.6605390666e-27
G0 = 9.80665
SIGMA_SB = 5.67e-8

# Solar system gravitational constants
MU_SUN = 1.3271244e20
AU_M = 1.495978707e11
MU_MARS = 4.282837e13
R_MARS = 3389.5e3


@dataclass(frozen=True)
class SolenoidCoil:
    """Axisymmetric finite-thickness solenoid specification."""

    name: str
    zc: float
    length: float
    r1: float
    r2: float
    ni: float
    i_op: float = 600.0

    @property
    def turns(self) -> int:
        return round(self.ni / self.i_op)

    @property
    def r_avg(self) -> float:
        return 0.5 * (self.r1 + self.r2)


# Stage 1 reference coil envelope (matches sim/stage1_plasma_bfield.ps1)
STAGE1_COILS = (
    SolenoidCoil("C1_Helicon", zc=0.35, length=0.56, r1=0.22, r2=0.255, ni=255000.0),
    SolenoidCoil("C2_Choke", zc=0.95, length=0.32, r1=0.18, r2=0.245, ni=1400000.0),
    SolenoidCoil("C3_ICRH", zc=1.52, length=0.56, r1=0.23, r2=0.285, ni=920000.0),
    SolenoidCoil("C4_Nozzle", zc=2.12, length=0.24, r1=0.34, r2=0.380, ni=260000.0),
)

# Stage 2 refined 600 A 2-in-hand REBCO + 200 um Cu winding envelope (matches sim/stage2_magnets_cryo.ps1)
STAGE2_COILS = (
    SolenoidCoil("C1_Helicon", zc=0.35, length=0.56, r1=0.22, r2=0.240, ni=255000.0, i_op=600.0),
    SolenoidCoil("C2_Choke", zc=0.95, length=0.32, r1=0.18, r2=0.235, ni=1400000.0, i_op=600.0),
    SolenoidCoil("C3_ICRH", zc=1.52, length=0.56, r1=0.23, r2=0.260, ni=920000.0, i_op=600.0),
    SolenoidCoil("C4_Nozzle", zc=2.12, length=0.24, r1=0.34, r2=0.365, ni=260000.0, i_op=600.0),
)
