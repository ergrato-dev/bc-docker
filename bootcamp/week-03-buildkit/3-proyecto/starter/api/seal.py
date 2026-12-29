"""Calcula el sello de una versión: python seal.py ARCHIVO_CLAVE VERSION"""

import hashlib
import hmac
import sys
from pathlib import Path

key = Path(sys.argv[1]).read_bytes().strip()
if not key:
    sys.exit("la clave está vacía")
print(hmac.new(key, sys.argv[2].encode(), hashlib.sha256).hexdigest())
