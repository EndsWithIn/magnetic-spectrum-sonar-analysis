"""Verify analysis_bundle.zip against the files on disk.

Run after any rebuild: checks the zip integrity and that every entry is
byte-identical to the file it was packed from.
"""
import zipfile, os, hashlib, sys

BUNDLE = "analysis_bundle.zip"

if not os.path.exists(BUNDLE):
    print("ERROR: %s not found" % BUNDLE)
    sys.exit(1)

ok = True
with zipfile.ZipFile(BUNDLE) as z:
    names = z.namelist()
    print("bundle:", BUNDLE, os.path.getsize(BUNDLE), "bytes,", len(names), "entries")
    bad = z.testzip()
    print("zip integrity:", "OK" if bad is None else "CORRUPT at " + bad)
    if bad is not None:
        ok = False
    for n in names:
        if not os.path.exists(n):
            print("  MISSING on disk : %s" % n)
            ok = False
            continue
        disk = open(n, "rb").read()
        packed = z.read(n)
        same = disk == packed
        if not same:
            ok = False
        print("  %-44s %9d bytes  %s" % (n, len(packed), "identical" if same else "DIFFERS"))

    # anything on disk that looks like a bundle file but is not packed?
    on_disk = [f for f in os.listdir(".")
               if f.endswith((".md", ".pdf", ".docx", ".png", ".csv", ".xlsx"))
               and not f.startswith("_")]
    extra = [f for f in on_disk if f not in names]
    if extra:
        print("not in bundle (info only):")
        for f in sorted(extra):
            print("  %s" % f)

print()
print("RESULT:", "PASS - bundle is consistent" if ok else "FAIL - see above")
