from aero import Wing


def current_wing():
    return Wing(
        B=264,
        R=53,
        slope=0.45,
        tip=14,
        ref=0.009,
        wash=2.2,
        thickness=0.115,
        wide=True,
        revised=True,
    )
