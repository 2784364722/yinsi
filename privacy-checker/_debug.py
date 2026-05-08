import sys, traceback

filepath = r"C:\Users\admin\WorkBuddy\automation-20260430105741\privacy-checker\server.py"
print("Loading:", filepath)

try:
    with open(filepath, "r", encoding="utf-8") as f:
        code = f.read()
    print("Code length:", len(code))
    print("First 200 chars:", repr(code[:200]))
    print()
    print("--- Compiling ---")
    compiled = compile(code, filepath, "exec")
    print("Compiled OK")
    print()
    print("--- Executing (will block if server starts) ---")
    sys.argv = ["server.py"]
    exec(compiled)
except SystemExit as e:
    print("SystemExit:", e.code)
except:
    traceback.print_exc()
