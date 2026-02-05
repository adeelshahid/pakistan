# Pakistan Flag - Braille Art Generator

A Python script that renders the Pakistan flag as beautiful Braille art for terminal display.

## Description

This program converts the Pakistan flag into Braille characters that can be displayed in the terminal. The script uses a clever approach where Braille dots represent the green field, while empty Braille characters represent the white areas (stripe, crescent, and star).

Features:
- Accurate representation of the Pakistan flag geometry
- White vertical stripe (left 1/4 of the flag)
- Dark green field with white crescent and five-pointed star
- Tilted crescent with opening facing upper-right (matching the real flag)
- Supersampling for smooth edges
- Both colored and monochrome output modes

## Output Examples

### Colored Version
![Colored Pakistan Flag](colored.png)

### Monochrome Version
![Monochrome Pakistan Flag](monochrome.png)

## Usage

```bash
python3 braille.py
```

The script will output both colored and monochrome versions of the flag in your terminal.

## Technical Details

- Uses Unicode Braille patterns (U+2800 to U+28FF)
- Implements supersampling (4x) for anti-aliased edges
- Precise geometric calculations for crescent and star positioning
- Ray-casting algorithm for point-in-polygon detection
- ANSI color codes for terminal coloring

## Requirements

- Python 3.x
- Terminal with Unicode support
- Terminal with ANSI color support (for colored output)
