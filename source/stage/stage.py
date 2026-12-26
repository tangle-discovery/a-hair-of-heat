"""Stage D. Extract from Knowledge as stage.py, run python stage.py."""

import os
import time
import pathlib
import sys
import subprocess
import resource
import re
import json

for key in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"]:
    os.environ[key] = "1"
if hasattr(os, "sched_getaffinity"):
    os.sched_setaffinity(0, [min(os.sched_getaffinity(0))])
import numpy as np
from math import pi, sqrt

P = pathlib.Path


# MULTALL NEW_READIN. The order of free-format records follows cards in the 20.9 manual.
def deck(rows, I, K, N, bc, gas, loss=0, gap=None, start=0):
    a = ["D independent annulus"]

    def ln(*v):
        a.append(" ".join(str(i) for i in v))

    def c(*v):
        ln("card")
        ln(*v)

    t = len(rows)
    c(*gas)
    c(3)
    c(0.23 if loss else 0.4, 12 if loss else 25, 2.5, 0.2)
    c(start, 0)
    c(N, 1e-6)
    sf = 0.005 if loss else 0.0025
    c(sf, sf, 0.65 if loss else 0.8, min(1000, N // 2))
    c(t)
    c(I, K)
    for n in [I - 1, K - 1]:
        c(*np.ones(n))
    c(3, 3, 3, 9, 9, 9)
    c(0.20, 0.1, 0.05) if loss else c(0.4, 0.2, 0.1)
    c(1)
    c(0.008, 0.85, 1, 0.85) if loss else c(0.025, 0.8, 1, 0.8)
    c(0, 0, 0)
    c(len(rows[0][-1]))
    c(0, 0, 1, 0, 0, 0.5)
    c(0, 0.04, 10, 0.55, 0.1) if loss and start else c(0, 0, 0, 0.8, 0.05)
    c(0, 0)
    c(loss, 5, 0)
    if loss:
        c(3.6, 0.5, 0, 3000, 1, 0)
        c(5, 25)
    c(2, 5, 5)
    c(*([1] * t))
    c(*([90000] * 5))
    c(*([0] * 13))
    c(*([0] * K))
    for i, (nb, J, L, T, rpm, press, sections) in enumerate(rows):
        ln("begin")
        ln("row")
        ln("D", i + 1)
        c(nb)
        c(J, L, T)
        c(-1 if rpm and gap else 0, 0)
        c(0, 0, 0, 0)
        c(0)
        c(rpm, rpm)
        c(1, J, L, T)
        c(*press)
        c(len(sections), 0)
        c(0, 0)
        for s in sections:
            ln("section")
            ln("data")
            ln(0, 0, 0)
            for n, x in enumerate(s):
                assert len(x) == J
                ln("1" if n == 2 else "1 0")
                ln(*["%.10g" % u for u in x])
    ln("bc")
    c(K)
    c(*np.ones(K - 1))
    for value in bc[:-1]:
        c(*([value] * K))
    c(bc[-1], bc[-1])
    if loss:
        ln("limits")
        for _ in rows:
            ln(0.02, 0.03, 0.04, 0.05, 1, 0.5)
        c(2, 1000)
    if gap:
        ln(K, 2, L, T, T + L - 2)
        ln(gap * 0.126 / 0.122, 3, 0.005, 0.005)
        ln(0, 45)
    return "\n".join(a) + "\n"


def solve(name, data):
    root = P(name)
    root.mkdir(exist_ok=True)
    if name != "nozzle" and not (root / "props_table.dat").exists():
        (root / "props_table.dat").symlink_to("../props_table.dat")
    (root / "intype").write_text("N\n")
    (root / "input").write_text(data)

    def cpu():
        r = resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_utime + r.ru_stime

    t = time.monotonic()
    u = cpu()
    remaining = int(6900 - u - time.process_time())
    if remaining < 1:
        raise RuntimeError("CPU limit")
    rc = subprocess.call(
        [
            "script",
            "-qec",
            f"ulimit -t {remaining} && exec ../multall <input >out 2>&1",
            "/dev/null",
        ],
        cwd=root,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT,
    )
    stats = dict(case=name, rc=rc, cpu=cpu() - u, wall=time.monotonic() - t)
    (root / "stats").write_text(json.dumps(stats))
    print(stats, flush=True)
    out = (root / "out").read_text(errors="replace")
    m = re.findall(r"INLET AND OUTLET MASS FLOW RATES\s*=\s*(\S+)\s+(\S+)", out)
    if not m or rc:
        raise RuntimeError(out[-1400:])
    v = np.array(m[-1], float)
    assert np.isfinite(v).all()
    return v


def nozzle():
    I, K, J = 10, 10, 91
    x = np.linspace(0, 0.12, J)
    h = 0.009 + 0.001 * np.cos(pi * np.clip((x - 0.02) / 0.08, 0, 1))
    z = x * 0
    shape = [(x, z, z, 0.105 + k * h / 2) for k in (-1, 1)]
    cp, g = 1004.5, 1.4
    pt, p, tt = 100000, 80000, 300
    te = tt * (p / pt) ** ((g - 1) / g)
    exact = 2 * pi * 0.105 * 0.008 * p / (287 * te) * sqrt(2 * cp * (tt - te))
    print("exact", exact, flush=True)
    m = solve(
        "nozzle",
        deck(
            [(60, J, 16, 76, 0, (91500, 91500, p, p), shape)],
            I,
            K,
            2400,
            [pt, tt, 0, 140, 0, 0, p],
            [cp, g, 0],
        ),
    )
    print("in,out kg/s", m, "error %", (m / exact - 1) * 100, flush=True)
    assert max(abs(m / exact - 1)) < 0.005


def gas():
    import CoolProp.CoolProp as cp

    O = cp.AbstractState("HEOS", "Oxygen&Water&CarbonDioxide")
    O.set_mole_fractions([0.931, 0.046, 0.023])
    O.specify_phase(cp.iphase_gas)
    return cp, O


def lut():
    """Build the density-energy table by Newton iteration at each density."""
    cp, O = gas()
    d = np.linspace(60, 420, 121)
    u = np.linspace(215e3, 535e3, 129)
    A = np.empty((7, len(d), len(u)))
    for i, r in enumerate(d):
        t = 315.0
        for j, e in enumerate(u):
            for _ in range(8):
                O.update(cp.DmassT_INPUTS, r, t)
                if abs(O.umass() - e) < 0.001:
                    break
                t -= (O.umass() - e) / O.cvmass()
            else:
                raise ValueError([r, e, t])
            A[:, i, j] = (
                r,
                e,
                O.p(),
                t,
                O.smass(),
                O.speed_sound() ** 2 * r / O.p(),
                1.0,
            )
    with P("props_table.dat").open("w") as f:
        print("table", file=f)
        print(len(d), len(u), file=f)
        for x in (d, u):
            print("axis", file=f)
            print(*x, file=f)
        for v in A:
            print("matrix\nvalues", file=f)
            for line in v:
                print("row\ndata", file=f)
                for j in range(0, len(line), 8):
                    print("".join("%15.8E" % x for x in line[j : j + 8]), file=f)
    print("LUT min/max", A.min((1, 2)), A.max((1, 2)), flush=True)


def state(pt=44.1e6, T=546.0, p=35e6):
    cp, O = gas()
    O.update(cp.PT_INPUTS, pt, T)
    H, S, R = O.hmass(), O.smass(), O.rhomass()
    for _ in range(12):
        O.update(cp.PT_INPUTS, p, T)
        ds = O.smass() - S
        if abs(ds) < 1e-6:
            break
        T -= ds * T / O.cpmass()
    else:
        raise ValueError("entropy")
    return H, R, O.rhomass(), H - O.hmass(), T


def realnozzle():
    I, K, J = 10, 10, 91
    x = np.linspace(0, 0.12, J)
    h = 0.009 + 0.001 * np.cos(pi * np.clip((x - 0.02) / 0.08, 0, 1))
    z = x * 0
    shape = [(x, z, z, 0.105 + k * h / 2) for k in (-1, 1)]
    H, R, D, dh, te = state()
    exact = 2 * pi * 0.105 * 0.008 * D * sqrt(2 * dh)
    print("real exact", exact, H, R, D, dh, te, flush=True)
    m = solve(
        "realnozzle",
        deck(
            [(60, J, 16, 76, 0, (39e6, 39e6, 35e6, 35e6), shape)],
            I,
            K,
            2400,
            [44.1e6, H / 1000, 0, 180, 0, 0, 35e6],
            [1100, 1.38, 3],
        ),
    )
    print("in,out kg/s", m, "error %", (m / exact - 1) * 100, flush=True)
    assert max(abs(m / exact - 1)) < 0.005


def search():
    """Apply a guessed cantilever stress threshold before loss ranking."""
    # Rectangular root proxy, uniformly loaded cantilever. Screen before fluid ranking.
    r, h, b, t, ct = np.meshgrid(
        np.linspace(0.085, 0.105, 5),
        np.linspace(0.020, 0.034, 5),
        [0.019, 0.020, 0.021, 0.022, 0.023],
        [0.004, 0.0045, 0.005, 0.0055, 0.006],
        [-30, -20, -10, 0, 10, 20, 30, 40],
        indexing="ij",
    )
    r, h, b, t, ct = [x.ravel() for x in (r, h, b, t, ct)]
    m = 363.0
    u = 27000 * pi / 30 * r
    w = 21e6 / m
    stress = 6 * (m * w / u / 43) * h / 2 / (b * t * t) * 1.0e-6
    ok = stress <= 350
    print("screen total,pass,peak,low MPa", len(r), sum(ok), max(stress), min(stress))
    q = [r, h, b, t, ct, stress]
    A = 2 * pi * r * h
    u = 27000 * pi / 30 * r
    v2 = m / (A * 240)
    v3 = m / (A * 185)
    c2 = ct + w / u
    a = np.degrees(np.arctan2(c2, v2))
    b2 = np.degrees(np.arctan2(c2 - u, v2))
    b3 = np.degrees(np.arctan2(ct - u, v3))
    # Heuristic total-pressure loss surrogate converted to J/kg
    loss = 0.5 * (0.07 * (v2**2 + c2**2) + 0.09 * (v3**2 + (ct - u) ** 2) + ct**2)
    idx = np.where(
        (r == 0.105) & (h == 0.034) & (b == 0.022) & (t == 0.005) & (ct == 0)
    )[0][0]
    print("fixed reference r h chord t ct MPa v2 v3 c2 a b2 b3 loss")
    data = np.array(
        [r, h, b, t, ct, stress, v2, v3, c2, a, b2, b3, loss, ok.astype(int)]
    ).T
    print(data[idx])
    print("smallest surrogate", data[ok][np.argmin(loss[ok])], flush=True)
    np.savetxt(
        "bending.csv", np.array(q).T, delimiter=",", header="r,h,b,t,ct,MPa", fmt="%.9g"
    )
    np.savetxt(
        "meanline.csv",
        data,
        delimiter=",",
        header="r,h,b,t,ct,MPa,v2,v3,c2,a,b2,b3,loss,bending_pass",
        fmt="%.9g",
    )
    return data[idx]


# Grids specify intervals pitchwise, radially, on an axial unit and across a blade.
def wheel(
    name="trial",
    size=(15, 12, 8, 25),
    N=800,
    gap=0.00024,
    angles=(73, -57, -74.5),
    pe=24.3e6,
    loss=100,
    seed=None,
):
    i, k, j, n = size
    rows = []
    for rotor in (0, 1):
        W = 0.022 if rotor else 0.021
        X = -0.011 if rotor else -0.035
        left, right = (0.0015, 0.012) if rotor else (0.012, 0.0015)
        q = round(0.5 * j)
        l, z = (q, 3 * j - q) if rotor else (3 * j - q, q)
        xf = np.linspace(0, 1, n + 1)
        xf -= 0.45 * np.sin(2 * pi * xf) / (2 * pi)
        t = np.r_[
            np.linspace(-left / W, 0, l + 1)[:-1],
            xf,
            np.linspace(1, 1 + right / W, z + 1)[1:],
        ]
        x = X + t * W
        shape = []
        for r in [0.088, 0.105, 0.122]:
            rotation = 27000 * pi / 30 * (r - 0.105)
            a, b = np.tan(np.radians(angles[1:] if rotor else [0, angles[0]]))
            if rotor:
                a -= rotation / 67.0
                b -= rotation / 88.0
            Y = W * (
                a * t
                + (b - a) * np.where(t < 0, 0, np.where(t > 1, t - 0.5, t * t / 2))
                - (0.375 * a + 0.125 * b)
            )
            thick = (
                (0.005 if rotor else 0.0055)
                * np.maximum(0, 4 * t * (1 - t)) ** 0.8
                * (1.15 - 0.3 * t)
            )
            shape.append((x, Y + thick * 0.5, thick, x * 0 + r))
        rows.append(
            (
                43 if rotor else 31,
                len(t),
                l + 1,
                l + n + 1,
                27000 * rotor,
                (38.5e6, 38.5e6, pe, pe) if rotor else (43.6e6, 43.6e6, 38.5e6, 38.5e6),
                shape,
            )
        )
    data = deck(
        rows,
        i + 1,
        k + 1,
        N,
        [44.1e6, 564.777318598, 0, 60, 0, 0, pe],
        [1100, 1.38, 3],
        loss,
        gap,
        int(seed is not None),
    )
    if seed:
        P(name).mkdir(exist_ok=True)
        P(name, "flow_out").write_bytes(P(seed, "flow_out").read_bytes())
    m = solve(name, data)
    print("kg/s", m)


def build():
    """Only the end user fetches solver sources from the author's link."""
    if P("multall").exists():
        return
    import urllib.request as req
    import hashlib
    import zipfile
    import io
    import shutil

    page = "https://sites.google.com/view/multall-turbomachinery-design/to-download-the-system"
    link = re.search(
        r"https://www.dropbox.com/sh/[A-Za-z0-9_/]+\?dl=0",
        req.urlopen(page).read().decode(),
    )[0]
    with zipfile.ZipFile(
        io.BytesIO(req.urlopen(link[:-1] + "1", timeout=120).read())
    ) as z:
        for file, digest in [
            (
                "commall-open-20.9",
                "3f1866a1978e9284c9e2e8ff1da4f7b1596bdba2b6e5bb4ca92988a61c5ec9b4",
            ),
            (
                "multall-open-20.9.f",
                "b23a3cdf11e77376a8bb27f97f0c24ead1590c5976a1e676bbe357d47386e395",
            ),
        ]:
            data = z.read("MULTALL/multall program/multall-open-20.9/" + file)
            if hashlib.sha256(data).hexdigest() != digest:
                raise RuntimeError("unverified solver revision")
            P(file).write_bytes(data)
    compiler = shutil.which("gfortran")
    if compiler is None:
        raise RuntimeError("Install gfortran before compiling locally.")
    subprocess.run(
        [
            compiler,
            "-std=legacy",
            "-mcmodel=medium",
            "-O3",
            "-w",
            "multall-open-20.9.f",
            "-o",
            "multall",
        ],
        check=True,
    )


grids = {"c": (27, 24, 10, 47), "m": (33, 30, 13, 62), "f": (42, 36, 17, 81)}


def history(name):
    s = P(name, "out").read_text(errors="replace")
    labels = {
        "pt": "INLET AND EXIT STAGNATION PRESSURES",
        "p": "INLET AND EXIT STATIC PRESSURES",
        "m": "INLET AND OUTLET MASS FLOW RATES",
        "h": "INLET AND OUTLET STAGNATION ENTHALPIES",
        "tt": "TOTAL TO TOTAL ISENTROPIC EFFICIENCY",
        "ts": "TOTAL TO STATIC ISENTROPIC EFFICIENCY",
        "kW": "STAGE WORK NEGLECTING ANY BLEED OR COOLING FLOWS",
        "pct": "PERCENTAGE SHROUD LEAKAGE FLOW",
        "W": "TOTAL FRICTIONAL WORK DONE ON ALL THE SHROUDS",
    }
    import pandas as pd

    d = {}
    for key, label in labels.items():
        a = np.array(
            [
                line.split()[: 2 if key in ["pt", "p", "m", "h"] else 1]
                for line in re.findall(label + r"\s*=(.*)", s)
            ],
            float,
        )
        for i, x in enumerate(a.T):
            d[key + ("12"[i] if len(a.T) == 2 else "")] = x
    f = pd.DataFrame(d)
    f["kg"] = f.m1 * f.pct / 100
    f["err_pct"] = 100 * (f.m2 / f.m1 - 1)
    f["kJkg"] = f.h1 - f.h2
    f["kWcheck"] = f.kJkg * f.m1 - f.kW
    iters = 200 * (1 + np.arange(len(f)))
    iters[-1] = int(
        P(name, "stage.log")
        .read_text()
        .splitlines()[-1]
        .split("STEP")[1]
        .split("AT")[0]
    )
    f.index = iters
    f.index.name = "step"
    f.to_csv(P(name, "history.csv"), float_format="%.9g")
    return f


def transfer(seed, old, key):
    """Resample the seven primary restart fields in blade-fitted coordinates."""
    from scipy.ndimage import map_coordinates
    from scipy.io import FortranFile

    def meta(g):
        i, k, j, n = grids[g]
        q = round(j / 2)
        J = 3 * j + n + 1
        x = np.array(
            [0, J - n - q - 1, J - q - 1, J - 1, J, J + q, J + q + n, 2 * J - 1]
        )
        return (k + 1, 2 * J, i + 1), x

    a, x = meta(old)
    b, y = meta(key)
    pts = np.array(
        np.meshgrid(
            np.linspace(0, a[0] - 1, b[0]),
            np.interp(np.arange(b[1]), y, x),
            np.linspace(0, a[2] - 1, b[2]),
            indexing="ij",
        )
    )
    path = P("interpolate_" + key)
    path.mkdir(exist_ok=True)
    with (
        FortranFile(P(seed, "flow_out"), "r") as rd,
        FortranFile(path / "flow_out", "w") as wr,
    ):
        wr.write_record(rd.read_ints(np.int32))
        for l in range(7):
            arr = rd.read_reals(np.float32).reshape(a)
            val = map_coordinates(arr, pts, order=1, mode="nearest")
            assert np.isfinite(val).all()
            wr.write_record(val)
    return str(path)


def pairs(key, seed, N):
    for g in [24, 32]:
        name = key + str(g) + "run"
        wheel(name, grids[key], N, g / 100000, seed=seed)
        print(history(name).tail(3).to_string(), flush=True)


def upstream(T):
    # pressure loss at fixed total enthalpy. Return temperature before the duct.
    cp, O = gas()
    O.update(cp.PT_INPUTS, 44.1e6, T)
    H = O.hmass()
    p = 44.1e6 / 0.99
    for _ in range(6):
        O.update(cp.PT_INPUTS, p, T)
        T += (H - O.hmass()) / O.cpmass()
    return T


def pairprice(key):
    # Shift upstream temperature with frozen efficiency to preserve specific work
    # at a common 25.3 MPa total, to avoid charging a pressure shift to the seal.
    import pandas as pd

    A, B = [history(key + str(g) + "run") for g in [24, 32]]
    assert (A.index == B.index).all()

    def ideal(T, p):
        return state(44.1e6, T, p)[3] * 0.001

    def price(r):
        T = 546.0
        H = ideal(T, 25.3e6)
        s = ideal(T + 0.1, 25.3e6) - H
        for _ in range(4):
            T += 0.1 * (H * r - ideal(T, 25.3e6)) / s
        return upstream(T) - upstream(546.0)

    def eff(x):
        return np.array([dh / ideal(546.0, p) for dh, p in zip(x.kJkg, x.pt2)])

    a, b = eff(A), eff(B)
    ans = pd.DataFrame(
        dict(
            d_leak_kg_s=B.kg - A.kg,
            d_leak_pctpt=B.pct - A.pct,
            dflow=B.m1 - A.m1,
            d_kW=B.kW - A.kW,
            d_pctpt_native=100 * (B.tt - A.tt),
            base_tt=a,
            new_tt=b,
            d_pctpt_heos=100 * (b - a),
            K=[price(r) for r in a / b],
            leak_only_K=[price(r) for r in (100 - A.pct) / (100 - B.pct)],
        ),
        index=A.index,
    )
    ans.to_csv(key + "_pair.csv", float_format="%.9g")
    print("paired", key, ans.tail(5).to_string(), flush=True)
    return ans


def outlet(name, sz):
    # Integrate frozen-gas total pressure from the saved conservative field.
    from scipy.io import FortranFile

    i, k, j, n = sz
    with FortranFile(P(name, "flow_out"), "r") as f:
        step = f.read_ints(np.int32)[0]
        v = np.array(
            [
                f.read_reals(np.float32).reshape(k + 1, 2 * (n + 3 * j + 1), i + 1)[
                    :, -2
                ]
                for _ in range(5)
            ],
            float,
        )
    rho, x, y, z, E = v
    Ek = 0.5 * (x * x + y * y + z * z) / rho**2
    cp, O = gas()

    def calc(r, e, ke):
        T = 480.0
        for _ in range(8):
            O.update(cp.DmassT_INPUTS, r, T)
            res = e - O.umass()
            if abs(res) < 1e-5:
                break
            T += res / O.cvmass()
        else:
            raise ValueError("static")
        H, S, T0 = O.hmass() + ke, O.smass(), T
        for _ in range(8):
            O.update(cp.DmassT_INPUTS, r, T0)
            dh, ds = H - O.hmass(), S - O.smass()
            if max(abs(dh), abs(ds * T0)) < 0.0001:
                break
            dp = r * (dh - T0 * ds)
            dT = (
                dh + (O.isobaric_expansion_coefficient() * T0 - 1) * dp / r
            ) / O.cpmass()
            r += r * (
                O.isothermal_compressibility() * dp
                - O.isobaric_expansion_coefficient() * dT
            )
            T0 += dT
        else:
            raise ValueError("stagnation")
        return H, O.p(), T0, T

    field = np.array(
        [calc(r, e - ke, ke) for r, e, ke in zip(rho.flat, (E / rho).flat, Ek.flat)]
    )
    rad = np.linspace(0.088, 0.122, k + 1)
    w = x * rad[:, None]
    w[[0, -1]] *= 0.5
    w[:, [0, -1]] *= 0.5
    H, p, T0, T = np.average(field, axis=0, weights=w.ravel())
    h0, _, _, dh, _ = state(p=p)
    print(
        "exit",
        name,
        "step",
        step,
        "kg/s,H,pt,Tt,T,eta_tt",
        w.sum() * 2 * pi * 0.034 / i / k,
        H,
        p,
        T0,
        T,
        (h0 - H) / dh,
        flush=True,
    )
    return H, p, T0, T, (h0 - H) / dh


def assess(key):
    print("inlet before duct K", upstream(546.0))
    for g in [24, 32]:
        outlet(key + str(g) + "run", grids[key])
    return pairprice(key)


def summary(keys):
    """Summarize solver outputs. It is possible to summarize one pair at a time."""
    import pandas as pd

    def detail(name):
        h = pd.read_csv(P(name, "history.csv"))
        o = P(name, "out").read_text()
        warnings = [
            list(map(int, l.split()[-4:]))
            for l in o.splitlines()
            if "POINTS OUTSIDE" in l
        ]
        r = P(name, "stage.log").read_text().splitlines()[-1]
        x = dict(
            **json.loads(P(name, "stats").read_text()),
            **dict(h.iloc[-1]),
            checks=len(warnings),
            bad=np.sum(warnings),
            changes=o.count("CHANGED VALUE"),
            emax=float(r[15:27]),
            eavg=float(r[27:39]),
            econt=float(r[39:51]),
        )
        # Compare inlet and outlet enthalpy fluxes using their own mass flows.
        # A mass defect makes this diagnostic depend on the enthalpy reference.
        x["flux_kW"] = x["m1"] * x["h1"] - x["m2"] * x["h2"] - x["kW"]
        x["flux_pct"] = 100 * x["flux_kW"] / (x["m1"] * x["h1"])
        x["bend_MPa"] = (
            6
            * (x["kW"] * 1000 / (0.105 * 27000 * pi / 30) / 43)
            * 0.034
            / 2
            / (0.022 * 0.005**2)
            * 1e-6
        )
        return x

    a = []
    q = []
    for key in keys:
        x = pd.read_csv(key + "_pair.csv").tail(5)
        b, n = [detail(key + g + "run") for g in ["24", "32"]]
        a.extend([b, n])
        i, k, j, t = grids[key]
        q.append(
            dict(
                grid=key,
                cells=i * k * 2 * (t + 3 * j),
                dLeak=x.d_leak_kg_s.iloc[-1],
                dTT=x.d_pctpt_heos.iloc[-1],
                dkw=x.d_kW.iloc[-1],
                dFlux_kW=n["flux_kW"] - b["flux_kW"],
                dK=x.K.iloc[-1],
                meanK=x.K.mean(),
                minK=x.K.min(),
                maxK=x.K.max(),
                leakK=x.leak_only_K.iloc[-1],
                dErr=(n["m2"] - n["m1"]) - (b["m2"] - b["m1"]),
            )
        )
    print(pd.DataFrame(a).to_csv(index=False, float_format="%.9g"))
    print(pd.DataFrame(q).to_csv(index=False, float_format="%.9g"))
    if len(q) > 1:
        for k in "dLeak", "dK", "meanK", "leakK":
            print(
                k,
                "relative last pair change %",
                abs((q[-1][k] - q[-2][k]) / q[-1][k]) * 100,
            )


if __name__ == "__main__":
    if "--summary" in sys.argv:
        summary(sys.argv[-1] if sys.argv[-1] != "--summary" else "cmf")
        sys.exit(0)
    build()
    nozzle()
    lut()
    realnozzle()
    search()
    if "--check" in sys.argv:
        sys.exit(0)
    wheel("c24", grids["c"], 3290)
    wheel("cbase", grids["c"], 3200, seed="c24")
    for seed in ["c24", "cbase"]:
        history(seed)
    pairs("c", "cbase", 2400)
    assess("c")
    for key, N in [("m", 3200), ("f", 4000)]:
        pairs(key, transfer("cbase", "c", key), N)
        assess(key)
    summary("cmf")
