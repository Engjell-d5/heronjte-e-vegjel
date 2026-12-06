# Tigri, the tiger hero. Chibi proportions, ~30 cm tall, facing -y, standing on z=0.
O = asset.palette.add("#F59A3B", name="orange")
W = asset.palette.add("#FFF6E8", name="white")
K = asset.palette.add("#2B2B3A", name="stripe")
P = asset.palette.add("#FF8FA3", name="nose")
WH = asset.palette.add("#FFFFFF", name="eye-white")
BK = asset.palette.add("#232C5E", name="pupil")
R = asset.palette.add("#E8456B", name="cape")


def paint_where(m, slot, pred):
    """Paint the faces whose centroid matches pred; a no-op when nothing matches."""
    m.select("all", where=pred)
    if m.selection:
        m.paint(slot)


def ball(name, r, at, slot, scale=(1, 1, 1), seg=10, rings=8):
    m = BoxModel.sphere(radius=r, at=at, segments=seg, rings=rings)
    m.select("all").scale(*scale, pivot=at)
    m.select("all").paint(slot)
    asset.new_part(name, m)
    return m


# Body with a white belly and side stripes.
body = BoxModel.sphere(radius=0.09, at=(0, 0, 0.125), segments=10, rings=8)
body.select("all").scale(1.0, 0.9, 1.1, pivot=(0, 0, 0.125))
body.select("all").paint(O)
body.select(facing="-y", angle=50, where=lambda c: 0.05 < c[2] < 0.19).paint(W)
paint_where(body, K, lambda c: c[1] > 0.0 and abs(c[0]) > 0.03 and (0.1 < c[2] < 0.112 or 0.15 < c[2] < 0.162))
asset.new_part("body", body)

# Head: forehead stripes, white muzzle, pink nose, big eyes.
head = BoxModel.sphere(radius=0.095, at=(0, -0.015, 0.275), segments=10, rings=8)
head.select("all").scale(1.12, 0.95, 0.9, pivot=(0, -0.015, 0.275))
head.select("all").paint(O)
# Three short stripes on the forehead and crown (not the pole fan at the very top).
paint_where(head, K, lambda c: 0.315 < c[2] < 0.345 and c[1] < -0.03 and abs(c[0]) < 0.02)
paint_where(head, K, lambda c: 0.3 < c[2] < 0.34 and c[1] > 0.0 and 0.04 < abs(c[0]) < 0.07)
asset.new_part("head", head)
ball("muzzle", 0.05, (0, -0.088, 0.248), W, scale=(1.25, 0.7, 0.72))
ball("nose", 0.012, (0, -0.123, 0.262), P, scale=(1.3, 1, 0.8), seg=8, rings=6)
for s in (1, -1):
    t = "r" if s > 0 else "l"
    ball(f"eye_{t}", 0.026, (s * 0.042, -0.08, 0.3), WH, seg=8, rings=6)
    ball(f"pupil_{t}", 0.0135, (s * 0.044, -0.102, 0.302), BK, seg=8, rings=6)
    ball(f"ear_{t}", 0.03, (s * 0.07, 0.0, 0.34), O, scale=(1, 0.55, 1), seg=8, rings=6)
    ball(f"ear_in_{t}", 0.017, (s * 0.07, -0.014, 0.338), W, scale=(1, 0.5, 1), seg=8, rings=6)
    # Legs with white paws, arms.
    for y, nm in ((-0.025, "front"), (0.045, "back")):
        leg = BoxModel.cylinder(radius=0.032, height=0.06, segments=8, at=(s * 0.052, y, 0.03))
        leg.select("all").paint(O)
        leg.select("all", where=lambda c: c[2] < 0.012).paint(W)
        asset.new_part(f"leg_{nm}_{t}", leg)
    ball(f"paw_{t}", 0.028, (s * 0.085, -0.045, 0.145), O, scale=(0.8, 0.8, 1.2), seg=8, rings=6)
    ball(f"pawtip_{t}", 0.018, (s * 0.09, -0.052, 0.118), W, seg=8, rings=6)

# A small hero cape on the back.
cape = BoxModel.cube(size=(0.15, 0.012, 0.15), at=(0, 0.075, 0.13))
cape.select("all", where=lambda c: c[2] < 0.1).scale(1.35, 1, 1, pivot=(0, 0.075, 0.06))
cape.select("all").paint(R)
cape.rotate_object("x", -8)
asset.new_part("cape", cape)

# Tail: chain with black rings and a white tip.
tail = BoxModel.cylinder(radius=0.022, height=0.02, segments=8, at=(0, 0, 0))
tail.rotate_object("x", -90)
tail.move_object(0, 0.08, 0.055)
tail.select(facing="+y").extrude(0.05, direction=(0, 1, 0.1)).scale(0.95)
tail.extrude(0.05, direction=(0, 0.8, 0.8)).scale(0.95)
tail.extrude(0.05, direction=(0, 0.2, 1)).scale(0.95)
tail.extrude(0.03, direction=(0, -0.2, 1)).scale(0.6)
tail.select("all").paint(O)
paint_where(tail, K, lambda c: (0.118 < c[1] < 0.138 and c[2] < 0.09) or (0.11 < c[2] < 0.13 and c[1] > 0.15))
paint_where(tail, W, lambda c: c[2] > 0.15)
asset.new_part("tail", tail)
