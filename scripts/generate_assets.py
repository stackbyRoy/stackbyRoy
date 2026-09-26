"""
Generate static and animated vector assets, cards, and activity metrics
for Swarnendu Roy's GitHub Profile README.
Palette:
  Background: #0A0A0C
  Surface: #131317
  Border: #222226
  Primary Text: #F5F5F7
  Muted Text: #86868B
  Accent: #2F80ED
"""

import os

ICONS_DATA = {
    "cpp": {
        "name": "C++",
        "category": "Languages",
        "elements": [
            ('path', 'M 24 5 L 40.5 14.5 L 40.5 33.5 L 24 43 L 7.5 33.5 L 7.5 14.5 Z'),
            ('path', 'M 19 17 L 13 20.5 L 13 27.5 L 19 31'),
            ('path', 'M 22 24 H 28'),
            ('path', 'M 25 21 V 27'),
            ('path', 'M 30 24 H 36'),
            ('path', 'M 33 21 V 27'),
        ]
    },
    "python": {
        "name": "Python",
        "category": "Languages",
        "elements": [
            ('path', 'M 24 6 C 17 6 15.5 9 15.5 13 V 16.5 H 24 V 18 H 12 C 7.5 18 6 21 6 26 C 6 32 9 33.5 13.5 33.5 H 16.5 V 29.5 C 16.5 25.5 20 22 24 22 H 32 C 34.5 22 36.5 20 36.5 17.5 V 13 C 36.5 8.5 33 6 28.5 6 Z'),
            ('circle', (20, 11, 1.5)),
            ('path', 'M 24 42 C 31 42 32.5 39 32.5 35 V 31.5 H 24 V 30 H 36 C 40.5 30 42 27 42 22 C 42 16 39 14.5 34.5 14.5 H 31.5 V 18.5 C 31.5 22.5 28 26 24 26 H 16 C 13.5 26 11.5 28 11.5 30.5 V 35 C 11.5 39.5 15 42 19.5 42 Z'),
            ('circle', (28, 37, 1.5)),
        ]
    },
    "kotlin": {
        "name": "Kotlin",
        "category": "Languages",
        "elements": [
            ('path', 'M 8 8 H 40 L 8 40 Z'),
            ('path', 'M 24 24 L 40 40 H 8 Z'),
            ('path', 'M 24 24 L 40 8'),
        ]
    },
    "javascript": {
        "name": "JavaScript",
        "category": "Languages",
        "elements": [
            ('path', 'M 10 8 H 38 C 39.1 8 40 8.9 40 10 V 38 C 40 39.1 39.1 40 38 40 H 10 C 8.9 40 8 39.1 8 38 V 10 C 8 8.9 8.9 8 10 8 Z'),
            ('path', 'M 18 20 V 31 C 18 34 15 34.5 13.5 33'),
            ('path', 'M 33 21 C 29 19.5 24 21 24 24.5 C 24 28.5 33 28 33 31.5 C 33 35 28 35.5 24 34'),
        ]
    },
    "react": {
        "name": "React",
        "category": "Frontend",
        "elements": [
            ('circle', (24, 24, 3)),
            ('ellipse', (24, 24, 19, 7.2, 0)),
            ('ellipse', (24, 24, 19, 7.2, 60)),
            ('ellipse', (24, 24, 19, 7.2, 120)),
        ]
    },
    "html": {
        "name": "HTML",
        "category": "Frontend",
        "elements": [
            ('path', 'M 9 7 L 12 37 L 24 41 L 36 37 L 39 7 Z'),
            ('path', 'M 19 19 L 14 24 L 19 29'),
            ('path', 'M 22 30 L 26 18'),
            ('path', 'M 29 19 L 34 24 L 29 29'),
        ]
    },
    "css": {
        "name": "CSS",
        "category": "Frontend",
        "elements": [
            ('path', 'M 9 7 L 12 37 L 24 41 L 36 37 L 39 7 Z'),
            ('path', 'M 20 16 C 17.5 16 16.5 18 16.5 21 C 16.5 23 15 24 13.5 24 C 15 24 16.5 25 16.5 27 C 16.5 30 17.5 32 20 32'),
            ('path', 'M 28 16 C 30.5 16 31.5 18 31.5 21 C 31.5 23 33 24 34.5 24 C 33 24 31.5 25 31.5 27 C 31.5 30 30.5 32 28 32'),
        ]
    },
    "nodejs": {
        "name": "Node.js",
        "category": "Backend",
        "elements": [
            ('path', 'M 24 5 L 41 14.8 L 41 33.2 L 24 43 L 7 33.2 L 7 14.8 Z'),
            ('path', 'M 24 5 V 24 L 41 33.2'),
            ('path', 'M 24 24 L 7 33.2'),
            ('path', 'M 24 14.5 L 32.5 19.5 V 29'),
        ]
    },
    "express": {
        "name": "Express",
        "category": "Backend",
        "elements": [
            ('path', 'M 10 9 H 38 C 39.1 9 40 9.9 40 11 V 37 C 40 38.1 39.1 39 38 39 H 10 C 8.9 39 8 38.1 8 37 V 11 C 8 9.9 8.9 9 10 9 Z'),
            ('path', 'M 14 24 H 22 C 22 19.5 15 19.5 15 24 C 15 28.5 22 28.5 22.5 26.5'),
            ('path', 'M 26 19.5 L 34 28.5'),
            ('path', 'M 34 19.5 L 26 28.5'),
        ]
    },
    "postgresql": {
        "name": "PostgreSQL",
        "category": "Backend",
        "elements": [
            ('path', 'M 24 37 C 21 37 19 35 19 32 C 19 28 23 27 27 27'),
            ('path', 'M 20 31 C 14.5 31 10 26.5 10 20.5 C 10 13.5 16.5 8.5 24.5 8.5 C 32 8.5 37.5 13.5 37.5 20.5 C 37.5 26.5 33 31 29 31'),
            ('path', 'M 28 14.5 C 32 18 32 24 27.5 27.5'),
            ('circle', (20, 17, 1.5)),
            ('path', 'M 22.5 31 C 24 33.5 26.5 33.5 27.5 29.5'),
        ]
    },
    "git": {
        "name": "Git",
        "category": "Tools & Platforms",
        "elements": [
            ('path', 'M 21.5 9.5 L 38.5 26.5 C 39.8 27.8 39.8 30 38.5 31.3 L 31.3 38.5 C 30 39.8 27.8 39.8 26.5 38.5 L 9.5 21.5 C 8.2 20.2 8.2 18 9.5 16.7 L 16.7 9.5 C 18 8.2 20.2 8.2 21.5 9.5 Z'),
            ('path', 'M 19 24 H 28'),
            ('path', 'M 24 24 V 17'),
            ('circle', (17, 24, 2.2)),
            ('circle', (30, 24, 2.2)),
            ('circle', (24, 15, 2.2)),
        ]
    },
    "github": {
        "name": "GitHub",
        "category": "Tools & Platforms",
        "elements": [
            ('path', 'M 24 6 C 14.06 6 6 14.06 6 24 C 6 31.95 11.16 38.7 18.32 41.08 C 19.22 41.25 19.55 40.69 19.55 40.21 C 19.55 39.79 19.53 38.25 19.53 36.7 C 14.53 37.78 13.48 34.58 13.48 34.58 C 12.66 32.5 11.48 31.95 11.48 31.95 C 9.85 30.84 11.6 30.86 11.6 30.86 C 13.4 30.99 14.35 32.72 14.35 32.72 C 15.95 35.46 18.55 34.67 19.57 34.21 C 19.73 33.05 20.2 32.25 20.71 31.81 C 16.72 31.36 12.52 29.81 12.52 22.91 C 12.52 20.94 13.22 19.33 14.37 18.07 C 14.18 17.61 13.56 15.78 14.55 13.31 C 14.55 13.31 16.06 12.83 19.5 15.16 C 20.94 14.76 22.47 14.56 24 14.55 C 25.53 14.56 27.06 14.76 28.5 15.16 C 31.94 12.83 33.45 13.31 33.45 13.31 C 34.44 15.78 33.82 17.61 33.63 18.07 C 34.78 19.33 35.48 20.94 35.48 22.91 C 35.48 29.83 31.27 31.35 27.27 31.8 C 27.91 32.35 28.48 33.44 28.48 35.12 C 28.48 37.53 28.46 39.48 28.46 40.21 C 28.46 40.7 28.78 41.27 29.69 41.08 C 36.84 38.69 42 31.95 42 24 C 42 14.06 33.94 6 24 6 Z'),
        ]
    },
    "android": {
        "name": "Android",
        "category": "Tools & Platforms",
        "elements": [
            ('path', 'M 11 25 A 13 13 0 0 1 37 25 Z'),
            ('path', 'M 17 13 L 13.5 7.5'),
            ('path', 'M 31 13 L 34.5 7.5'),
            ('circle', (18.5, 19.5, 1.5)),
            ('circle', (29.5, 19.5, 1.5)),
            ('path', 'M 11 28 H 37'),
        ]
    },
    "linux": {
        "name": "Linux",
        "category": "Tools & Platforms",
        "elements": [
            ('path', 'M 20 14 C 20 10 28 10 28 14'),
            ('path', 'M 21 16 L 24 19 L 27 16 Z'),
            ('circle', (22, 13, 1)),
            ('circle', (26, 13, 1)),
            ('path', 'M 20 14 C 15 17 12 24 12 32 C 12 37 14 40 19 40 C 22 40 26 40 29 40 C 34 40 36 37 36 32 C 36 24 33 17 28 14'),
            ('path', 'M 12 27 C 8 29 7 33 10 35 C 13 36 14 33 14 30'),
            ('path', 'M 36 27 C 40 29 41 33 38 35 C 35 36 34 33 34 30'),
            ('path', 'M 18 28 C 18 24 30 24 30 28 C 30 35 18 35 18 28'),
            ('path', 'M 15 40 C 13 42 16 43 19 42'),
            ('path', 'M 33 40 C 35 42 32 43 29 42'),
        ]
    }
}

