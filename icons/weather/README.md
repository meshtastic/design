# Weather icons

A small set of weather and environment icons for Meshtastic devices and clients. They were drawn for monochrome embedded displays first — the Wio Terminal dashboard in Meshtastic-arduino, and the 128x64 OLEDs on most nodes — so every glyph is designed to survive being rendered as 1-bit pixels at 16, 24, and 32 px.

![Contact sheet](sheet.png)

## What's here

| Directory | Contents |
| --- | --- |
| `svg/` | The icons as SVG, 24x24 viewBox, `fill="currentColor"`. Use these on the web and in design tools. |
| `png/` | 1-bit renders at 16, 24, and 32 px, in `#2C2D3C` on transparent. |
| `bitmap/` | `MeshtasticWeatherIcons.h`, packed 1-bit arrays for `TFT_eSPI::drawBitmap`. |
| `src/` | The drawing spec and the generator. |

The set is sun, moon, cloud, cloud_sun, rain, snow, storm, snowflake, thermometer, droplet, gauge, wind, haze.

## Source of truth

`src/icons.py` is the source. Each icon is a list of circles, rects, polygons, strokes, and arcs on a 24x24 grid. `src/render.py` turns that one spec into the SVGs, the PNGs, the C header, and the contact sheet, so the vector and the pixels can't drift apart.

To change an icon, edit `src/icons.py` and run:

```
cd src && python3 render.py
```

It needs Pillow and nothing else.

Editing an SVG by hand works for a one-off, but the next regeneration overwrites it. Put the change in the spec.

## Drawing rules

Everything lives inside a 24x24 box with about 2 px of margin, so nothing clips when the glyph is centered in a square. Strokes are 1.8 to 2.3 units with round caps and joins. Shapes are solid and separated by gaps of at least 1.5 units, because anything thinner closes up when a shape is thresholded to 1 bit at 16 px.

Where two shapes overlap and both need to stay readable — the sun behind the cloud in `cloud_sun` — the upper shape is drawn twice, once dilated in the background color to cut a halo, then again at its real size. The spec marks the first pass with `cut=True`.

Icons are monochrome by design. Color comes from the caller: `currentColor` in SVG, the `color` argument in `drawBitmap`.

## Using the bitmaps

`bitmap/MeshtasticWeatherIcons.h` holds `kIcon<Name><Size>` arrays, MSB first, each row padded to a byte boundary. That is the layout `TFT_eSPI::drawBitmap` expects:

```cpp
#include "MeshtasticWeatherIcons.h"

tft.drawBitmap(x, y, kIconThermometer24, 24, 24, TFT_WHITE);
```

A 24 px icon is 72 bytes and a 32 px icon is 128 bytes. The linker drops the ones you don't reference.

## License

Same as the rest of this repository. These are original drawings, not derived from any third-party icon set.
