import json
import zipfile

# DOKK1 WIDGET
# Aarhus Bibliotekerne

OUTPUT = "Dokk1_Live.kwgt"

ORANGE = "#FFF06321"
BLACK = "#FF171717"

DATA_URL = (
    "https://raw.githubusercontent.com/"
    "astridrijo-ctrl/dokk1-widget/"
    "main/dokk1.txt"
)


def text(name, content, size, x, y):
    return {
        "internal_type": "TextModule",
        "internal_title": name,
        "text_expression": content,
        "text_size": size,
        "paint_color": BLACK,
        "position_anchor": "TOPLEFT",
        "position_offset_x": x,
        "position_offset_y": y,
        "text_width": 490,
        "text_max_lines": 40
    }


items = []

# Orange baggrund
items.append({
    "internal_type": "ShapeModule",
    "internal_title": "Orange baggrund",
    "shape_type": "RECT",
    "shape_width": 540,
    "shape_height": 920,
    "paint_color": ORANGE,
    "position_anchor": "CENTER"
})

# Live arrangementer fra GitHub
items.append(text(
    "Arrangementer",
    '$wg("' + DATA_URL + '", raw)$',
    19, 20, 210
))
