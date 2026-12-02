import numpy as np; from PIL import Image; import painter
rng = np.random.default_rng(31)
# night behind the house: dragged black into teal, ochre-and-rust earth below
bd = painter.backdrop(rng, 1000, 1600, 'night', horizon=0.6)
img = np.clip(bd + rng.normal(0, 0.015, bd.shape), 0, 1)
# darken overall so the house stays the brightest thing; scorched corners
yy, xx = np.mgrid[0:1000, 0:1600]
vig = np.clip(1 - np.hypot((xx - 800) / 1000, (yy - 520) / 650) ** 2 * 0.9, 0.25, 1)[..., None]
img = img * vig * 0.82
Image.fromarray((img * 255).astype(np.uint8)).save('out/night.webp', quality=72, method=6)
# pink wall tile for the side panels of the turning house
src = np.zeros((600, 600, 3), np.uint8) + np.array([196, 124, 137], np.uint8)
wall = painter.paint(src, seed=7, radii=(14, 7), scorch=0, detail=0)
Image.fromarray(wall).save('out/pinkwall.webp', quality=74, method=6)
