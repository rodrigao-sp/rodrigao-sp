"""Arrange the generated language card's legend in one horizontal row."""

from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape, quoteattr


source = Path("dist/github-top-langs-source.svg")
card = ET.parse(source).getroot()
labels = card.findall(".//*[@data-testid='lang-name']")
segments = card.findall(".//*[@data-testid='lang-progress']")
if not labels or len(labels) != len(segments):
    raise ValueError("The generated language card has no matching legend and bar")

width = 750
padding = 12
bar_width = width - 2 * padding
percentages = [label.text.strip().rsplit(" ", 1) for label in labels]
total = sum(float(percent.rstrip("%")) for _, percent in percentages)
column_width = bar_width / len(labels)
offset = padding
bar = []
legend = []

for index, ((name, percent), segment) in enumerate(zip(percentages, segments)):
    color = quoteattr(segment.attrib["fill"])
    segment_width = bar_width * float(percent.rstrip("%")) / total
    bar.append(f'<rect x="{offset:.3f}" y="12" width="{segment_width:.3f}" height="9" fill={color}/>')
    offset += segment_width

    x = padding + index * column_width
    legend.append(
        f'<circle cx="{x + 4:.1f}" cy="38" r="4" fill={color}/>'
        f'<text x="{x + 14:.1f}" y="43">{escape(name)}</text>'
        f'<text x="{x + 14:.1f}" y="64" fill="#c9d1d9">{escape(percent)}</text>'
    )

description = escape(", ".join(f"{name} {percent}" for name, percent in percentages))
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="76" viewBox="0 0 {width} 76" role="img" aria-labelledby="languages">
  <title id="languages">{description}</title>
  <defs><clipPath id="bar"><rect x="{padding}" y="12" width="{bar_width}" height="9" rx="4"/></clipPath></defs>
  <rect width="{width}" height="76" rx="5" fill="#0d1117"/>
  <g clip-path="url(#bar)">{"".join(bar)}</g>
  <g fill="#00bfbf" font-family="Segoe UI, sans-serif" font-size="16">{"".join(legend)}</g>
</svg>
'''
source.with_name("github-top-langs-horizontal.svg").write_text(svg, encoding="utf-8")
source.unlink()
