#!/bin/bash
# =============================================================================
# compile.sh - Build the research paper PDF
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Building Context Isolation Research Paper ==="

# Check for pdflatex
if ! command -v pdflatex &>/dev/null; then
    echo "ERROR: pdflatex not found. Install MacTeX:"
    echo "  brew install --cask mactex"
    echo "Or for a minimal install:"
    echo "  brew install --cask mactex-no-gui"
    exit 1
fi

# Check for bibtex
if ! command -v bibtex &>/dev/null; then
    echo "ERROR: bibtex not found. Install MacTeX first."
    exit 1
fi

echo "[1/4] First pdflatex pass..."
pdflatex -interaction=nonstopmode -halt-on-error main.tex 2>&1 | tail -20

echo "[2/4] BibTeX..."
bibtex main 2>&1 | tail -10

echo "[3/4] Second pdflatex pass..."
pdflatex -interaction=nonstopmode -halt-on-error main.tex 2>&1 | tail -20

echo "[4/4] Third pdflatex pass (resolve references)..."
pdflatex -interaction=nonstopmode -halt-on-error main.tex 2>&1 | tail -20

# Clean up auxiliary files
echo "Cleaning auxiliary files..."
rm -f main.aux main.bbl main.blg main.log main.out main.toc main.lof main.lot

echo ""
echo "=== Build complete ==="
echo "Output: $SCRIPT_DIR/main.pdf"
echo ""

if [ -f main.pdf ]; then
    ls -lh main.pdf
    echo ""
    echo "Page count:"
    mdls -name kMDItemNumberOfPages main.pdf 2>/dev/null || echo "(install mdls or check manually)"
else
    echo "ERROR: PDF not generated. Check main.log for details."
    exit 1
fi
