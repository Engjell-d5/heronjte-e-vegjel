# Pufi, the little green dragon. Chibi proportions, ~30 cm tall, facing -y, standing on z=0.
G = asset.palette.add("#5BBE6B", name="green")
GD = asset.palette.add("#3E9A55", name="green-dark")
CR = asset.palette.add("#FFE9B0", name="belly")
YL = asset.palette.add("#FFC83D", name="horn")
OR = asset.palette.add("#FF8A3D", name="spike")
WH = asset.palette.add("#FFFFFF", name="eye-white")
BK = asset.palette.add("#232C5E", name="pupil")
PK = asset.palette.add("#FF9DB0", name="cheek")
LG = asset.palette.add("#86D493", name="snout")


def ball(name, r, at, slot, scale=(1, 1, 1), seg=10, rings=8):
    m = BoxModel.sphere(radius=r, at=at, segments=seg, rings=rings)
    m.select("all").scale(*scale, pivot=at)
    m.select("all").paint(slot)
    return asset.new_part(name, m) or m


def cone(r, h, seg=6):
    return BoxModel.lathe([(r, 0.0), (r * 0.6, h * 0.55), (0.0, h)], segments=seg)


# Body: a chubby egg with a cream belly.
body = BoxModel.sphere(radius=0.1, at=(0, 0, 0.13), segments=10, rings=8)
body.select("all").scale(1.0, 0.92, 1.1, pivot=(0, 0, 0.13))
body.select("all").paint(G)
body.select(facing="-y", angle=55, where=lambda c: 0.04 < c[2] < 0.2).paint(CR)
asset.new_part("body", body)

# Head with a cream muzzle, big eyes, pink cheeks.
ball("head", 0.088, (0, -0.02, 0.275), G, scale=(1.06, 0.95, 0.92))
ball("muzzle", 0.05, (0, -0.088, 0.245), LG, scale=(1.12, 0.72, 0.7))
for s in (1, -1):
    ball(f"nostril_{'r' if s > 0 else 'l'}", 0.007, (s * 0.018, -0.122, 0.252), GD, seg=6, rings=4)
for s in (1, -1):
    tag = "r" if s > 0 else "l"
    ball(f"eye_{tag}", 0.027, (s * 0.04, -0.076, 0.3), WH, seg=8, rings=6)
    ball(f"pupil_{tag}", 0.014, (s * 0.042, -0.099, 0.302), BK, seg=8, rings=6)
    ball(f"cheek_{tag}", 0.016, (s * 0.066, -0.07, 0.258), PK, scale=(1, 0.45, 0.8), seg=8, rings=6)
    # Horns lean outward.
    horn = cone(0.017, 0.05)
    horn.select("all").paint(YL)
    horn.rotate_object("y", s * 18)
    horn.move_object(s * 0.042, 0.005, 0.335)
    asset.new_part(f"horn_{tag}", horn)
    # Stubby legs and arms.
    leg = BoxModel.cylinder(radius=0.034, height=0.06, segments=8, at=(s * 0.055, -0.025, 0.03))
    leg.select("all").paint(GD)
    asset.new_part(f"leg_front_{tag}", leg)
    leg2 = BoxModel.cylinder(radius=0.034, height=0.06, segments=8, at=(s * 0.058, 0.05, 0.03))
    leg2.select("all").paint(GD)
    asset.new_part(f"leg_back_{tag}", leg2)
    ball(f"arm_{tag}", 0.03, (s * 0.088, -0.045, 0.15), G, scale=(0.8, 0.8, 1.2), seg=8, rings=6)
    # Little wings: a tapered plate swept back and up.
    wing = BoxModel.cube(size=(0.11, 0.014, 0.075), at=(s * 0.055, 0, 0))
    wing.select("all", where=lambda c, s=s: c[0] * s > 0.07).scale(1, 1, 0.35, pivot=(s * 0.11, 0, 0))
    wing.select("all").paint(OR)
    wing.rotate_object("y", -28 * s)   # tip up
    wing.rotate_object("z", 35 * s)    # swept back (+y)
    wing.move_object(s * 0.06, 0.06, 0.2)
    asset.new_part(f"wing_{tag}", wing)

# Spikes along the back, pointing back and up.
for i, (y, z) in enumerate([(0.055, 0.335), (0.085, 0.235), (0.098, 0.16), (0.092, 0.09)]):
    sp = cone(0.016, 0.035)
    sp.select("all").paint(OR)
    sp.rotate_object("x", -45)
    sp.move_object(0, y, z)
    asset.new_part(f"spike_{i}", sp)

# Tail: an extrusion chain curling up, with an orange tip.
tail = BoxModel.cylinder(radius=0.038, height=0.03, segments=8, at=(0, 0, 0))
tail.rotate_object("x", -90)
tail.move_object(0, 0.085, 0.06)
tail.select("all").paint(G)
tail.select(facing="+y").extrude(0.05, direction=(0, 1, 0.2)).scale(0.75)
tail.extrude(0.045, direction=(0, 1, 0.7)).scale(0.72)
tail.extrude(0.04, direction=(0, 0.5, 1)).scale(0.7)
tail.extrude(0.02, direction=(0, 0.3, 1)).scale(1.7, 1.0, 1.0)
tail.extrude(0.03, direction=(0, 0.3, 1)).scale(0.1)
# Paint after the chain: extrusions create unpainted wall faces.
tail.select("all").paint(G)
tail.select("all", where=lambda c: c[2] > 0.13 and c[1] > 0.16).paint(OR)
asset.new_part("tail", tail)
