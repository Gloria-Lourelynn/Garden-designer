def svg_for_grid(grid, cell_px=56, gap=6, padding=12):
    """Return a responsive SVG string rendering the grid with emojis centered in each cell.
    The SVG is wrapped in a container with width:100% so it scales to the available column.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    if rows == 0 or cols == 0:
        return "<div style='color:#8A7C68'>No layout available</div>"

    width = cols * cell_px + (cols - 1) * gap + padding * 2
    height = rows * cell_px + (rows - 1) * gap + padding * 2

    def rect(x, y, w, h, r=6, fill="#E9DEC4", stroke="#D8C9A3"):
        return f"<rect x='{x}' y='{y}' rx='{r}' ry='{r}' width='{w}' height='{h}' fill='{fill}' stroke='{stroke}'/>"

    # Build SVG elements
    elements = []
    # outer soil border
    elements.append(f"<rect x='0' y='0' width='{width}' height='{height}' rx='14' fill='#5A4632' />")
    # inner bed surface
    inner_x = padding - 4
    inner_y = padding - 4
    inner_w = width - padding * 2 + 8
    inner_h = height - padding * 2 + 8
    elements.append(f"<rect x='{inner_x}' y='{inner_y}' width='{inner_w}' height='{inner_h}' rx='10' fill='#E6DCC7' />")

    # Draw cells and emojis
    for r in range(rows):
        for c in range(cols):
            x = padding + c * (cell_px + gap)
            y = padding + r * (cell_px + gap)
            elements.append(rect(x, y, cell_px, cell_px, r=8, fill='#C9B998', stroke='#D8C9A3'))
            cell = grid[r][c]
            if cell:
                emoji = cell.get('emoji', '🌱')
                # Use smaller font for large grids
                font_size = max(18, int(cell_px * 0.6))
                cx = x + cell_px / 2
                cy = y + cell_px / 2 + (font_size * 0.06)
                # Escape any < or & in emoji (unlikely) by using textContent not supported; keep simple
                elements.append(f"<text x='{cx}' y='{cy}' font-size='{font_size}' text-anchor='middle' dominant-baseline='middle'>{emoji}</text>")

    svg_markup = (
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {width} {height}' preserveAspectRatio='xMinYMin meet'"
        f" style='display:block; width:100%; height:auto; max-width:100%;'>"
        + "".join(elements)
        + "</svg>"
    )

    # Wrap in a responsive container so Streamlit's column constrains it; allow horizontal scroll if needed
    wrapper = (
        f"<div class='svg-grid-wrap' style='max-width:100%; box-sizing:border-box; overflow:auto; padding:6px 0;'>" + svg_markup + "</div>"
    )
    return wrapper
