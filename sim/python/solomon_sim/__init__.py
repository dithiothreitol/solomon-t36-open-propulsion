"""SOLOMON-T36 Open Propulsion Python physics verification suite."""

from .mars_windows import run_mars_windows
from .p54_mission_sensitivity import run_p54_mission_sensitivity
from .p54_reactor_brayton import run_p54_verification
from .repo_audit import run_repo_audit
from .stage1_plasma import run_stage1
from .stage2_magnets import run_stage2
from .stage3_rf_ppu import run_stage3
from .stage4_thermal import run_stage4
from .stage5_mission import run_stage5
from .stage6_redteam import run_stage6

__all__ = [
    "run_mars_windows",
    "run_p54_mission_sensitivity",
    "run_p54_verification",
    "run_repo_audit",
    "run_stage1",
    "run_stage2",
    "run_stage3",
    "run_stage4",
    "run_stage5",
    "run_stage6",
]
