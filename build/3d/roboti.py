# Roboti, the robot hero. Boxy and friendly, ~32 cm tall, facing -y, standing on z=0.
G = asset.palette.add("#C9D6E8", name="steel")
D = asset.palette.add("#3A4766", name="dark")
O = asset.palette.add("#FF8A3D", name="orange")
C = asset.palette.add("#6FE3FF", name="screen")
R = asset.palette.add("#E8456B", name="red")
Y = asset.palette.add("#FFC83D", name="yellow")


def part(name, m, slot):
    m.select("all").paint(slot)
    asset.new_part(name, m)
    return m


def ball(name, r, at, slot, scale=(1, 1, 1), seg=8, rings=6):
    m = BoxModel.sphere(radius=r, at=at, segments=seg, rings=rings)
    m.select("all").scale(*scale, pivot=at)
    return part(name, m, slot)


# Body with a recessed chest panel and three buttons.
body = BoxModel.cube(size=(0.17, 0.12, 0.13), at=(0, 0, 0.135))
body.select("all").paint(G)
body.select("front").inset(0.025).extrude(-0.008).paint(D)
asset.new_part("body", body)
for i, (x, slot) in enumerate(((-0.035, R), (0.0, Y), (0.035, C))):
    ball(f"button_{i}", 0.012, (x, -0.06, 0.135), slot, scale=(1, 0.6, 1))

# Neck and head with a dark face screen, glowing eyes and a smile.
part("neck", BoxModel.cylinder(radius=0.025, height=0.04, segments=8, at=(0, 0, 0.21)), D)
head = BoxModel.cube(size=(0.16, 0.12, 0.11), at=(0, 0, 0.275))
head.select("all").paint(G)
head.select("front").inset(0.018).extrude(-0.01).paint(D)
asset.new_part("head", head)
for s in (1, -1):
    t = "r" if s > 0 else "l"
    ball(f"eye_{t}", 0.017, (s * 0.035, -0.056, 0.285), C, scale=(1, 0.5, 1.1))
    ear = BoxModel.cylinder(radius=0.022, height=0.02, segments=8, at=(0, 0, 0))
    ear.rotate_object("y", 90)
    ear.move_object(s * 0.084, 0, 0.28)
    part(f"ear_{t}", ear, O)
    # Arms with orange hands.
    part(f"arm_{t}", BoxModel.cylinder(radius=0.02, height=0.09, segments=8, at=(s * 0.1, 0, 0.14)), G)
    ball(f"hand_{t}", 0.025, (s * 0.1, 0, 0.09), O)
    # Legs and feet.
    part(f"leg_{t}", BoxModel.cube(size=(0.045, 0.05, 0.06), at=(s * 0.04, 0, 0.05)), D)
    part(f"foot_{t}", BoxModel.cube(size=(0.055, 0.075, 0.025), at=(s * 0.04, -0.01, 0.0125)), O)
part("mouth", BoxModel.cube(size=(0.05, 0.012, 0.012), at=(0, -0.056, 0.255)), Y)

# Antenna with a red ball.
part("antenna", BoxModel.cylinder(radius=0.006, height=0.05, segments=6, at=(0, 0, 0.35)), D)
ball("antenna_ball", 0.016, (0, 0, 0.378), R)
