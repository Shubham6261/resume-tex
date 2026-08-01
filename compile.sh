#!/bin/bash

# Script to compile LaTeX resumes to PDF

TEX_FILE="${1:-shubham-resume.tex}"
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

# Add common MacTeX, TeXLive and Homebrew paths to PATH
export PATH="/Library/TeX/texbin:/usr/local/bin:/opt/homebrew/bin:~/.cargo/bin:/usr/local/texlive/2023/bin/universal-darwin:/usr/local/texlive/2024/bin/universal-darwin:$PATH"

echo "=========================================="
echo "Compiling $TEX_FILE to PDF..."
echo "=========================================="

if [ ! -f "$TEX_FILE" ]; then
    echo "Error: File $TEX_FILE not found!"
    exit 1
fi

BASENAME="${TEX_FILE%.*}"
OUTPUT_PDF="$BASENAME.pdf"

# Find available LaTeX compiler
COMPILER=""
if command -v pdflatex &> /dev/null; then
    COMPILER="pdflatex"
elif command -v latexmk &> /dev/null; then
    COMPILER="latexmk -pdf"
elif command -v tectonic &> /dev/null; then
    COMPILER="tectonic"
elif command -v xelatex &> /dev/null; then
    COMPILER="xelatex"
fi

if [ -n "$COMPILER" ]; then
    echo "Using local compiler: $COMPILER"
    if [ "$COMPILER" = "tectonic" ]; then
        tectonic "$TEX_FILE"
    else
        $COMPILER -interaction=nonstopmode "$TEX_FILE"
        $COMPILER -interaction=nonstopmode "$TEX_FILE" > /dev/null 2>&1
        rm -f "$BASENAME.aux" "$BASENAME.log" "$BASENAME.out" "$BASENAME.fls" "$BASENAME.fdb_latexmk"
    fi
else
    echo "ℹ️ Local LaTeX compiler not found. Using Cloud Compilation Service..."
    if command -v jq &> /dev/null && command -v curl &> /dev/null; then
        CODE_JSON=$(jq -aRs '{compiler: "pdflatex", resources: [{main: true, content: .}]}' "$TEX_FILE")
        curl -s -H "Content-Type: application/json" -X POST -d "$CODE_JSON" "https://latex.ytotech.com/builds/sync" -o "$OUTPUT_PDF"
    fi
fi

if [ -s "$OUTPUT_PDF" ] && file "$OUTPUT_PDF" | grep -q "PDF"; then
    echo "=========================================="
    echo "✅ SUCCESS! PDF created: $OUTPUT_PDF"
    echo "=========================================="
else
    echo "❌ PDF generation failed."
fi
