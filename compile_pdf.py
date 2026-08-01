#!/usr/bin/env python3
import sys
import os
import shutil
import subprocess

def compile_tex(tex_file="shubham-resume.tex"):
    if not os.path.exists(tex_file):
        print(f"❌ Error: File '{tex_file}' not found.")
        sys.exit(1)

    print(f"==========================================")
    print(f"Compiling {tex_file} to PDF...")
    print(f"==========================================")

    # Check for latex compilers in PATH and standard MacTeX paths
    paths = os.environ.get("PATH", "").split(os.pathsep)
    extra_paths = ["/Library/TeX/texbin", "/usr/local/bin", "/opt/homebrew/bin"]
    for p in extra_paths:
        if p not in paths:
            paths.append(p)
    os.environ["PATH"] = os.path.sep.join(paths)

    compiler = None
    for tool in ["pdflatex", "latexmk", "tectonic", "xelatex"]:
        if shutil.which(tool):
            compiler = tool
            break

    if not compiler:
        print("❌ No LaTeX compiler found on your Mac.")
        print("\nTo compile LaTeX to PDF, please install one of the following via Homebrew:")
        print("  1. Tectonic (Recommended, lightweight & fast):")
        print("     brew install tectonic")
        print("  2. BasicTeX (Standard MacTeX):")
        print("     brew install --cask basictex\n")
        print(f"After installing, run:\n  python3 compile_pdf.py {tex_file}")
        sys.exit(1)

    print(f"Using compiler: {compiler}")
    
    if compiler == "tectonic":
        cmd = ["tectonic", tex_file]
    elif compiler == "latexmk":
        cmd = ["latexmk", "-pdf", tex_file]
    else:
        cmd = [compiler, "-interaction=nonstopmode", tex_file]

    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if compiler not in ["tectonic", "latexmk"]:
            # Pass 2 for stabilizing layouts
            subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        pdf_file = os.path.splitext(tex_file)[0] + ".pdf"
        if os.path.exists(pdf_file):
            print(f"==========================================")
            print(f"✅ Success! PDF created: {pdf_file}")
            print(f"==========================================")
            
            # Clean aux files
            base = os.path.splitext(tex_file)[0]
            for ext in [".aux", ".log", ".out", ".fls", ".fdb_latexmk"]:
                aux = base + ext
                if os.path.exists(aux):
                    os.remove(aux)
        else:
            print("❌ Compilation failed. Log output:")
            print(res.stdout[-1000:])
            print(res.stderr[-1000:])
    except Exception as e:
        print(f"❌ Error executing compiler: {e}")

if __name__ == "__main__":
    file_to_compile = sys.argv[1] if len(sys.argv) > 1 else "shubham-resume.tex"
    compile_tex(file_to_compile)
