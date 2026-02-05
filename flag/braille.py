#!/usr/bin/env python3
"""
Pakistan Flag in Braille Art for Terminal Display

Key insight for braille rendering:
- Braille dots = foreground (raised dots) → used for GREEN areas
- Empty braille = background (no dots) → used for WHITE areas
- This means white stripe and crescent/star are EMPTY, green field is FILLED

Features:
- White vertical stripe (left 1/4) — rendered as empty space
- Dark green field with white crescent and five-pointed star
- Crescent tilted so opening faces upper-right (matching real flag)
- Star with top point straight up, positioned in crescent opening
"""

import math

# Output size in braille characters
WIDTH = 80
HEIGHT = 30
WHITE_STRIPE = WIDTH // 4

# Supersampling factor for smooth edges
SS = 4


def in_tilted_crescent(x, y, cx, cy, r_outer, r_inner, offset, tilt_angle):
    """
    Crescent = outer circle minus inner circle.
    Inner circle offset along tilt_angle direction.
    """
    dx_o = x - cx
    dy_o = y - cy
    if (dx_o**2 + dy_o**2) > r_outer**2:
        return False

    inner_cx = cx + offset * math.cos(tilt_angle)
    inner_cy = cy + offset * math.sin(tilt_angle)
    dx_i = x - inner_cx
    dy_i = y - inner_cy
    if (dx_i**2 + dy_i**2) <= r_inner**2:
        return False

    return True


def make_star_polygon(sx, sy, outer_r, inner_r, rotation, points=5):
    """Pre-compute star polygon vertices"""
    verts = []
    for i in range(points * 2):
        angle = rotation + i * math.pi / points
        r = outer_r if i % 2 == 0 else inner_r
        verts.append((sx + r * math.cos(angle), sy + r * math.sin(angle)))
    return verts


def point_in_polygon(px, py, verts):
    """Ray-casting point-in-polygon"""
    n = len(verts)
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = verts[i]
        xj, yj = verts[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def build_grid():
    """
    Build pixel grid.
    'G' = green (will become braille dots = foreground)
    'W' = white (will become empty = background)
    """
    pixel_w = WIDTH * 2
    pixel_h = HEIGHT * 4
    green_start = WHITE_STRIPE * 2

    green_w = pixel_w - green_start
    green_h = pixel_h

    # --- Crescent geometry ---
    # Smaller crescent, centered in green field
    cx = green_start + green_w * 0.49
    cy = pixel_h / 2.0
    r_out = min(green_w, green_h) * 0.30
    r_in = r_out * 0.91
    c_off = r_out * 0.32

    # Tilt: inner circle offset toward upper-right → opening faces upper-right
    tilt_angle = math.radians(-45)

    # --- Star geometry ---
    # Star in the crescent opening, top point straight up
    star_dist = r_out * 0.75
    star_x = cx + star_dist * math.cos(tilt_angle)
    star_y = cy + star_dist * math.sin(tilt_angle)
    star_outer = r_out * 0.30
    star_inner = star_outer * 0.38
    star_rot = -math.pi / 2 - math.radians(25)  # tilted -25° counter-clockwise
    star_verts = make_star_polygon(star_x, star_y, star_outer, star_inner, star_rot)

    # Bounding box for star
    star_bbox = (
        star_x - star_outer - 1,
        star_x + star_outer + 1,
        star_y - star_outer - 1,
        star_y + star_outer + 1,
    )

    grid = []
    for py in range(pixel_h):
        row = []
        for px in range(pixel_w):
            # White stripe on the left
            if px < green_start:
                row.append("W")
                continue

            # Supersampled test for green field with white crescent/star
            white_count = 0
            total = SS * SS
            for sy in range(SS):
                for sx in range(SS):
                    spx = px + (sx + 0.5) / SS
                    spy = py + (sy + 0.5) / SS

                    if in_tilted_crescent(
                        spx, spy, cx, cy, r_out, r_in, c_off, tilt_angle
                    ):
                        white_count += 1
                    elif (
                        star_bbox[0] <= spx <= star_bbox[1]
                        and star_bbox[2] <= spy <= star_bbox[3]
                        and point_in_polygon(spx, spy, star_verts)
                    ):
                        white_count += 1

            # If majority white → white pixel, else green
            if white_count > total // 2:
                row.append("W")
            else:
                row.append("G")
        grid.append(row)
    return grid


def grid_to_braille(grid, colored=False):
    """
    Convert pixel grid to braille characters.
    GREEN pixels → set braille dot (foreground)
    WHITE pixels → leave dot empty (background)
    """
    pixel_w = WIDTH * 2
    pixel_h = HEIGHT * 4
    green_start = WHITE_STRIPE * 2

    dot_map = [
        (0x01, 0, 0),
        (0x02, 0, 1),
        (0x04, 0, 2),
        (0x40, 0, 3),
        (0x08, 1, 0),
        (0x10, 1, 1),
        (0x20, 1, 2),
        (0x80, 1, 3),
    ]

    GREEN = "\033[32m"
    WHITE_FG = "\033[97m"
    BOLD = "\033[1m"
    RESET = "\033[0m"

    lines = []
    for by in range(HEIGHT):
        line = ""
        for bx in range(WIDTH):
            px0 = bx * 2
            py0 = by * 4
            is_white_stripe = px0 < green_start

            code = 0x2800
            has_green_dot = False
            has_white_dot = False

            for mask, dx, dy in dot_map:
                px = px0 + dx
                py = py0 + dy
                if px < pixel_w and py < pixel_h:
                    if grid[py][px] == "G":
                        # Green pixel → SET the braille dot
                        code |= mask
                        has_green_dot = True
                    else:
                        has_white_dot = True

            ch = chr(code)

            if colored:
                if is_white_stripe:
                    # White stripe: fill all dots as white
                    line += f"{WHITE_FG}⣿{RESET}"
                elif has_green_dot:
                    # Green area (possibly with some white holes)
                    line += f"{GREEN}{BOLD}{ch}{RESET}"
                else:
                    # Fully white cell (inside crescent/star)
                    line += f"{WHITE_FG}⠀{RESET}"
            else:
                if is_white_stripe:
                    line += "⠿"
                elif not has_green_dot:
                    # Fully white cell (inside crescent/star): blank
                    line += "⠀"
                else:
                    line += ch

        lines.append(line)

    return "\n".join(lines)


if __name__ == "__main__":
    grid = build_grid()

    print()
    print("  🇵🇰  PAKISTAN FLAG — Braille Art (Colored)")
    print("  " + "─" * 78)
    print()
    print(grid_to_braille(grid, colored=True))
    print()
    print()
    print("  🇵🇰  PAKISTAN FLAG — Braille Art (Plain/Monochrome)")
    print("  " + "─" * 78)
    print()
    print(grid_to_braille(grid, colored=False))
    print()
