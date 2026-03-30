#!/usr/bin/env python3
"""
make_spritesheet.py
Creates a sprite sheet from all PNG files in the current directory.
Frames are arranged with 10 columns per row.

Before compositing, the script:
  1. Reads every PNG and computes the bounding box of its non-transparent pixels.
  2. Finds the single unified bounding box that covers all frames (union of all bboxes).
  3. Crops every image using that exact same rectangle, so animation frames stay aligned.

Usage:
    python3 make_spritesheet.py [--output OUTPUT] [--cols COLS]

Dependencies:
    pip install Pillow
"""
import argparse
import math
import sys
from pathlib import Path
from PIL import Image


def get_opaque_bbox(img: Image.Image):
    """
    Return the bounding box (left, upper, right, lower) of all non-transparent
    pixels in an RGBA image, or None if the image is fully transparent.
    """
    alpha = img.convert("RGBA").getchannel("A")
    return alpha.getbbox()


def union_bbox(a, b):
    """Return the bounding box that contains both a and b."""
    return (
        min(a[0], b[0]),
        min(a[1], b[1]),
        max(a[2], b[2]),
        max(a[3], b[3]),
    )


def make_spritesheet(output_path: str = "spritesheet.png", cols: int = 10) -> None:
    # ------------------------------------------------------------------ #
    # 1. Collect and sort PNG files in the current directory              #
    # ------------------------------------------------------------------ #
    png_files = sorted(Path(".").glob("*.png"))
    output_name = Path(output_path).name
    png_files = [f for f in png_files if f.name != output_name]

    if not png_files:
        print("No PNG files found in the current directory.")
        sys.exit(1)

    print(f"Found {len(png_files)} PNG file(s):")
    for f in png_files:
        print(f"  {f.name}")

    # ------------------------------------------------------------------ #
    # 2. Compute the GLOBAL bounding box (union across all frames)        #
    # ------------------------------------------------------------------ #
    print("\nAnalysing non-transparent regions ...")
    images = []
    global_bbox = None

    for filepath in png_files:
        img = Image.open(filepath).convert("RGBA")
        images.append(img)
        bbox = get_opaque_bbox(img)
        if bbox is not None:
            global_bbox = bbox if global_bbox is None else union_bbox(global_bbox, bbox)
        print(f"  {filepath.name}: canvas {img.size[0]}x{img.size[1]}, bbox {bbox}")

    if global_bbox is None:
        print("All images are fully transparent - nothing to do.")
        sys.exit(1)

    left, upper, right, lower = global_bbox
    frame_w = right - left
    frame_h = lower - upper
    print(f"\nGlobal non-transparent bbox: {global_bbox}")
    print(f"All frames will be cropped identically to this region: {frame_w} x {frame_h} px")

    # ------------------------------------------------------------------ #
    # 3. Crop every frame using the SAME rectangle                        #
    # ------------------------------------------------------------------ #
    cropped_images = [img.crop(global_bbox) for img in images]

    # ------------------------------------------------------------------ #
    # 4. Compose the sprite sheet                                         #
    # ------------------------------------------------------------------ #
    num_frames = len(cropped_images)
    num_cols   = min(cols, num_frames)
    num_rows   = math.ceil(num_frames / num_cols)
    sheet_w    = frame_w * num_cols
    sheet_h    = frame_h * num_rows

    print(f"\nLayout: {num_cols} columns x {num_rows} rows")
    print(f"Sprite sheet size: {sheet_w} x {sheet_h} px")

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (0, 0, 0, 0))

    for idx, img in enumerate(cropped_images):
        col = idx % num_cols
        row = idx // num_cols
        sheet.paste(img, (col * frame_w, row * frame_h))

    sheet.save(output_path)
    print(f"\nSprite sheet saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Create a sprite sheet from PNG files in the current directory."
    )
    parser.add_argument(
        "--output", "-o",
        default="spritesheet.png",
        help="Output file name (default: spritesheet.png)"
    )
    parser.add_argument(
        "--cols", "-c",
        type=int,
        default=10,
        help="Number of frames per row (default: 10)"
    )
    args = parser.parse_args()
    make_spritesheet(output_path=args.output, cols=args.cols)


if __name__ == "__main__":
    main()
