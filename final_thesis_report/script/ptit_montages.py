"""Lay out the dense oral-photo montages without editing the source figures."""

from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageOps


ROW_SPLITS = {
    '15_candidate_pairs.png',
    '16_crowded_teeth_fipdz_v1_train_overlay.jpg',
    '17_dental_app_v8_spacing_train_focus.jpg',
}
COLUMN_SPLITS = {'11_technical_02_context.png', '06_caries_demo.png'}


def white_gutter(image, fraction):
    """Find a gap near a known panel boundary using a white-pixel projection."""
    gray = image.convert('L')
    width, height = gray.size
    left = int(width * (fraction - 0.045))
    right = int(width * (fraction + 0.045))
    target = int(width * fraction)
    return min(range(left, right), key=lambda x: (
        sum(gray.crop((x, 0, x + 1, height)).histogram()[:230]),
        abs(x - target),
    ))


def trim_whitespace(image):
    background = Image.new('RGB', image.size, 'white')
    difference = ImageChops.difference(image, background).convert('L')
    bounds = difference.point(lambda value: 255 if value > 24 else 0).getbbox()
    if bounds:
        return ImageOps.expand(image.crop(bounds), border=10, fill='white')
    return image


def enlarged_montages(path: Path):
    if path.name not in ROW_SPLITS | COLUMN_SPLITS:
        return []
    with Image.open(path) as source:
        image = source.convert('RGB')
    width, height = image.size
    if path.name in ROW_SPLITS:
        split = white_gutter(image.transpose(Image.Transpose.TRANSPOSE), 0.5)
        images = [image.crop((0, top, width, bottom))
                  for top, bottom in ((0, split), (split, height))]
    else:
        cuts = (0, white_gutter(image, 1 / 3), white_gutter(image, 2 / 3), width)
        tiles = [trim_whitespace(image.crop((x, 0, end, height)))
                 for x, end in zip(cuts, cuts[1:])]
        tile_width = max(tile.width for tile in tiles)
        tile_height = max(tile.height for tile in tiles)
        sheet = Image.new('RGB', (2 * tile_width + 25, 2 * tile_height + 25), 'white')
        for index, tile in enumerate(tiles):
            x = index * (tile_width + 25) if index < 2 else (sheet.width - tile.width) // 2
            y = 0 if index < 2 else tile_height + 25
            sheet.paste(tile, (x, y))
        images = [sheet]
    results = []
    for image in images:
        stream = BytesIO()
        trim_whitespace(image).save(stream, format='PNG')
        stream.seek(0)
        results.append(stream)
    return results
