"""Rewrites checksums/SHA256SUMS. Run it after any change to a file of this folder (RESULTS_STATUS.md is not in the list, and each folder of studies/ has its own list)."""
import hashlib, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {"checksums/SHA256SUMS", "RESULTS_STATUS.md", ".git"}
files = []
for d, ds, fs in os.walk(ROOT):
    ds[:] = [x for x in ds if x not in (".git", "__pycache__") and not (d == ROOT and x == "studies")]
    files += [os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/") for f in fs if f != ".DS_Store"]
with open(ROOT + "/checksums/SHA256SUMS", "w", encoding="utf-8", newline="\n") as out:
    for f in sorted(set(files) - SKIP):
        with open(ROOT + "/" + f, "rb") as h:
            out.write(hashlib.sha256(h.read()).hexdigest() + "  " + f + "\n")
print(len(set(files) - SKIP), "files listed")
