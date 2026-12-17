from lib_samplers_plus import __version__
from lib_samplers_plus.register import register

if added := register():
    print(f"[Samplers Plus] v{__version__}: added {', '.join(added)}")
