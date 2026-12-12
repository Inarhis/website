"""Builds the 2026 project pages (Lantern Market, Bestiary UI, Night Bus Stop)
from the existing Hovercore page so they share its head, nav and footer.
Run from the repo root:  python3 source/new_project_pages.py
"""
import html, re, struct
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / 'docs'
TEMPLATE = (DOCS / 'projects' / 'hovercore.html').read_text()
HEAD, _, rest = TEMPLATE.partition('  <main id="main">')
_, _, FOOT = rest.partition('  </main>')


def size(path):
    """Pixel size of a JPEG, PNG or SVG in docs/, for width/height attributes."""
    p = DOCS / path
    data = p.read_bytes()
    if p.suffix == '.svg':
        m = re.search(rb"width='(\d+)' height='(\d+)'", data)
        return int(m[1]), int(m[2])
    if data[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', data[16:24])
    i = 2
    while i < len(data):
        marker, length = data[i + 1], struct.unpack('>H', data[i + 2:i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack('>HH', data[i + 5:i + 9]); return w, h
        i += 2 + length
    raise ValueError(path)


def head(slug, title, desc, cover):
    h = HEAD
    h = h.replace('<title>Hovercore | Jianne Soto</title>', f'<title>{title} | Jianne Soto</title>')
    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m[1] + html.escape(desc), h)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m[1] + html.escape(desc), h)
    h = h.replace('og:title" content="Hovercore | Jianne Soto"', f'og:title" content="{title} | Jianne Soto"')
    h = h.replace('projects/hovercore.html', f'projects/{slug}.html')
    h = h.replace('images/web/Hovercore.jpg', cover)
    return h


def viewer(heading, shots, note=''):
    n = len(shots)
    slides, thumbs = [], []
    for i, (src, name, text) in enumerate(shots):
        w, h = size(src)
        slides.append(f'''          <figure class="slide{' is-active' if i == 0 else ''}" data-i="{i}">
            <button class="shot" type="button" aria-label="Enlarge: {name}"><img src="../{src}" alt="{name}: {text}" width="{w}" height="{h}" loading="{'eager' if i == 0 else 'lazy'}" decoding="async" /></button>
            <figcaption><span class="count">{i + 1} / {n}</span><strong>{name}</strong><span class="desc">{text}</span></figcaption>
          </figure>''')
        active, current = (' is-active', ' aria-current="true"') if i == 0 else ('', '')
        thumbs.append(f'<button class="thumb{active}" type="button" data-i="{i}" aria-label="Show {name}"{current}><img src="../{src}" alt="" loading="lazy" decoding="async" /></button>')
    bar = '' if n < 2 else f'''
        <div class="viewer-bar">
          <button class="nav-btn" type="button" data-step="-1" aria-label="Previous image">◀</button>
          <div class="thumbs">{''.join(thumbs)}</div>
          <button class="nav-btn" type="button" data-step="1" aria-label="Next image">▶</button>
        </div>'''
    note_html = f'\n        <p class="gallery-note">{note}</p>' if note else ''
    return f'''
      <section class="viewer-section">
        <h2 class="eh-subtitle">{heading}</h2>{note_html}
        <div class="viewer{' single' if n == 1 else ''}" data-viewer>
          <div class="stage">
{chr(10).join(slides)}
          </div>{bar}
        </div>
      </section>
'''


def text_section(heading, body):
    return f'''
      <section class="case-block">
        <h2 class="eh-subtitle">{heading}</h2>
        {body}
      </section>
'''


def embed(heading, src, title, note):
    return f'''
      <section class="case-block">
        <h2 class="eh-subtitle">{heading}</h2>
        <p class="gallery-note">{note}</p>
        <div class="embed"><iframe src="{src}" title="{title}" loading="lazy"></iframe></div>
      </section>
'''


def page(p, nxt):
    w, h = size(p['cover'])
    info = ''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in p['info'])
    btn = f'<a href="{p["play"][0]}" class="eh-btn">{p["play"][1]}</a>'
    body = f'''  <main id="main">
    <!-- PROJECT CONTENT -->
    <article class="project-page px light">
      <a class="crumb" href="../projects.html">◀ All projects</a>

      <header class="project-hero">
        <div class="hero-text">
          <h1>{p['title']}</h1>
          <p class="project-intro">{p['intro']}</p>
          <dl class="project-info">{info}</dl>
          <div class="buttons">
            {btn}
          </div>
        </div>
        <div class="main-image">
          <img src="../{p['cover']}" alt="{p['title']} cover image" width="{w}" height="{h}" fetchpriority="high" />
        </div>
      </header>
{''.join(p['sections'])}
      <nav class="project-end" aria-label="More projects">
        <a href="../projects.html" class="back-link">◀ Back to Projects</a>
        <a href="{nxt[0]}.html" class="eh-btn next-btn">Next: {nxt[1]} ▶</a>
      </nav>
    </article>
'''
    out = head(p['slug'], p['plain'], p['desc'], p['cover']) + body + '  </main>' + FOOT
    (DOCS / 'projects' / f"{p['slug']}.html").write_text(out)
    print('wrote', p['slug'])


