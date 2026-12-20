from aero import Wing

# Keep the original nose, bay, motor and servo locations. Lengthen only the
# outer panels and extend the center seam one millimeter per side.
def current_wing():
    return Wing(B=284, slope=.44, tip=17, ref=.009, wash=2.2,
                thickness=.115, wide=True)
