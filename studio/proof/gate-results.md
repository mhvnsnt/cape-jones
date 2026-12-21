# Naming gate results (Dec21 build)
Whole studio (default scan): exit 0
PASS: 39 file(s) (final tree incl. proof + manifest; 36 at build-log write) checked, 0 violation(s)

PASS fixtures: exit 0
PASS: 3 file(s) checked, 0 violation(s)

FAIL fixtures (explicit path): exit 1 (1 expected)
FAIL tools/fixtures/fail/Layer 1.txt: banned Layer N generic name in filename
FAIL tools/fixtures/fail/Layer 1.txt: fixture must be stock-/CJ- prefixed and versioned
FAIL tools/fixtures/fail/Symbol 12.txt: banned Symbol N generic name in filename
FAIL tools/fixtures/fail/Symbol 12.txt: fixture must be stock-/CJ- prefixed and versioned
FAIL tools/fixtures/fail/stock-velvet-fv-head-c-v001 copy.txt: banned 'copy' duplicate in filename
FAIL tools/fixtures/fail/stock-velvet-fv-head-c-v001 copy.txt: fixture must be stock-/CJ- prefixed and versioned
FAIL tools/fixtures/fail/CJ-EP01-SC004-layout-v018 (8).txt: banned (N) duplicate suffix in filename
FAIL tools/fixtures/fail/CJ-EP01-SC004-layout-v018 (8).txt: fixture must be stock-/CJ- prefixed and versioned
FAIL tools/fixtures/fail/stock-roxie-fv-head-c-v001.txt: banned personal path in content
FAIL tools/fixtures/fail/scene-final.txt: fixture must be stock-/CJ- prefixed and versioned
FAIL tools/fixtures/fail/stock-sable-head.txt: fixture must be stock-/CJ- prefixed and versioned
FAIL: 8 file(s) checked, 11 violation(s)
