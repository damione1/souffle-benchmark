"""Rewrites checksums/SHA256SUMS of this study. Run it after any change to a file of this folder."""
import hashlib, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = []
for d, ds, fs in os.walk(ROOT):
    ds[:] = [x for x in ds if x != "__pycache__"]
    files += [os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/") for f in fs if f != ".DS_Store"]
files = sorted(set(files) - {"checksums/SHA256SUMS"})
with open(ROOT + "/checksums/SHA256SUMS", "w", encoding="utf-8", newline="\n") as out:
    for f in files:
        with open(ROOT + "/" + f, "rb") as h:
            out.write(hashlib.sha256(h.read()).hexdigest() + "  " + f + "\n")
print(len(files), "files listed")
