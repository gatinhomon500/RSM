"""Copia o plotly.min.js do pacote 'plotly' para assets/ (sem importar o plotly)."""
import importlib.util
import os
import shutil
import sys

spec = importlib.util.find_spec("plotly")
if spec is None or not spec.submodule_search_locations:
    sys.exit("[ERRO] pacote 'plotly' nao instalado.")
origem = os.path.join(list(spec.submodule_search_locations)[0], "package_data", "plotly.min.js")
if not os.path.isfile(origem):
    sys.exit(f"[ERRO] arquivo nao encontrado: {origem}")
os.makedirs("assets", exist_ok=True)
shutil.copy(origem, os.path.join("assets", "plotly.min.js"))
print("plotly.min.js copiado para assets/ (%.1f MB)" % (os.path.getsize(origem) / 1e6))
