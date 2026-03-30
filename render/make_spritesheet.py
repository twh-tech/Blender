#!/usr/bin/env python3
"""
make_spritesheet.py

Creates a sprite sheet from all PNG files in the current directory.
Frames are arranged with 10 columns per row.
All input PNGs are assumed to be the same resolution.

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


def make_spritesheet(output_path: str = "spritesheet.png", cols: int = 10) -> None:
    # Collect and sort PNG files in the current directory
    png_files = sorted(Path(".").glob("*.png"))

    # Exclude the output file itself if it already exists in the directory
    output_name = Path(output_path).name
    png_files = [f for f in png_files if f.name != output_name]

    if not png_files:
        print("No PNG files found in the current directory.")
        sys.exit(1)

    print(f"Found {len(png_files)} PNG file(s):")
    for f in png_files:
        print(f"  {f.name}")

    # Load the first image to get frame dimensions
    first = Image.open(png_files[0])
    frame_w, frame_h = first.size
    print(f"\nFrame size: {frame_w} x {frame_h} px")

    num_frames = len(png_files)
    num_cols = min(cols, num_frames)
    num_rows = math.ceil(num_frames / num_cols)

    sheet_w = frame_w * num_cols
    sheet_h = frame_h * num_rows

    print(f"Layout: {num_cols} columns x {num_rows} rows")
    print(f"Sprite sheet size: {sheet_w} x {sheet_h} px")

    # Create a transparent canvas
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (0, 0, 0, 0))

    for idx, filepath in enumerate(png_files):
        img = Image.open(filepath).convert("RGBA")

        col = idx % num_cols
        row = idx // num_cols

        x = col * frame_w
        y = row * frame_h

        sheet.paste(img, (x, y))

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
