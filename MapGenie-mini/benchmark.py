"""pip install psutil; python benchmark.py opera.exe   (or MapGenieMini.exe)"""
import sys, time, psutil

name = sys.argv[1].lower()
def family():
    found = {}
    for p in psutil.process_iter(["name"]):
        if (p.info["name"] or "").lower() == name:
            for q in [p, *p.children(recursive=True)]:
                found[q.pid] = q
    return list(found.values())

procs = family()
if not procs:
    sys.exit("process not found")
for p in procs: p.cpu_percent()
time.sleep(60)
cpu = ram = 0
for p in procs:
    try:
        cpu += p.cpu_percent()
        ram += p.memory_full_info().uss
    except psutil.Error:
        pass
print(f"private RAM {ram/2**20:.0f} MB, CPU {cpu/psutil.cpu_count():.1f}% (60 s average)")
