import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citylib as L
out = sys.argv[sys.argv.index("--") + 1]; os.makedirs(out, exist_ok=True)
for fn, nm in [(L.tex_tenement, "tenement"), (L.tex_corp, "corp"), (L.tex_industrial, "industrial"), (L.tex_concrete, "concrete")]: fn(f"{out}/tex_{nm}.png")
