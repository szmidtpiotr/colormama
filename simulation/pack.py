import base64
from pathlib import Path
src=Path('template.html').read_text()
Path('output/Colormama-symulacja.html').write_text(src.replace('DATA_HERE',Path('layouts.json').read_text()).replace('WOOD_HERE',base64.b64encode(Path('../assets/wood.jpg').read_bytes()).decode()))
