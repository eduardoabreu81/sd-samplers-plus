from modules import script_callbacks

from lib_samplers_plus import __version__
from lib_samplers_plus.register import register, rename_old_names

if added := register():
    print(f"[Samplers Plus] v{__version__}: added {', '.join(added)}")

script_callbacks.on_infotext_pasted(rename_old_names, name="samplers_plus_old_names")