PAGES = [
    dict(
        slug='lantern-market', title='Lantern Market', plain='Lantern Market', cover='images/web/LanternMarket.jpg',
        desc='Cozy browser game about running a stall at a forest night market. Spirits ask for items through picture bubbles, and the player combines matching items before their patience runs out.',
        intro='<strong>Lantern Market</strong> is a cozy browser game about running a stall at a forest night market. Ghostly hamster and frog spirits float up with picture requests, and the player combines items whose icons match before each spirit’s patience runs out. It runs on an HTML5 canvas at 320 × 180, every sprite is drawn from code, and it plays with a mouse, touch, or keyboard.',
        info=[('Year', '2026'), ('Role', 'Creative direction · Feedback'), ('Made with', 'AI assistance (Claude)'), ('Tools', 'HTML5 Canvas · JavaScript · Web Audio')],
        play=('../games/lantern-market/index.html', '▶ Play in Browser'),
        sections=[
            embed('Play it here', '../games/lantern-market/index.html?embed=1', 'Lantern Market game',
                  'Tap a spirit, add up to two items whose icons match its bubble, then press Give. Keys: 1 to 5 add items, Enter gives, arrow keys switch spirits.'),
            text_section('Design breakdown', '''<ul class="case-list">
          <li><strong>Core loop.</strong> Read a request, build an order from up to two items, serve it before the patience bar empties. Exact matches pay 2 moonstones per icon plus a speed bonus of up to 3.</li>
          <li><strong>Readable requests.</strong> Requests use five icon tags (warm, sweet, glowing, earthy, cool) instead of item names, so the player learns what each item means rather than memorizing recipes.</li>
          <li><strong>Pacing across three nights.</strong> Each night adds one item and one spirit, raises the moonstone goal (12, 22, 32), shortens patience, and makes two icon orders more common.</li>
          <li><strong>Forgiving failure.</strong> A wrong order costs 3 seconds of patience instead of ending the order, and a missed goal replays only that night.</li>
          <li><strong>Feedback.</strong> Correct orders get a chime, a hop and a particle burst. Wrong orders get a low tone and a shake. Score text sits in an HTML layer over the canvas so it stays crisp at any size.</li>
          <li><strong>Spirit look.</strong> Each spirit is a hamster or frog with a wispy ghost tail instead of feet. It is drawn slightly see-through with a soft colored glow, and two tail frames alternate so it flutters as it hovers.</li>
          <li><strong>Spooky music.</strong> The soundtrack is synthesized live with Web Audio: a low, slowly breathing drone, a music-box melody in A minor with an echo, and an occasional ghostly whistle. It starts on the first tap and follows the mute button.</li>
          <li><strong>Collection.</strong> Serving a spirit for the first time unlocks its bestiary page, which is saved between visits.</li>
        </ul>'''),
        ],
    ),
    dict(
        slug='bestiary-ui', title='Walk With Us: Bestiary UI', plain='Bestiary UI Case Study', cover='images/bestiary/final-desktop.jpg',
        desc='UI case study for the Walk With Us bestiary, the courier’s only guide through a haunted forest: wireframes, a two-page journal layout, and a working prototype.',
        intro='<strong>The bestiary</strong> is the courier’s only guide in <em>Walk With Us</em>, so it has to be quick to scan in the middle of a scene and pleasant to read when the player stops to look. This case study follows it from two wireframe directions to a working journal-style prototype that uses the game’s concept art.',
        info=[('Year', '2026'), ('Role', 'Creative direction · Feedback'), ('Made with', 'AI assistance (Claude)'), ('Tools', 'HTML · CSS · JavaScript')],
        play=('../prototypes/bestiary/index.html', '▶ Try the Prototype'),
        sections=[
            text_section('The problem', '''<p class="case-text">Players meet creatures one at a time while crossing the forest, and need to check what a creature is and where it was found without losing their place. A plain list hides everything behind a full-screen page, which makes comparing creatures slow.</p>
        <ul class="case-list">
          <li><strong>Goal 1:</strong> find any discovered creature in two actions or fewer.</li>
          <li><strong>Goal 2:</strong> show progress and undiscovered entries without spoiling them.</li>
          <li><strong>Goal 3:</strong> work with a mouse, touch, and the keyboard, and fit the game’s hand-drawn mood.</li>
        </ul>'''),
            viewer('Wireframes', [
                ('images/bestiary/wireframe-a.svg', 'Version A: List and Detail', 'A scrolling list opens each creature full screen. Simple to build, but every entry takes the player away from the index.'),
                ('images/bestiary/wireframe-b.svg', 'Version B: Journal Spread', 'The index and the open entry sit side by side like two pages of a field journal, so players can compare creatures without backtracking. This is the direction I took forward.'),
            ]),
            viewer('Final design', [
                ('images/bestiary/final-desktop.jpg', 'Desktop Journal Spread', 'Filter tabs, a progress bar, and a three-column grid on the left page. The open entry shows the concept art as a taped photo, tags for type and location, quick facts, and a handwritten field note.'),
                ('images/bestiary/final-mobile.jpg', 'Mobile Layout', 'On phones the spread becomes two screens: the index, then the entry with a back link, using the same components.'),
            ]),
            text_section('Design decisions', '''<ul class="case-list">
          <li><strong>Locked entries stay visible</strong> as hatched cards with a hint about where to look, so the grid doubles as a checklist.</li>
          <li><strong>NEW badges fade</strong> once an entry has been looked at, and a New filter collects unread pages.</li>
          <li><strong>Keyboard and controller style navigation:</strong> arrow keys move through the grid and update the open page live, and Enter opens the entry.</li>
          <li><strong>Paper, ink, and one accent color</strong> (the Fox Spirit’s teal) keep the UI calm next to the dark concept art.</li>
        </ul>'''),
            text_section('Playtest plan', '''<p class="case-text">Next step: test the prototype with five players using these tasks, and note time on task and where people hesitate.</p>
        <ul class="case-list">
          <li>Find out where the Gem Entity was found.</li>
          <li>Tell how many creatures are still undiscovered.</li>
          <li>Show only creatures you have not read yet.</li>
          <li>On a phone, open the Fox Spirit and get back to the list.</li>
        </ul>'''),
            embed('Try the prototype', '../prototypes/bestiary/index.html?embed=1', 'Bestiary UI prototype',
                  'Click a creature to open its page, or use the arrow keys and Enter.'),
        ],
    ),
    dict(
        slug='night-bus-stop', title='Night Bus Stop', plain='Night Bus Stop', cover='images/web/NightBusStop.jpg',
        desc='Stylized low-poly 3D scene of a lived-in forest bus stop at night, with a sleeping cat, flyers, puddles and fireflies, modeled, lit and rendered in Blender EEVEE.',
        intro='<strong>Night Bus Stop</strong> is a stylized low-poly environment about the last stop on a forest road. The goal was a scene that feels lived in rather than placed: poles lean, paint is patchy, flyers are taped to the glass, leaves gather on the curb, and a cat has claimed the bench while someone’s backpack waits for the bus. Warm lamp light sits against a cool blue night.',
        info=[('Year', '2026'), ('Role', 'Creative direction · Feedback'), ('Made with', 'AI assistance (Claude)'), ('Tools', 'Blender · EEVEE · Python')],
        play=('#renders', '▶ View Renders'),
        sections=[
            '\n      <div id="renders"></div>' + viewer('Renders', [
                ('images/web/NightBusStop.jpg', 'Hero Shot', 'Low, slightly tilted camera along the road, like a photo taken while walking up. The puddle reflects the shelter light, power lines lead the eye in, and fog lets the lamps glow into the air.'),
                ('images/web/NightBusStopClose.jpg', 'Bench Close-up', 'A tabby curled up asleep next to a forgotten backpack, tail wrapped around its paws, with shallow depth of field. The body and head are metaballs, so they blend into one soft shape instead of reading as separate spheres.'),
                ('images/web/NightBusStopClay.jpg', 'Clay Breakdown', 'Workbench render with cavity shading to show the modeling: uneven terrain, irregular pines, grass in the sidewalk cracks, and the layout that frames the shelter and keeps the road clear.'),
            ]),
            text_section('Scene breakdown', '''<ul class="case-list">
          <li><strong>Storytelling props.</strong> A sleeping tabby (metaball body with ears, closed eyes, whiskers and a tapered tail), a backpack, a timetable, taped flyers, a bin with a missed paper cup, moths around the lamp, and power lines. Each one suggests someone was here.</li>
          <li><strong>Imperfection on purpose.</strong> Posts, sign and lamp lean by a few degrees, bench slats sit unevenly, road dashes are worn or missing, and the ground rolls away from the road using layered noise.</li>
          <li><strong>Painterly materials.</strong> Every material blends two colors through procedural noise, and the bench uses a wave texture for wood grain, so no surface reads as one flat color.</li>
          <li><strong>Lighting and atmosphere.</strong> Cool moonlight, a warm street lantern, a shelter light and a paper lantern, plus a distant window. Volumetric fog, screen space reflections in the puddles, bloom, and a soft vignette finish the mood.</li>
          <li><strong>Built with Python.</strong> The scene is generated by a script, so placement, lighting and cameras can be adjusted and rebuilt in about a minute. About 46,000 triangles across 1,193 objects, with 48 materials.</li>
        </ul>'''),
        ],
    ),
]

ORDER = [('lantern-market', 'Lantern Market'), ('bestiary-ui', 'Bestiary UI'), ('night-bus-stop', 'Night Bus Stop'), ('walk-with-us', 'Walk With Us')]
for i, p in enumerate(PAGES):
    page(p, ORDER[i + 1])
