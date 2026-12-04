#!/usr/bin/env bash
# Build the ANNABELL lecture materials.
#   ./build.sh            -> diagrams (SVG/PNG), slides (PDF, PPTX, HTML), handout (PDF/HTML)
#   ./build.sh --drive    -> also copy exports to Google Drive
# Requires: Node (nvm), global npm packages @marp-team/marp-cli, @mermaid-js/mermaid-cli,
# md-to-pdf, and google-chrome (its setuid sandbox works where Puppeteer's bundled Chrome does not).
set -euo pipefail
cd "$(dirname "$0")"
export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
# shellcheck disable=SC1091
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"
export CHROME_PATH="${CHROME_PATH:-/usr/bin/google-chrome-stable}"

mkdir -p dist figures
echo "== diagrams"
for f in diagrams/*.mmd; do
  n=$(basename "$f" .mmd)
  mmdc -q -i "$f" -o "figures/$n.svg" -c diagrams/config.json -b white -p diagrams/puppeteer.json
  mmdc -q -i "$f" -o "figures/$n.png" -s 2 -c diagrams/config.json -b white -p diagrams/puppeteer.json
done

echo "== toy example numbers"
python3 toy/toy_examples.py > toy/toy_output.md

echo "== slides"
marp slides.md --allow-local-files --pdf  -o dist/annabell_slides.pdf
marp slides.md --allow-local-files --pptx -o dist/annabell_slides.pptx
marp slides.md --allow-local-files --html -o dist/annabell_slides.html

echo "== handout"
[ -d node_modules ] || npm install --no-audit --no-fund
md-to-pdf --config-file handout.config.js handout.md
mv handout.pdf dist/annabell_handout.pdf

if [ "${1:-}" = "--drive" ]; then
  DEST=/home/chris/gdrive/PhD/work/annabell/presentation
  mkdir -p "$DEST"
  cp dist/annabell_slides.pdf dist/annabell_slides.pptx dist/annabell_handout.pdf "$DEST"/
  echo "copied to $DEST"
fi
echo "done -> dist/"
