import sys, traceback

log = r"C:\Users\admin\WorkBuddy\automation-20260430105741\privacy-checker\debug_output.txt"
f = open(log, "w", encoding="utf-8")
f.write("starting debug\n")

try:
    filepath = r"C:\Users\admin\WorkBuddy\automation-20260430105741\privacy-checker\server.py"
    f.write("Loading: " + filepath + "\n")
    with open(filepath, "r", encoding="utf-8") as sf:
        code = sf.read()
    f.write("Code length: " + str(len(code)) + "\n")
    f.write("First 200: " + repr(code[:200]) + "\n\n")
    compiled = compile(code, filepath, "exec")
    f.write("Compiled OK\n\n")
    f.write("Executing...\n")
    f.flush()
    sys.argv = ["server.py"]
    exec(compiled)
    f.write("exec completed\n")
except SystemExit as e:
    f.write("SystemExit: " + str(e.code) + "\n")
except:
    f.write("ERROR:\n")
    traceback.print_exc(file=f)

f.write("Done\n")
f.close()
