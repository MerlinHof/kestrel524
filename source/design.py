"""Canonical geometry, print envelope and reference hardware. Lengths are mm."""

TARGET_CG_MM = 84.5
BELLY_Z_MM = -13.0
PRINT_ENVELOPE_MM = (180, 180, 180)
# Manufacturing only; never used by the aerodynamic model.
PRINT_WALL_MM = 0.42
SEAM_CAP_MM = 0.25  # Bed-parallel end faces and dowel diaphragms only.
HINGE_FACE_MM = PRINT_WALL_MM  # Normal to the fixed-wing hinge recess.
DOWEL_BORE_DEPTH_MM = 23.0  # Per side of each seam.
DOWEL_COLLAR_DEPTH_MM = DOWEL_BORE_DEPTH_MM + 2.0
DOWEL_COUPON_DEPTH_MM = DOWEL_COLLAR_DEPTH_MM + 1.0
DOWEL_DIAPHRAGM_MM = DOWEL_COLLAR_DEPTH_MM - SEAM_CAP_MM / 2
DOWEL_PIN_HALF_MM = 20.0
HINGE_PIN_INSERT_MM = 7.0
HINGE_PIN_RADIUS_MM = 1.0
HINGE_BORE_RADIUS_MM = 1.22
HINGE_NOSE_RADIUS_MM = 2.65
HINGE_CLEARANCE_MM = 0.40
AIRFRAME_STEMS = ("right_panel", "right_center", "left_center", "left_panel")

def print_seams(half_span):
    return (-half_span / 2, 0.0, half_span / 2)


WING_PARAMETERS = dict(
    B=310, R=53, slope=0.30, taper=0.22, dih=1.5, tip=23, ref=0.009,
    wash=1.6, elevon_end=267,
    thickness=0.115, wide=True, revised=True,
)

# EMAX ES9051 digital manufacturer drawing (EMX-SV-0272-DES-1).
# The drawing dimensions body, flange and axial height. Spline position
# and diameter are approximate visual estimates; fit the physical coupon.
SERVO_CASE_MM = (19.76, 19.70, 8.34)  # X, Y, Z in installed orientation
SERVO_CENTER_X = 97.8
SERVO_BASE_Y = 53.40
SERVO_EAR_WIDTH_MM = 28.0
SERVO_EAR_HOLE_PITCH_MM = 23.50
SERVO_EAR_Y_MM = (14.70, 16.0)  # drawing lower face, conservative upper relief
SERVO_CASE_LOW_Z_MM = -2.17
SERVO_OUTPUT_X = SERVO_CENTER_X + 4.3  # visually scaled reference; measure sample
SERVO_SHAFT_TIP_FROM_BASE_MM = 22.85
ARM_PIVOT = (SERVO_OUTPUT_X, 78.1, 2.0)
ARM_RADIUS_MM = 13.0
ARM_BALL = (*ARM_PIVOT[:2], ARM_PIVOT[2] + ARM_RADIUS_MM)

# Bounds are x/X, y/Y, z/Z, as in the CAD box constructor. These are
# clearance gauges rather than vendor-certified fit guarantees.
HARDWARE_BOXES = {
    "pack": (25.87, 71.87, -38.55, 37.45, -11, 12.5),
    "camera": (4.5, 18.5, -7, 7, -6, 8),
    "receiver": (73.8, 88.8, 9, 35, -11, -3),
    "esc": (89, 107, -15, 15, -11, -2),
}
# Modeled masses and explicitly documented CG assumptions, not measurements.
HARDWARE_BUDGET = {
    "2S": (160, round(sum(HARDWARE_BOXES["pack"][:2]) / 2, 2)),
    "motor and prop": (17, 173),
    "ESC and BEC": (8, 98),
    "servo pair": (8.2, SERVO_CENTER_X),
    "camera": (5, sum(HARDWARE_BOXES["camera"][:2]) / 2),
    "receiver": (4, 81.3),
    "consumables, retention and wiring": (20, 100),
}


def current_wing():
    # Keep basic mass/geometry configuration importable without scipy.
    from aero import Wing

    return Wing(**WING_PARAMETERS)
