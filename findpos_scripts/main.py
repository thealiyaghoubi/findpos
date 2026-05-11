# import subprocess
#
# paths = ['scholarshipdb.py', 'scholarshipscorner.py', 'scholars4dev.py'] + ['process.py']
# for script_path in paths:
#     print(f"Script {script_path} started.")
#     subprocess.run(['..\Desktop\pythonProject17\Scripts\python.exe', script_path])
#     print(f"Script {script_path} executed successfully.\n")
import pickle
with open('data_t5.pkl', 'rb') as f:
     data = pickle.load(f)
for i in data:
    print(i)