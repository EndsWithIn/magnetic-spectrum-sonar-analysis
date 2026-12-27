import zipfile, os, time

with zipfile.ZipFile("analysis_bundle.zip") as z:
    packed = z.read("build_log.txt").decode("utf-8")

disk = open("build_log.txt").read()
print("packed log == disk log:", packed == disk)
print("packed log bytes:", len(packed), " disk:", len(disk))
print()
print("--- packed build_log.txt, first 6 lines ---")
for ln in packed.splitlines()[:6]:
    print("  ", ln)
print("--- last 3 lines ---")
for ln in packed.splitlines()[-3:]:
    print("  ", ln)

# timestamp in the packed log vs the bundle's mtime
header = packed.splitlines()[0]
stamp = header.replace("build_all run", "").replace("UTC", "").strip()
try:
    log_t = time.mktime(time.strptime(stamp, "%Y-%m-%d %H:%M:%S")) - time.timezone
    bm = os.path.getmtime("analysis_bundle.zip")
    print()
    print("log header time :", stamp, "UTC")
    print("bundle mtime    :", time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(bm)), "UTC")
    print("bundle packed %.0f s after the log was written" % (bm - log_t))
    print("same build:", bm >= log_t - 1 and bm - log_t < 120)
except Exception as e:
    print("could not parse header:", e)
