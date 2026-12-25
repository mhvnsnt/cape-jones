# Recovered outside-repo work — Dec 25, 2026 sweep

Owner order Dec 25: all work on the computer into repos, merged cleanly to
main, industry standard, no shortcuts. Signed: Muse Fringe.

Method: every candidate file was hashed (git blob SHA-1 + SHA-256) and
compared against the blob set of origin/main. Files already in the repo
were not duplicated. Distinct unique content is landed here preserving its
original workspace-relative path. Files over 45 MB are split into 25 MB
parts with a `.manifest.json` (SHA-256 of original and each part;
reassemble with the command in the manifest). Secret-name files were
excluded and text files were secret-scanned before landing (0 hits);
media-generation handles were redacted.

Summary: {
  "lane": "cape",
  "audited_files": 24679,
  "audited_bytes": 5264034006,
  "already_in_repo": 11147,
  "unique_files": 13532,
  "unique_bytes": 3371036602,
  "distinct_landed": 12468,
  "distinct_bytes": 3045088594,
  "duplicate_unique_copies": 1064
}

Full source-to-destination mapping: MANIFEST.json in this folder.
