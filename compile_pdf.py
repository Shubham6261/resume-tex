#!/usr/bin/env python3
import sys
import os
import shutil
import subprocess
import json
import urllib.request
import urllib.error

def clean_aux_files(base_path):
    for ext in [".aux", ".log", ".out", ".fls", ".fdb_latexmk", ".synctex.gz"]:
        aux = base_path + ext
        if os.path.exists(aux):
            try:
                os.remove(aux)
            except OSError:
                pass

def cloud_compile(tex_file, pdf_file):
    print("ℹ️ Local LaTeX compiler not found. Attempting Cloud Compilation Service...")
    try:
        with open(tex_file, 'r', encoding='utf-8') as f:
            content = f.read()

        payload = json.dumps({
            "compiler": "pdflatex",
            "resources": [{"main": True, "content": content}]
        }).encode('utf-8')

        req = urllib.request.Request(
            "https://latex.ytotech.com/builds/sync",
            data=payload,
            headers={"Content-Type": "application/json"}
        )

        with urllib.request.urlopen(req, timeout=30) as response:
            if response.status in [200, 201]:
                with open(pdf_file, 'wb') as out_f:
                    out_f.write(response.read())
                return True
    except Exception as e:
        print(f"❌ Cloud compilation failed: {e}")
    return False

def compile_tex(tex_file="shubham-resume.tex"):
    if not os.path.exists(tex_file):
        print(f"❌ Error: File '{tex_file}' not found.")
        sys.exit(1)

    print("==========================================")
    print(f"Compiling {tex_file} to PDF...")
    print("==========================================")

    # Check for latex compilers in PATH and standard MacTeX paths
    paths = os.environ.get("PATH", "").split(os.pathsep)
    extra_paths = [
        "/Library/TeX/texbin",
        "/usr/local/bin",
        "/opt/homebrew/bin",
        os.path.expanduser("~/.cargo/bin"),
        "/usr/local/texlive/2024/bin/universal-darwin",
        "/usr/local/texlive/2023/bin/universal-darwin"
    ]
    for p in extra_paths:
        if p and p not in paths and os.path.exists(p):
            paths.append(p)
    os.environ["PATH"] = os.pathsep.join(paths)

    compiler = None
    for tool in ["pdflatex", "latexmk", "tectonic", "xelatex"]:
        if shutil.which(tool):
            compiler = tool
            break

    pdf_file = os.path.splitext(tex_file)[0] + ".pdf"
    base_path = os.path.splitext(tex_file)[0]

    if not compiler:
        success = cloud_compile(tex_file, pdf_file)
        if success and os.path.exists(pdf_file) and os.path.getsize(pdf_file) > 0:
            print("==========================================")
            print(f"✅ Success! PDF created via Cloud Compiler: {pdf_file}")
            print("==========================================")
            clean_aux_files(base_path)
            return
        else:
            print("\n❌ No local or cloud LaTeX compiler could be executed.")
            print("Please install Tectonic via Homebrew: brew install tectonic")
            sys.exit(1)

    print(f"Using local compiler: {compiler}")
    
    if compiler == "tectonic":
        cmd = ["tectonic", tex_file]
    elif compiler == "latexmk":
        cmd = ["latexmk", "-pdf", tex_file]
    else:
        cmd = [compiler, "-interaction=nonstopmode", tex_file]

    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if compiler not in ["tectonic", "latexmk"]:
            # Pass 2 for stabilizing layout references
            subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        if os.path.exists(pdf_file) and os.path.getsize(pdf_file) > 0:
            print("==========================================")
            print(f"✅ Success! PDF created: {pdf_file}")
            print("==========================================")
            clean_aux_files(base_path)
        else:
            print("❌ Local compilation failed. Trying cloud compilation fallback...")
            success = cloud_compile(tex_file, pdf_file)
            if success and os.path.exists(pdf_file) and os.path.getsize(pdf_file) > 0:
                print("==========================================")
                print(f"✅ Success! PDF created via Cloud Compiler: {pdf_file}")
                print("==========================================")
                clean_aux_files(base_path)
            else:
                print("❌ Compilation failed. Log output:")
                print(res.stdout[-1000:] if res.stdout else "")
                print(res.stderr[-1000:] if res.stderr else "")
                sys.exit(1)
    except Exception as e:
        print(f"❌ Error executing compiler: {e}")
        sys.exit(1)

if __name__ == "__main__":
    file_to_compile = sys.argv[1] if len(sys.argv) > 1 else "shubham-resume.tex"
    compile_tex(file_to_compile)

