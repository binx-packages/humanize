#!/bin/sh
# Downloads the CLDR files that tools/cldr.py reads into tools/cldr (about 18 MB
# packed, not committed). Another version: CLDR=50.0.0 tools/download.sh
set -eu
cd "$(dirname "$0")"
CLDR="${CLDR:-49.1.0}"

for part in core numbers-full dates-full units-full misc-full; do
  rm -rf "cldr/$part"
  mkdir -p "cldr/$part"
  curl -fsSL "https://registry.npmjs.org/cldr-$part/-/cldr-$part-$CLDR.tgz" | tar xzf - -C "cldr/$part" --strip-components 1
done
echo "$CLDR" > cldr/VERSION
