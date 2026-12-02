import numpy as np; from PIL import Image; import painter
for side in ['front', 'back']:
    for state in ['dark', 'lit']:
        src = np.asarray(Image.open(f'src/facade_{side}_{state}.png').convert('RGBA'))
        out = painter.paint_rgba(src, seed=21, radii=(18, 9, 4), ground_from=840, grade=True)
        im = Image.fromarray(out).resize((1400, 728), Image.LANCZOS)
        im.save(f'out/facade_{side}_{state}.webp', quality=78, method=6)
