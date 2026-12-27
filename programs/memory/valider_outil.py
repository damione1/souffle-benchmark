"""Témoins de l'outil : tailles connues, trois outils. python3 -B valider_outil.py SORTIE.json"""
import json, os, subprocess, sys, tempfile, time
import mem
ENFANT = r'''
import mmap, os, sys, time
mode, mo, fichier = sys.argv[1], int(sys.argv[2]), sys.argv[3]
print("pret", flush=True); sys.stdin.readline()
n = mo * 1000000
if mode in ("hasard", "libere"):
    m = mmap.mmap(-1, n); pas = 1 << 20
    for i in range(0, n, pas): m[i:min(i + pas, n)] = os.urandom(min(pas, n - i))
elif mode == "zeros":
    m = mmap.mmap(-1, n)
    for i in range(0, n, 16384): m[i] = 1
elif mode == "fichier":
    f = open(fichier, "rb"); m = mmap.mmap(f.fileno(), n, prot=mmap.PROT_READ)
    s = sum(m[i] for i in range(0, n, 16384))
if mode == "libere": m.close()
print("fait", flush=True); sys.stdin.readline()
'''


def un(mode, mo, gros="-", avec_vmmap=True):
    p = subprocess.Popen([sys.executable, "-c", ENFANT, mode, str(mo), gros], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    p.stdout.readline(); a = mem.lire(p.pid); mem.remettre(p.pid)
    p.stdin.write("\n"); p.stdin.flush(); p.stdout.readline(); time.sleep(.5)
    b = mem.lire(p.pid); fp, _ = mem.footprint(p.pid)
    vm = next((l for l in mem.vmmap(p.pid).splitlines() if l.startswith("Physical footprint:")), "") if avec_vmmap else None
    p.stdin.write("\n"); p.stdin.flush(); p.wait()
    return {"mode": mode, "attendu_octets": mo * 10**6, "avant": a, "apres": b, "footprint_octets": fp, "vmmap": vm, "erreur": None, "mac": mem.mac(), "debut": time.strftime("%FT%T%z")}


if __name__ == "__main__":
    out = []
    with tempfile.TemporaryDirectory() as d:
        gros = os.path.join(d, "gros.bin")
        with open(gros, "wb") as f:
            for _ in range(1000): f.write(os.urandom(1000000))
        for tour in range(1, 6):
            for mode, mo in (("hasard", 100), ("hasard", 500), ("hasard", 1500), ("zeros", 500), ("fichier", 1000), ("libere", 500)):
                x = dict(un(mode, mo, gros), tour=tour); out.append(x)
                print(tour, mode, mo, "empreinte +%.1f" % ((x["apres"]["empreinte"] - x["avant"]["empreinte"]) / 1e6), "rss +%.1f" % ((x["apres"]["rss"] - x["avant"]["rss"]) / 1e6), "footprint %.1f" % (x["footprint_octets"] / 1e6), x["vmmap"], flush=True)
    json.dump(out, open(sys.argv[1], "w"), indent=1)
