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

# Bibliotekets navn
items.append(text(
    "Bibliotek",
    "AARHUS BIBLIOTEKERNE",
    24, 20, 25
))

# Dagens dato
items.append(text(
    "Dato",
    "$df(EEEE d. MMMM yyyy)$",
    19, 20, 80
))

# Overskrift
items.append(text(
    "Overskrift",
    "I DAG PÅ DOKK1",
    34, 20, 130
))

# Automatisk arrangementsoversigt
items.append(text(
    "Arrangementer",
    '$wg("' + DATA_URL + '", raw)$',
    19, 20, 210
))

# Bundtekst
items.append(text(
    "Information",
    "AARHUS BIBLIOTEKERNE",
    14, 20, 870
))

# Opret widget
preset = {
    "preset
