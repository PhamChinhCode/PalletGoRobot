"""Render the schematic to PNG and crop regions (view coords of a 2000-px-wide overview)."""
import subprocess, sys, os
import cairosvg
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
KCLI = r"C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"


def render(sch, outdir, crops):
    os.makedirs(outdir, exist_ok=True)
    subprocess.run([KCLI, 'sch', 'export', 'svg', '-o', outdir, sch], check=True, capture_output=True)
    svg = open(os.path.join(outdir, os.path.splitext(os.path.basename(sch))[0] + '.svg'), encoding='utf-8').read()
    cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(outdir, 'full.png'), output_width=3000,
                     background_color='white')
    cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(outdir, 'big.png'), output_width=12000,
                     background_color='white')
    im = Image.open(os.path.join(outdir, 'big.png'))
    for name, (x1, y1, x2, y2) in crops.items():
        im.crop((x1 * 6, y1 * 6, x2 * 6, y2 * 6)).save(os.path.join(outdir, name + '.png'))


if __name__ == '__main__':
    crops = {}
    for a in sys.argv[3:]:
        name, box = a.split('=')
        crops[name] = tuple(float(v) for v in box.split(','))
    render(sys.argv[1], sys.argv[2], crops)
