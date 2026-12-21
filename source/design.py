from aero import Wing

# Keep the original nose, bay, motor and servo locations. Design the continuous aircraft at 528 mm, independently of the print seams.
def current_wing():
    return Wing(B=264, slope=.44, tip=17, ref=.009, wash=2.2,
                thickness=.115, wide=True)
