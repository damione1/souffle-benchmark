"""Lecture de la mémoire d'un processus par l'appel système proc_pid_rusage (macOS). Aucune compilation.

empreinte  = ri_phys_footprint : la valeur « Mémoire » du Moniteur d'activité (compte aussi la mémoire compressée et Metal)
pic        = ri_lifetime_max_phys_footprint : plus haut niveau tenu par le noyau depuis le lancement
pic_phase  = ri_interval_max_phys_footprint : plus haut niveau depuis la dernière remise à zéro (remettre)
rss        = ri_resident_size : pages en mémoire vive, fichiers projetés compris, mémoire compressée exclue
"""
import ctypes, re, subprocess
_l = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
_N = ("user system idle_wk int_wk pageins wired rss empreinte debut fin c_user c_system c_idle c_int c_pageins c_elapsed lu ecrit "
      "q0 q1 q2 q3 q4 q5 q6 billed serviced logical pic instr cycles be se pic_phase runnable").split()


class _R(ctypes.Structure):
    _fields_ = [("uuid", ctypes.c_uint8 * 16)] + [(n, ctypes.c_uint64) for n in _N]


def lire(pid):
    r = _R()
    if _l.proc_pid_rusage(pid, 4, ctypes.byref(r)):
        return None
    return {k: getattr(r, k) for k in ("empreinte", "pic", "pic_phase", "rss", "wired", "pageins")}


def remettre(pid):
    return _l.proc_reset_footprint_interval(pid) == 0


def arbre(pid):
    """Le processus et tous ses descendants : {pid: nom}."""
    ls = [l.split(None, 2) for l in subprocess.run(["ps", "-axo", "pid=,ppid=,comm="], capture_output=True, text=True).stdout.splitlines()]
    out, change = {pid: next((l[2] for l in ls if int(l[0]) == pid), "?")}, True
    while change:
        change = False
        for p, pp, nom in ls:
            if int(pp) in out and int(p) not in out:
                out[int(p)] = nom; change = True
    return out


def footprint(pid):
    """Second outil : /usr/bin/footprint. Rend l'empreinte en octets et le texte brut."""
    t = subprocess.run(["/usr/bin/footprint", "-f", "bytes", "-p", str(pid)], capture_output=True, text=True)
    m = re.search(r"Footprint: (\d+) B", t.stdout)
    return (int(m[1]) if m else None), t.stdout + t.stderr


def vmmap(pid):
    """Troisième outil : /usr/bin/vmmap -summary."""
    t = subprocess.run(["/usr/bin/vmmap", "-summary", str(pid)], capture_output=True, text=True)
    return t.stdout + t.stderr


def mac():
    """État du Mac, sans nom de programme."""
    s = lambda *c: subprocess.run(c, capture_output=True, text=True).stdout
    v = s("vm_stat"); page = int(re.search(r"page size of (\d+)", v)[1])
    g = lambda n: int(re.search(n + r":\s+(\d+)", v)[1]) * page
    return {"libre": g("Pages free"), "inactive": g("Pages inactive"), "filaire": g("Pages wired down"), "comprimee_occupe": g("Pages occupied by compressor"),
            "comprimee_contenu": g("Pages stored in compressor"), "fichiers": g("File-backed pages"), "anonyme": g("Anonymous pages"),
            "swapins": g("Swapins") // page, "swapouts": g("Swapouts") // page,
            "swap": s("sysctl", "-n", "vm.swapusage").strip(), "pression": int(s("sysctl", "-n", "kern.memorystatus_vm_pressure_level") or 0),
            "charge": s("sysctl", "-n", "vm.loadavg").strip(), "secteur": "AC Power" in s("pmset", "-g", "batt"),
            "thermique": s("pmset", "-g", "therm").strip().splitlines()[-1:]}
