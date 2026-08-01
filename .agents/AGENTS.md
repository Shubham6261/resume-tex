# Repository Rules

## Automated PDF Compilation Workflow
- **Mandatory PDF Compilation**: Whenever any changes or edits are made to `.tex` files (e.g., `shubham-resume.tex`), you MUST automatically recompile and update the output PDF file (`shubham-resume.pdf`).
- **Compilation Command**: Execute `bash compile.sh <filename.tex>` (or `python3 compile_pdf.py <filename.tex>`) in the repository root to regenerate the PDF.
- **Verification**: Always verify that the `.pdf` file is successfully generated and non-empty before completing the user request.
