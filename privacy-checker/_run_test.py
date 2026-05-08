import subprocess
PY=r"C:/Users/admin/AppData/Local/Programs/Python/Python37/python.exe"
TARGET=r"C:/Users/admin/WorkBuddy/automation-20260430105741/privacy-checker/test_server.py"
p=subprocess.Popen([PY,TARGET],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
o,e=p.communicate(timeout=5)
print("exit:",p.returncode)
print("out:",o)
print("err:",e)
