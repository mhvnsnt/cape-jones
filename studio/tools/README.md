# tools
`studio_naming_gate.py` (executable): fails Layer N / Symbol N / copy /
(N) duplicates / personal paths; requires `stock-...-vNNN` in library/ and
`CJ-EP##-SC###-<stage>-vNNN` in episodes/. Docs exempt from prefixes, not
from banned tokens. No arguments = scan studio root (FAIL fixtures and the
gate itself excluded). Explicit paths scan exactly what is given:
  tools/studio_naming_gate.py                      # whole studio, PASS expected
  tools/studio_naming_gate.py tools/fixtures/pass  # PASS expected
  tools/studio_naming_gate.py tools/fixtures/fail  # FAIL expected, exit 1