def generate_static_svg(key, data):
    elements_xml = []
    for elem in data["elements"]:
        etype = elem[0]
        if etype == 'path':
            elements_xml.append(f'  <path d="{elem[1]}" />')
        elif etype == 'circle':
            cx, cy, r = elem[1]
            elements_xml.append(f'  <circle cx="{cx}" cy="{cy}" r="{r}" />')
        elif etype == 'ellipse':
            cx, cy, rx, ry, deg = elem[1]
            if deg == 0:
                elements_xml.append(f'  <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" />')
            else:
                elements_xml.append(f'  <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" transform="rotate({deg} {cx} {cy})" />')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48" fill="none" stroke="#2F80ED" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-label="{data["name"]}">
{chr(10).join(elements_xml)}
</svg>'''

def generate_animated_svg(key, data, delay_ms=0):
    delay_s = delay_ms / 1000.0
    bg_elements_xml = []
    anim_elements_xml = []

    for i, elem in enumerate(data["elements"]):
        elem_delay = delay_s + (i * 0.08)
        elem_delay_ms = int(elem_delay * 1000)
        etype = elem[0]

        if etype == 'path':
            d = elem[1]
            bg_elements_xml.append(f'    <path d="{d}" class="blueprint-bg" />')
            anim_elements_xml.append(f'''    <path d="{d}" class="blueprint-draw" pathLength="100" style="animation-delay: {elem_delay_ms}ms;">
      <animate attributeName="stroke-dashoffset" values="100; 100; 0; 0; 100; 100" keyTimes="0; 0.05; 0.35; 0.75; 0.90; 1" dur="4s" repeatCount="indefinite" begin="{elem_delay:.2f}s" />
      <animate attributeName="opacity" values="0; 1; 1; 1; 0; 0" keyTimes="0; 0.05; 0.35; 0.75; 0.90; 1" dur="4s" repeatCount="indefinite" begin="{elem_delay:.2f}s" />
    </path>''')
        elif etype == 'circle':
            cx, cy, r = elem[1]
            bg_elements_xml.append(f'    <circle cx="{cx}" cy="{cy}" r="{r}" class="blueprint-bg" />')
            anim_elements_xml.append(f'''    <circle cx="{cx}" cy="{cy}" r="{r}" class="blueprint-draw" pathLength="100" style="animation-delay: {elem_delay_ms}ms;">
      <animate attributeName="stroke-dashoffset" values="100; 100; 0; 0; 100; 100" keyTimes="0; 0.05; 0.35; 0.75; 0.90; 1" dur="4s" repeatCount="indefinite" begin="{elem_delay:.2f}s" />
      <animate attributeName="opacity" values="0; 1; 1; 1; 0; 0" keyTimes="0; 0.05; 0.35; 0.75; 0.90; 1" dur="4s" repeatCount="indefinite" begin="{elem_delay:.2f}s" />
    </circle>''')
        elif etype == 'ellipse':
            cx, cy, rx, ry, deg = elem[1]
            rot = f' transform="rotate({deg} {cx} {cy})"' if deg != 0 else ''
            bg_elements_xml.append(f'    <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"{rot} class="blueprint-bg" />')
            anim_elements_xml.append(f'''    <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"{rot} class="blueprint-draw" pathLength="100" style="animation-delay: {elem_delay_ms}ms;">
      <animate attributeName="stroke-dashoffset" values="100; 100; 0; 0; 100; 100" keyTimes="0; 0.05; 0.35; 0.75; 0.90; 1" dur="4s" repeatCount="indefinite" begin="{elem_delay:.2f}s" />
      <animate attributeName="opacity" values="0; 1; 1; 1; 0; 0" keyTimes="0; 0.05; 0.35; 0.75; 0.90; 1" dur="4s" repeatCount="indefinite" begin="{elem_delay:.2f}s" />
    </ellipse>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48" fill="none" stroke="#2F80ED" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-label="{data["name"]}">
  <style>
    .blueprint-bg {{
      stroke: #2F80ED;
      opacity: 0.18;
      stroke-width: 2;
    }}
    .blueprint-draw {{
      stroke: #2F80ED;
      stroke-width: 2;
      stroke-dasharray: 100;
      stroke-dashoffset: 100;
      opacity: 0;
      animation: blueprintDraw 4s cubic-bezier(0.4, 0, 0.2, 1) infinite;
    }}
    @keyframes blueprintDraw {{
      0% {{
        stroke-dashoffset: 100;
        opacity: 0;
      }}
      5% {{
        opacity: 1;
      }}
      35% {{
        stroke-dashoffset: 0;
        opacity: 1;
      }}
      75% {{
        stroke-dashoffset: 0;
        opacity: 1;
      }}
      90% {{
        stroke-dashoffset: 100;
        opacity: 0;
      }}
      100% {{
        stroke-dashoffset: 100;
        opacity: 0;
      }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .blueprint-draw {{
        animation: none;
        stroke-dashoffset: 0;
        opacity: 1;
      }}
      .blueprint-bg {{
        display: none;
      }}
    }}
  </style>
  <g class="blueprint-base">
{chr(10).join(bg_elements_xml)}
  </g>
  <g class="blueprint-active">
{chr(10).join(anim_elements_xml)}
  </g>
</svg>'''


def generate_hero_banner():
    return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 220" width="100%" height="220" fill="none">
  <defs>
    <linearGradient id="cardBg" x1="0" y1="0" x2="880" y2="220" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0E0E12" />
      <stop offset="100%" stop-color="#0A0A0C" />
    </linearGradient>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#18181D" stroke-width="0.75" />
      <circle cx="24" cy="0" r="1" fill="#202026" />
    </pattern>
    <filter id="accentGlow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="4" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
  </defs>

  <rect x="1" y="1" width="878" height="218" rx="12" fill="url(#cardBg)" stroke="#222226" stroke-width="1.5" />
  <rect x="2" y="2" width="876" height="216" rx="11" fill="url(#grid)" opacity="0.8" />

  <g font-family="'Geist Mono', 'SF Mono', 'Fira Code', monospace" font-size="11" letter-spacing="1">
    <rect x="28" y="24" width="118" height="22" rx="4" fill="#141419" stroke="#222226" stroke-width="1" />
    <circle cx="40" cy="35" r="3.5" fill="#2F80ED" filter="url(#accentGlow)">
      <animate attributeName="opacity" values="1;0.4;1" dur="3s" repeatCount="indefinite" />
    </circle>
    <text x="50" y="39" fill="#86868B" font-size="9.5" font-weight="600">STATUS / ACTIVE</text>
    <text x="852" y="39" text-anchor="end" fill="#515155" font-size="9.5">GCELT · KOLKATA [22.57°N, 88.36°E]</text>
  </g>

  <g transform="translate(28, 62)">
    <text x="0" y="18" fill="#2F80ED" font-family="'Geist Mono', 'SF Mono', monospace" font-size="12" font-weight="600" letter-spacing="1.5">ENGINEERING PROFILE</text>
    <text x="0" y="56" fill="#F5F5F7" font-family="'Geist', 'Inter', -apple-system, sans-serif" font-size="34" font-weight="700" letter-spacing="-0.5">SWARNENDU ROY</text>
    <text x="0" y="86" fill="#86868B" font-family="'Geist', 'Inter', -apple-system, sans-serif" font-size="15" font-weight="400">
      Software Developer <tspan fill="#3E3E46">|</tspan> Practical Products &amp; Thoughtful Systems
    </text>
    <text x="0" y="118" fill="#F5F5F7" font-family="'Geist', 'Inter', -apple-system, sans-serif" font-size="13.5" font-weight="400">
      "I build real products that solve real problems — without unnecessary complexity."
    </text>
  </g>

  <g transform="translate(670, 48)" opacity="0.85">
    <path d="M 10 70 H 60 C 80 70 90 40 110 40 H 160" stroke="#222228" stroke-width="1.5" fill="none" />
    <path d="M 60 20 V 70" stroke="#222228" stroke-width="1.5" fill="none" />
    <path d="M 110 40 V 100" stroke="#222228" stroke-width="1.5" fill="none" />
    <path d="M 110 40 C 130 40 140 10 165 10" stroke="#2F80ED" stroke-width="1.5" stroke-dasharray="3 3" fill="none" />
    <circle cx="10" cy="70" r="3" fill="#515155" />
    <circle cx="60" cy="20" r="3" fill="#515155" />
    <circle cx="60" cy="70" r="4" fill="#222228" stroke="#2F80ED" stroke-width="1" />
    <circle cx="110" cy="40" r="7" fill="#131317" stroke="#2F80ED" stroke-width="2" />
    <circle cx="110" cy="40" r="3" fill="#2F80ED" />
    <circle cx="110" cy="100" r="3" fill="#515155" />
    <circle cx="160" cy="40" r="3" fill="#515155" />
    <circle cx="165" cy="10" r="3" fill="#2F80ED" />
    <text x="110" y="24" text-anchor="middle" fill="#515155" font-family="'Geist Mono', monospace" font-size="8">NODE::CORE</text>
    <text x="165" y="115" text-anchor="end" fill="#313136" font-family="'Geist Mono', monospace" font-size="8">SYS.OK</text>
  </g>

  <line x1="28" y1="210" x2="852" y2="210" stroke="#1A1A20" stroke-width="1" />
  <line x1="28" y1="210" x2="98" y2="210" stroke="#2F80ED" stroke-width="2" />
</svg>'''

def generate_divider_svg():
    return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 20" width="100%" height="20" fill="none">
  <line x1="0" y1="10" x2="880" y2="10" stroke="#222226" stroke-width="1" />
  <circle cx="440" cy="10" r="3" fill="#0A0A0C" stroke="#2F80ED" stroke-width="1.5" />
  <circle cx="440" cy="10" r="1" fill="#2F80ED" />
  <path d="M 0 6 V 14 M 4 10 H -4" stroke="#313136" stroke-width="1" />
  <path d="M 880 6 V 14 M 884 10 H 876" stroke="#313136" stroke-width="1" />
</svg>'''

def generate_project_card_svg(number, name, category, desc, tags, is_flagship=False):
    card_bg = "#131317" if is_flagship else "#0E0E12"
    border_color = "#2F80ED" if is_flagship else "#222226"

    wireframe_svg = ""
    if name == "ANNOTA":
        wireframe_svg = '''
        <g transform="translate(560, 24)" opacity="0.9">
          <rect x="0" y="0" width="130" height="96" rx="4" fill="#0A0A0C" stroke="#2F80ED" stroke-width="1.5" />
          <line x1="12" y1="14" x2="45" y2="14" stroke="#2F80ED" stroke-width="2" />
          <line x1="12" y1="26" x2="118" y2="26" stroke="#222228" stroke-width="1.5" />
          <line x1="12" y1="36" x2="118" y2="36" stroke="#222228" stroke-width="1.5" />
          <line x1="12" y1="46" x2="90" y2="46" stroke="#222228" stroke-width="1.5" />
          <rect x="10" y="54" width="70" height="12" rx="2" fill="rgba(47, 128, 237, 0.18)" stroke="#2F80ED" stroke-width="1" stroke-dasharray="2 2" />
          <line x1="14" y1="60" x2="74" y2="60" stroke="#2F80ED" stroke-width="1" />
          <line x1="80" y1="60" x2="105" y2="60" stroke="#2F80ED" stroke-width="1" />
          <circle cx="108" cy="60" r="3" fill="#2F80ED" />
          <rect x="94" y="68" width="30" height="18" rx="2" fill="#131317" stroke="#2F80ED" stroke-width="1" />
          <line x1="98" y1="74" x2="118" y2="74" stroke="#86868B" stroke-width="1" />
          <line x1="98" y1="80" x2="112" y2="80" stroke="#86868B" stroke-width="1" />
          <text x="65" y="112" text-anchor="middle" fill="#515155" font-family="'Geist Mono', monospace" font-size="8">OFFLINE-FIRST · NATIVE</text>
        </g>
        '''
    elif name == "BRACKETX":
        wireframe_svg = '''
        <g transform="translate(560, 24)" opacity="0.95">
          <rect x="0" y="0" width="130" height="96" rx="6" fill="#0A0A0C" stroke="#222228" stroke-width="1.5" />
          <!-- Bracket Tree: Round 1 (Quarterfinals) -->
          <line x1="12" y1="22" x2="28" y2="22" stroke="#2F80ED" stroke-width="1.5" />
          <line x1="12" y1="36" x2="28" y2="36" stroke="#515155" stroke-width="1.5" />
          <line x1="28" y1="22" x2="28" y2="36" stroke="#2F80ED" stroke-width="1.5" />
          <line x1="28" y1="29" x2="48" y2="29" stroke="#2F80ED" stroke-width="1.5" />
          <circle cx="28" cy="22" r="2" fill="#2F80ED" />

          <line x1="12" y1="58" x2="28" y2="58" stroke="#515155" stroke-width="1.5" />
          <line x1="12" y1="72" x2="28" y2="72" stroke="#2F80ED" stroke-width="1.5" />
          <line x1="28" y1="58" x2="28" y2="72" stroke="#2F80ED" stroke-width="1.5" />
          <line x1="28" y1="65" x2="48" y2="65" stroke="#2F80ED" stroke-width="1.5" />
          <circle cx="28" cy="72" r="2" fill="#2F80ED" />

          <!-- Semifinals to Finals -->
          <line x1="48" y1="29" x2="48" y2="65" stroke="#2F80ED" stroke-width="1.5" />
          <line x1="48" y1="47" x2="72" y2="47" stroke="#2F80ED" stroke-width="2" />
          <circle cx="48" cy="47" r="3" fill="#131317" stroke="#2F80ED" stroke-width="1.5" />
          <circle cx="48" cy="47" r="1.5" fill="#2F80ED" />

          <!-- Finals Trophy Box -->
          <rect x="74" y="34" width="44" height="26" rx="4" fill="#131317" stroke="#2F80ED" stroke-width="1.5" />
          <!-- Trophy Icon inside -->
          <path d="M 88 41 H 104 V 47 C 104 50.5 100 52 96 52 C 92 52 88 50.5 88 47 Z" fill="rgba(47, 128, 237, 0.2)" stroke="#2F80ED" stroke-width="1" />
          <line x1="96" y1="52" x2="96" y2="56" stroke="#2F80ED" stroke-width="1" />
          <line x1="92" y1="56" x2="100" y2="56" stroke="#2F80ED" stroke-width="1" />
          <path d="M 88 43 H 85 C 84 43 84 46 86 47 L 88 47" stroke="#2F80ED" stroke-width="0.8" fill="none" />
          <path d="M 104 43 H 107 C 108 43 108 46 106 47 L 104 47" stroke="#2F80ED" stroke-width="0.8" fill="none" />

          <text x="65" y="112" text-anchor="middle" fill="#515155" font-family="'Geist Mono', monospace" font-size="8">TOURNAMENT ENGINE · COMPOSE</text>
        </g>
        '''
    elif "PORTFOLIO" in name:
        wireframe_svg = '''
        <g transform="translate(560, 24)" opacity="0.9">
          <rect x="0" y="0" width="130" height="96" rx="4" fill="#0A0A0C" stroke="#222228" stroke-width="1.5" />
          <line x1="0" y1="16" x2="130" y2="16" stroke="#1A1A22" stroke-width="1" />
          <circle cx="8" cy="8" r="2" fill="#313136" />
          <circle cx="15" cy="8" r="2" fill="#313136" />
          <circle cx="22" cy="8" r="2" fill="#313136" />
          <circle cx="65" cy="54" r="12" fill="#131317" stroke="#2F80ED" stroke-width="1" />
          <circle cx="65" cy="54" r="4" fill="#2F80ED" />
          <line x1="25" y1="40" x2="53" y2="50" stroke="#222228" stroke-width="1" />
          <circle cx="25" cy="40" r="3" fill="#515155" />
          <line x1="105" y1="40" x2="77" y2="50" stroke="#222228" stroke-width="1" />
          <circle cx="105" cy="40" r="3" fill="#515155" />
          <line x1="65" y1="66" x2="65" y2="82" stroke="#222228" stroke-width="1" />
          <circle cx="65" cy="82" r="3" fill="#515155" />
          <text x="65" y="112" text-anchor="middle" fill="#515155" font-family="'Geist Mono', monospace" font-size="8">DESIGN SYSTEM · VANILLA</text>
        </g>
        '''

    tag_pills = []
    x_offset = 24
    for tag in tags:
        pill_w = len(tag) * 7.2 + 16
        tag_pills.append(f'''
        <g transform="translate({x_offset}, 105)">
          <rect width="{pill_w}" height="20" rx="3" fill="#18181D" stroke="#222228" stroke-width="1" />
          <text x="{pill_w/2}" y="13.5" text-anchor="middle" fill="#86868B" font-family="'Geist Mono', monospace" font-size="9" font-weight="600" letter-spacing="0.5">{tag}</text>
        </g>
        ''')
        x_offset += pill_w + 8

    card_h = 142
    clean_cat = category.replace('&', '&amp;')
    clean_desc = desc.replace('&', '&amp;')
    clean_name = name.replace('&', '&amp;')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 740 {card_h}" width="100%" height="{card_h}" fill="none">
  <rect x="1" y="1" width="738" height="{card_h-2}" rx="8" fill="{card_bg}" stroke="{border_color}" stroke-width="{1.5 if is_flagship else 1}" />

  <g transform="translate(24, 28)">
    <text x="0" y="0" fill="#2F80ED" font-family="'Geist Mono', monospace" font-size="11" font-weight="600" letter-spacing="1">{number} / {clean_cat}</text>
  </g>

  <g transform="translate(24, 56)">
    <text x="0" y="0" fill="#F5F5F7" font-family="'Geist', 'Inter', -apple-system, sans-serif" font-size="20" font-weight="700" letter-spacing="-0.3">{clean_name}</text>
  </g>

  <g transform="translate(24, 82)">
    <text x="0" y="0" fill="#86868B" font-family="'Geist', 'Inter', -apple-system, sans-serif" font-size="13" font-weight="400">{clean_desc}</text>
  </g>

  {"".join(tag_pills)}

  {wireframe_svg}
</svg>'''

def generate_languages_card_svg():
    """Generates an editorial language distribution card matching the design system."""
    return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 180" width="100%" height="180" fill="none">
  <rect x="1" y="1" width="418" height="178" rx="8" fill="#131317" stroke="#222226" stroke-width="1" />

  <g transform="translate(20, 24)">
    <text x="0" y="0" fill="#2F80ED" font-family="'Geist Mono', monospace" font-size="10" font-weight="600" letter-spacing="1">SYSTEM METRICS / STACK</text>
    <text x="0" y="24" fill="#F5F5F7" font-family="'Geist', 'Inter', sans-serif" font-size="15" font-weight="600">Core Language Distribution</text>
  </g>

  <!-- Progress bar composite: total width 380 -->
  <g transform="translate(20, 68)">
    <!-- Background track -->
    <rect x="0" y="0" width="380" height="8" rx="4" fill="#1A1A22" />
    <!-- Kotlin segment (Blue) ~69% (262px) -->
    <rect x="0" y="0" width="262" height="8" rx="4" fill="#2F80ED" />
    <!-- TypeScript segment (Cyan) ~11.5% (44px) -->
    <rect x="264" y="0" width="44" height="8" rx="0" fill="#38BDF8" />
    <!-- PostgreSQL / SQL segment (Indigo) ~6.1% (23px) -->
    <rect x="310" y="0" width="23" height="8" rx="0" fill="#818CF8" />
    <!-- Web & Python segment (Muted Slate) ~13.4% (45px) -->
    <rect x="335" y="0" width="45" height="8" rx="4" fill="#515155" />
  </g>

  <!-- Legend 2x2 grid -->
  <g transform="translate(20, 102)" font-family="'Geist Mono', monospace" font-size="11">
    <!-- Kotlin -->
    <circle cx="4" cy="5" r="4" fill="#2F80ED" />
    <text x="16" y="9" fill="#F5F5F7">Kotlin <tspan fill="#86868B">69.0% (Annota · BracketX)</tspan></text>

    <!-- TypeScript -->
    <circle cx="214" cy="5" r="4" fill="#38BDF8" />
    <text x="226" y="9" fill="#F5F5F7">TypeScript <tspan fill="#86868B">11.5% (Web Portal)</tspan></text>

    <!-- PostgreSQL / SQL -->
    <circle cx="4" cy="31" r="4" fill="#818CF8" />
    <text x="16" y="35" fill="#F5F5F7">PostgreSQL <tspan fill="#86868B">6.1% (RLS &amp; Schema)</tspan></text>

    <!-- Web & Python -->
    <circle cx="214" cy="31" r="4" fill="#515155" />
    <text x="226" y="35" fill="#F5F5F7">Web &amp; Python <tspan fill="#86868B">13.4% (UI &amp; Scripts)</tspan></text>
  </g>

  <!-- Bottom timestamp / source -->
  <g transform="translate(20, 162)">
    <text x="0" y="0" fill="#3E3E46" font-family="'Geist Mono', monospace" font-size="9">METRIC::GITHUB_SRC_ANALYSIS · 8 PUBLIC REPOS</text>
  </g>
</svg>'''

def generate_activity_card_svg():
    """Generates an engineering cadence & active repository focus card."""
    return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 180" width="100%" height="180" fill="none">
  <rect x="1" y="1" width="418" height="178" rx="8" fill="#131317" stroke="#222226" stroke-width="1" />

  <g transform="translate(20, 24)">
    <text x="0" y="0" fill="#2F80ED" font-family="'Geist Mono', monospace" font-size="10" font-weight="600" letter-spacing="1">ENGINEERING CADENCE</text>
    <text x="0" y="24" fill="#F5F5F7" font-family="'Geist', 'Inter', sans-serif" font-size="15" font-weight="600">Product Development Status</text>
  </g>

  <!-- Status Rows -->
  <g transform="translate(20, 68)" font-family="'Geist Mono', monospace" font-size="11">
    <!-- Active Repository -->
    <text x="0" y="10" fill="#86868B">CURRENT SPRINT</text>
    <text x="140" y="10" fill="#F5F5F7" font-weight="600">stackbyRoy/BracketX</text>
    <rect x="320" y="0" width="60" height="16" rx="3" fill="rgba(47, 128, 237, 0.15)" stroke="#2F80ED" stroke-width="0.75" />
    <text x="350" y="11" text-anchor="middle" fill="#2F80ED" font-size="9" font-weight="600">ACTIVE</text>

    <!-- Architecture Focus -->
    <text x="0" y="36" fill="#86868B">CORE FOCUS</text>
    <text x="140" y="36" fill="#F5F5F7">Tournament Engine &amp; Sync</text>
    <text x="320" y="36" fill="#515155" font-size="10">Supabase</text>

    <!-- Shipping Philosophy -->
    <text x="0" y="62" fill="#86868B">METHODOLOGY</text>
    <text x="140" y="62" fill="#F5F5F7">Mobile-First Arch</text>
    <text x="320" y="62" fill="#515155" font-size="10">Compose UI</text>
  </g>

  <!-- Bottom cadence indicator -->
  <g transform="translate(20, 162)">
    <circle cx="4" cy="-3" r="3" fill="#2F80ED" />
    <text x="14" y="0" fill="#86868B" font-family="'Geist Mono', monospace" font-size="9">CADENCE: SYSTEMATIC &amp; INCREMENTAL COMMITS</text>
    <text x="380" y="0" text-anchor="end" fill="#3E3E46" font-family="'Geist Mono', monospace" font-size="9">BUILD: 200 OK</text>
  </g>
</svg>'''

def main():
    print("Generating assets...")
    os.makedirs('assets/icons/static', exist_ok=True)
    os.makedirs('assets/icons/animated', exist_ok=True)
    os.makedirs('assets/branding', exist_ok=True)
    os.makedirs('assets/cards', exist_ok=True)
    os.makedirs('assets/activity', exist_ok=True)

    # 1. Static and Animated SVGs for all 14 icons
    for idx, (key, data) in enumerate(ICONS_DATA.items()):
        static_svg = generate_static_svg(key, data)
        with open(f'assets/icons/static/{key}.svg', 'w', encoding='utf-8') as f:
            f.write(static_svg)

        delay_ms = (idx % 4) * 120
        animated_svg = generate_animated_svg(key, data, delay_ms=delay_ms)
        with open(f'assets/icons/animated/{key}.svg', 'w', encoding='utf-8') as f:
            f.write(animated_svg)

    print(f"Generated {len(ICONS_DATA)} static and animated SVG icons.")

    # 2. Hero Banner
    hero_svg = generate_hero_banner()
    with open('assets/branding/hero_header.svg', 'w', encoding='utf-8') as f:
        f.write(hero_svg)

    # 3. Divider
    divider_svg = generate_divider_svg()
    with open('assets/branding/divider.svg', 'w', encoding='utf-8') as f:
        f.write(divider_svg)
    print("Generated Hero Banner and Divider.")

    # 4. Project Showcase Cards
    annota_card = generate_project_card_svg(
        number="01",
        name="ANNOTA",
        category="FLAGSHIP PRODUCT · ANDROID",
        desc="A focused, offline-first Android PDF reading & annotation workspace where the document remains untouched.",
        tags=["KOTLIN", "ANDROID", "ROOM", "OFFLINE-FIRST"],
        is_flagship=True
    )
    with open('assets/cards/annota_card.svg', 'w', encoding='utf-8') as f:
        f.write(annota_card)

    bracketx_card = generate_project_card_svg(
        number="02",
        name="BRACKETX",
        category="TOURNAMENT PLATFORM",
        desc="A mobile-first tournament platform with automated draws, real-time match progression, and live sync.",
        tags=["KOTLIN", "COMPOSE", "SUPABASE", "TYPESCRIPT"],
        is_flagship=False
    )
    with open('assets/cards/bracketx_card.svg', 'w', encoding='utf-8') as f:
        f.write(bracketx_card)

    portfolio_card = generate_project_card_svg(
        number="03",
        name="PORTFOLIO",
        category="DESIGN SYSTEM & MANIFESTO",
        desc="Personal portfolio website & visual representation of purposeful engineering and restraint.",
        tags=["HTML5", "VANILLA CSS", "JAVASCRIPT"],
        is_flagship=False
    )
    with open('assets/cards/portfolio_card.svg', 'w', encoding='utf-8') as f:
        f.write(portfolio_card)

    print("Generated project cards.")

    # 5. Activity Cards
    lang_card = generate_languages_card_svg()
    with open('assets/activity/languages.svg', 'w', encoding='utf-8') as f:
        f.write(lang_card)

    activity_card = generate_activity_card_svg()
    with open('assets/activity/cadence.svg', 'w', encoding='utf-8') as f:
        f.write(activity_card)
    print("Generated activity cards.")

if __name__ == "__main__":
    main()
