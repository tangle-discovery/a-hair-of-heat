"""Engine Teams inherited section, analytical checks only. python run.py"""

import os, csv, sys

for k in [
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "OMP_NUM_THREADS",
    "BLIS_NUM_THREADS",
]:
    os.environ[k] = "1"
if hasattr(os, "sched_getaffinity"):
    os.sched_setaffinity(0, [min(os.sched_getaffinity(0))])
import numpy as np
from numpy import pi, sqrt
from scipy.linalg import solve, eigh


exhibit = False
prefix = ""


def save(name, cols, rows):
    name = prefix + name
    with open(name + ".csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols.split())
        for row in rows:
            w.writerow(
                [
                    format(v, ".11g") if isinstance(v, (float, np.floating)) else v
                    for v in row
                ]
            )


# SI, review/layout and work/stage/code
a, b, R, d, h, W, t = 0.023, 0.088, 0.105, 0.122, 0.034, 0.022, 0.005
Z, V, om = 43, 31, 27000 * pi / 30
rho, nu = 8440, 0.32


def disc(n, E, w, therm=lambda r: 0.0, rim=0.0):
    # radial linear two-node elements, integral per radian
    x = np.linspace(a, b, n + 1)
    K = np.zeros((n + 1, n + 1))
    F = np.zeros(n + 1)
    F[-1] = rim
    D = E / (1 - nu**2) * np.array([[1, nu], [nu, 1]])
    l = (b - a) / n

    def interp(j, c):
        N = np.array([1 - c, c])
        r = x[j] + c * l
        return N, r, np.array([np.array([-1.0, 1.0]) / l, N / r])

    for j in range(n):
        S = slice(j, j + 2)
        for c in (0.5 - 0.5 / sqrt(3), 0.5 + 0.5 / sqrt(3)):
            N, r, B = interp(j, c)
            K[S, S] += B.T @ D @ B * r * W * l / 2
            F[S] += (
                (rho * r * w * w * N + B.T @ D @ np.full(2, therm(r))) * r * W * l / 2
            )
    u = solve(K, F, assume_a="pos")
    stress = []
    for j in range(n):
        _, r, B = interp(j, 0.5)
        stress.append([r, *(D @ (B @ u[j : j + 2] - therm(r)))])
    return u, np.array(stress)


def bending(n, E, P):
    # Hermite Euler Bernoulli, uniform distributed tangential load
    l = h / n
    I = W * t**3 / 12
    q = P / (om * R * Z * h)
    K = np.zeros((2 * n + 2, 2 * n + 2))
    M = K.copy()
    F = K[:, 0].copy()
    for j in range(n):
        S = slice(2 * j, 2 * j + 4)
        for c, wt in zip(*np.polynomial.legendre.leggauss(4)):
            z = (c + 1) / 2
            N = np.array(
                [
                    1 - 3 * z * z + 2 * z**3,
                    l * z * (1 - z) ** 2,
                    3 * z * z - 2 * z**3,
                    l * z * z * (z - 1),
                ]
            )
            B = (
                np.array([12 * z - 6, l * (6 * z - 4), 6 - 12 * z, l * (6 * z - 2)])
                / l**2
            )
            K[S, S] += E * I * np.outer(B, B) * wt * l / 2
            M[S, S] += rho * W * t * np.outer(N, N) * wt * l / 2
            F[S] += N * q * wt * l / 2
    u = np.r_[0.0, 0.0, solve(K[2:, 2:], F[2:], assume_a="pos")]
    freq = sqrt(eigh(K[2:, 2:], M[2:, 2:], subset_by_index=[0, 0])[0][0]) / (2 * pi)
    return [
        abs((K @ u - F)[1]) * t / 2 / I * 1e-6,
        q * h * h * t / 4 / I * 1e-6,
        u[-2] * 1e3,
        q * h**4 / (8 * E * I) * 1e3,
        freq,
        1.875104068711961**2 * sqrt(E * I / (rho * W * t * h**4)) / (2 * pi),
    ]


def benchmark():
    E = 170e9
    w = 1.15 * om
    rows = []
    for n in (8, 16, 32, 64, 128, 256):
        u, s = disc(n, E, w)
        exact = rho * w * w / 4 * ((3 + nu) * b * b + (1 - nu) * a * a)
        tip = rho * w * w / 4 * ((3 + nu) * a * a + (1 - nu) * b * b) * b / E
        # hoop stress from free bore hoop strain, independent interior comparison
        bore = u[0] * E / a
        r = s[:, 0]
        hoop = (
            rho
            * w
            * w
            / 8
            * ((3 + nu) * (a * a + b * b + a * a * b * b / r**2) - (1 + 3 * nu) * r * r)
        )
        rows.append(
            [
                n,
                bore / 1e6,
                exact / 1e6,
                100 * (bore / exact - 1),
                1e3 * u[-1],
                1e3 * tip,
                100 * (u[-1] / tip - 1),
                np.max(abs(s[:, 2] - hoop)) / 1e6,
            ]
        )
    save(
        "annulus",
        "n bore_MPa exact_MPa err_pct tip_mm exact_mm tip_err_pct max_mid_hoop_err_MPa",
        rows,
    )
    assert abs(rows[-1][3]) < 0.01
    rows = [
        [n, p, *bending(n, E, p * 1e6)] for p in [21, 27] for n in (1, 2, 4, 8, 16, 32)
    ]
    save("bending", "n MW root_MPa exact_MPa tip_mm exact_mm f_Hz exact_Hz", rows)
    assert max(abs(rows[-1][i] / rows[-1][i + 1] - 1) for i in (2, 4, 6)) < 1e-5


benchmark()
from scipy.sparse import coo_matrix, csr_matrix, block_diag, vstack, diags, kron, eye
from scipy.sparse.linalg import splu, eigsh
import time

# Coordinates (r,theta,z). 3D solid blade + solid of revolution disc and band.
# "n" is circumferential harmonic of displacement in cylindrical components.
Em = 170e9
lam = Em * nu / ((1 + nu) * (1 - 2 * nu))
mu = Em / (2 * (1 + nu))
C = np.diag([2 * mu] * 3 + [mu] * 3)
C[:3, :3] += lam
arc = 2 * pi / Z
rt = 0.126
pitch = 0.006
top = d + 0.002 + 3 * 0.00025 * 0.002 / W
T0 = 294.15


def eps(T):
    return (
        (T - T0)
        * np.interp(
            np.asarray(T) - 273.15,
            [21, 100, 200, 300, 400, 500],
            [13, 13.7, 14.6, 14.9, 15.3, 15.7],
        )
        * 1e-6
    )


def limits(T):
    f = 1.8 * (np.asarray(T) - 273.15) + 32
    return np.array(
        [
            np.interp(f, [70, 200, 400, 600, 800, 1000], v) * 6.894757293
            for v in ([111, 108, 103, 105, 105, 92], [160, 150, 149, 146, 124, 95])
        ]
    )


def section(fr, r):
    ao, bo = (
        np.tan(np.deg2rad([-57, -74.5]))[:, None]
        - om * (r - R) / np.array([67.0, 88.0])[:, None]
    )
    y = W * (ao * fr + (bo - ao) * fr**2 / 2 - 0.375 * ao - 0.125 * bo)
    thick = t * np.maximum(0, 4 * fr * (1 - fr)) ** 0.8 * (1.15 - 0.3 * fr)
    return y, thick


def poly(c):
    return np.stack((0.5 * c * (c - 1), 1 - c * c, 0.5 * c * (c + 1)), axis=-1)


def quadrature(N):
    # Q2 tensor product connectivity and 3-point Gauss quadrature
    dim = len(N)
    base = np.indices(N).reshape(dim, -1).T * 2
    ind = np.indices((3,) * dim).reshape(dim, -1).T
    conn = np.ravel_multi_index(
        (base[:, None, :] + ind).transpose(2, 0, 1), 2 * np.array(N) + 1
    )
    x, w = np.polynomial.legendre.leggauss(3)
    q = x[ind]
    p = poly(q)
    dp = np.stack((q - 0.5, -2 * q, q + 0.5), axis=-1)

    def arr(i):
        return np.prod(
            [(dp if j == i else p)[:, j, ind[:, j]] for j in range(dim)], axis=0
        )

    return (
        conn,
        arr(-1),
        np.stack([arr(i) for i in range(dim)], axis=2),
        np.prod(w[ind], axis=1),
    )


def mat(data, ind, nodes):
    return csr_matrix(
        (data.ravel(), ind.ravel(), np.arange(0, ind.size + 1, ind.shape[-1])),
        shape=(len(ind), nodes),
    )


def join(A):
    return vstack(A, format="csr")


def matrix(A):
    return np.stack(A, axis=-1)


def dotw(A, w, B):
    return A.conj().T @ B.multiply(w[:, None])


# Exhibit page source/shape. Dimensions in mm converted to SI.
def profile(n):
    # place axial planes at each break. A vertical face is spread over 0.25 mm.
    nodes = np.array([23, 31, 33, 33.25, 34, 37, 38, 41, 69, 72, 78, 80, 80.5, 88])
    count = np.ones(len(nodes) - 1, int)
    for i in range(n - len(count)):
        count[np.argmax(np.diff(nodes) / count)] += 1
    r = np.r_[
        np.concatenate(
            [
                np.linspace(lo, hi, 2 * m, endpoint=False)
                for lo, hi, m in zip(nodes, nodes[1:], count)
            ]
        ),
        88.0,
    ]
    lo = np.interp(
        r, [23, 31, 34, 38, 69, 78, 80, 88], [-18, -18, -14, -10, -6.2, -7.4, -11, -11]
    )
    hi = np.interp(
        r,
        [23, 33, 33.25, 37, 41, 72, 78, 80.5, 88],
        [17, 17, 15, 10.5, 8.8, 6.4, 7.5, 11, 11],
    )
    return r / 1e3, lo / 1e3, hi / 1e3


def endflare(n):
    # Uniform parameter arc for the two fillets and a straight radial middle
    k = 1 if n < 12 else 2
    phi = np.linspace(0, pi / 2, 2 * k + 1)
    r = 0.00084 * (1 - np.cos(phi))
    f = 0.00084 * (1 - np.sin(phi))
    return np.r_[
        b + r, np.linspace(b + r[-1], d - r[-1], 2 * (n - 2 * k) + 1)[1:-1], d - r[::-1]
    ], np.r_[f, np.zeros(2 * (n - 2 * k) - 1), f[::-1]]


def collar_mass(rr, nz):
    # thin added annuli, distribute by radial influence intervals to the aft face
    x = np.r_[rr[0], (rr[:-1] + rr[1:]) / 2, rr[-1]]
    m = np.zeros((len(rr), nz))
    for i, j, height in [(23.25, 32.8, 1.35), (24.5, 31.5, 2.65), (25.5, 29.5, 0.9)]:
        m[:, -1] += (
            rho
            * arc
            * height
            * 0.001
            / 2
            * np.diff(np.clip(x, i * 0.001, j * 0.001) ** 2)
        )
    return m.ravel()


class Body:
    def __init__(self, name, N):
        self.name = name
        self.N = N
        self.shape = 2 * np.array(N) + 1
        rr = np.linspace(
            *{"disc": (a, b), "blade": (b, d), "band": (d, top)}[name], self.shape[0]
        )
        zz = np.linspace(-W / 2, W / 2, self.shape[1])
        ids, H, G, wt = quadrature(N)
        if name == "blade" and exhibit:
            rr, flare = endflare(N[0])
        if name == "blade":
            r, z, u = np.meshgrid(
                rr, zz, np.linspace(-0.5, 0.5, self.shape[2]), indexing="ij"
            )
            r, z, u = r.ravel(), z.ravel(), u.ravel()
            if exhibit:
                phi = pi * (z / W + 0.5)
                # continuous formula evaluated on the FE grid
                frac = 0.5 * (1 - np.cos(phi))
                s = (r - b) / (d - b) - 0.5
                flare = np.repeat(flare, self.shape[1] * self.shape[2])
                z = -0.010 + 0.020 * frac - np.cos(phi) * flare
                mid = 0.001 * (-3 + 22 * frac - 25 * frac**2 + s * (frac - 0.5) * 4)
                wid = (
                    2
                    * np.sin(phi)
                    * (0.00207 * (1 - 0.22 * s) * (1.45 - 0.98 * frac) + flare)
                )
            else:
                mid, wid = section(z / W + 0.5, r)
            # finite edge cutoff prevents collapsed element Jacobian
            width = np.maximum(wid, 1e-5)
            angle = (mid + u * width) / r
            xyz = matrix([r * np.cos(angle), r * np.sin(angle), z])
            self.pos = matrix([r, angle, z])
        else:
            r, z = np.meshgrid(rr, zz, indexing="ij")
            if exhibit and name == "disc":
                rr, l, hz = profile(N[0])
                r = np.broadcast_to(rr[:, None], z.shape)
                z = l[:, None] + (hz - l)[:, None] * (z / W + 0.5)
            xyz = matrix([r.ravel(), z.ravel()])
        self.xyz = xyz
        self.nn = len(xyz)
        self.nd = 3 * len(xyz)
        xx = xyz[ids]
        J = np.einsum("eik,qij->eqkj", xx, G)
        det = np.linalg.det(J) * (-1 if name == "blade" else 1)
        self.minJ = det.min()
        assert det.min() > 1e-20
        deriv = np.einsum("qij,eqjk->eqik", G, np.linalg.inv(J))
        x = (H @ xx).reshape(-1, len(N))
        if name == "blade":
            self.r = np.hypot(x[:, 0], x[:, 1])
            self.theta = np.arctan2(x[:, 1], x[:, 0])
            self.dv = (det * wt).ravel()
        else:
            self.r = x[:, 0]
            self.dv = (det * wt).ravel() * self.r * arc
        self.z = x[:, -1]
        self.ng = len(x)
        index = np.repeat(ids, len(wt), axis=0)

        def build(D):
            return mat(D.reshape(len(index), -1), index, len(xyz))

        self.H = build(np.broadcast_to(H, (len(ids), *H.shape)))
        self.D = [build(deriv[:, :, :, i]) for i in range(len(N))]
        self.mass = rho * self.dv.sum()
        self.M = kron(eye(3), dotw(self.H, self.dv * rho, self.H), format="csr")
        self.addmass = np.zeros(self.nn)
        if name == "disc" and exhibit:
            self.addmass = collar_mass(rr, len(zz))
            self.mass += self.addmass.sum()
            self.M += diags(np.tile(self.addmass, 3))
        self.K0 = diags(np.repeat([1.0, 1.0, 0.0], self.nn)) @ self.M

    def build(self, n):
        from scipy.sparse import hstack

        n0 = self.nn
        O = csr_matrix((self.ng, n0))

        def row(*A):
            return hstack(A, format="csr")

        if self.name == "blade":
            x, y, z = self.D
            L = [
                [row(x, O, O), row(y, O, O), row(z, O, O)],
                [row(O, x, O), row(O, y, O), row(O, z, O)],
                [row(O, O, x), row(O, O, y), row(O, O, z)],
            ]
        else:
            x, z = self.D
            j = self.H.multiply((1 / self.r)[:, None])
            y = 1j * n * j if n else O
            L = [
                [row(x, O, O), row(y, -j, O), row(z, O, O)],
                [row(O, x, O), row(j, y, O), row(O, z, O)],
                [row(O, O, x), row(O, O, y), row(O, O, z)],
            ]
        self.L = L
        self.B = join(
            [
                L[0][0],
                L[1][1],
                L[2][2],
                L[0][1] + L[1][0],
                L[1][2] + L[2][1],
                L[0][2] + L[2][0],
            ]
        )
        self.K = self.B.conj().T @ (kron(C, diags(self.dv), format="csr") @ self.B)
        if n:
            return
        # load columns rated spin, rated torque at 21 MW, thermal strains at bore/root/tip
        F = np.zeros((self.nd, 5))
        if self.name == "blade":
            c, s = np.cos(self.theta), np.sin(self.theta)
            q = 21e6 / (om * Z) / (self.dv @ self.r)
            for i, (rad, tan) in enumerate([(c, -s), (s, c)]):
                I = slice(i * n0, (i + 1) * n0)
                F[I, 0] = self.H.T @ (rho * om**2 * self.r * rad * self.dv)
                F[I, 1] = self.H.T @ (q * tan * self.dv)
        else:
            F[:n0, 0] = self.H.T @ (rho * om**2 * self.r * self.dv)
            F[:n0, 0] += self.addmass * self.xyz[:, 0] * om**2
        self.T = matrix([np.interp(self.r, [a, b, d], v) for v in np.eye(3)])
        F[:, 2:] = self.B[: 3 * self.ng].T @ np.tile(
            (3 * lam + 2 * mu) * self.T * self.dv[:, None], (3, 1)
        )
        self.F = F

    def response(self, u):
        self.u = u
        e = (self.B @ u).reshape(6, self.ng, 5)
        e[:3, :, 2:] -= self.T
        self.s = np.einsum("ij,jkl->kil", C, e) * 1e-6

    def tensor(self, p):
        x, y, z, xy, yz, xz = (self.s @ p).T
        return np.array([[x, xy, xz], [xy, y, yz], [xz, yz, z]])

    def stiffness(self, p):
        # initial stress matrix, subtract spin softening separately
        S = self.tensor(p) * self.dv * 1e6
        if self.name == "blade":
            D = join(self.D)
            from scipy.sparse import bmat

            K = D.T @ (bmat([[diags(x) for x in row] for row in S], format="csr") @ D)
            return kron(eye(3), K, format="csr")
        from scipy.sparse import bmat

        A = bmat([[diags(x) for x in row] for row in S], format="csr")
        return sum(join(l).conj().T @ (A @ join(l)) for l in self.L)


def tie(bodies, n):
    disc3, blade, band = bodies
    off = np.cumsum([0] + [x.nd for x in bodies])
    dof = off[-1]
    active = np.ones(dof, dtype=bool)
    # free radial bore, torsion restrained, axial datum at midplane
    nz = disc3.shape[1]
    active[disc3.nn : disc3.nn + nz] = False
    active[2 * disc3.nn + nz // 2] = False
    if n:
        active[2 * disc3.nn : 2 * disc3.nn + nz] = False
    ii = []
    jj = []
    vv = []
    for k, ring, r in [(0, disc3, b), (2, band, d)]:
        B = np.flatnonzero(abs(blade.pos[:, 0] - r) < 1e-9)
        angle = blade.pos[B, 1]
        q = (blade.pos[B, 2] / W + 0.5) * ring.N[1]
        j = np.clip(q.astype(int), 0, ring.N[1] - 1)
        L = poly(2 * (q - j) - 1)
        c, s = np.cos(angle), np.sin(angle)
        phase = np.exp(1j * n * angle) if n else np.ones(len(angle))
        start = off[k] + (ring.nn - ring.shape[1] if k == 0 else 0)
        for ia, ib, coef in [
            (0, 0, c),
            (0, 1, -s),
            (1, 0, s),
            (1, 1, c),
            (2, 2, np.ones_like(c)),
        ]:
            row = off[1] + B + ia * blade.nn
            active[row] = False
            for i in range(3):
                ii.extend(row)
                jj.extend(start + ib * ring.nn + 2 * j + i)
                vv.extend(phase * coef * L[:, i])
    A = coo_matrix((vv, (ii, jj)), shape=(dof, dof)).tocsr() + eye(dof, format="csr")
    return A[:, active]


def block(bodies, attr):
    return block_diag([getattr(x, attr) for x in bodies], format="csr")


def setup(level):
    nr, nz, ns, nc, nt, nb = [
        (8, 3, 4, 6, 1, 1),
        (16, 5, 6, 10, 1, 2),
        (24, 8, 9, 16, 2, 2),
        (36, 12, 12, 24, 2, 3),
        (44, 16, 16, 32, 2, 3),
    ][level]
    if exhibit:
        nr, nz, ns, nc, nt, nb = [
            (16, 4, 6, 8, 1, 1),
            (22, 6, 8, 12, 1, 2),
            (28, 8, 10, 14, 2, 2),
            (36, 10, 12, 18, 2, 2),
            (44, 12, 14, 22, 2, 3),
        ][level]
    parts = [
        Body("disc", (nr, nz)),
        Body("blade", (ns, nc, nt)),
        Body("band", (nb, nz)),
    ]
    for body in parts:
        body.build(0)
    A = tie(parts, 0)
    k = (A.T @ block(parts, "K") @ A).tocsc()
    f = A.T @ join_dense(parts)
    x = splu(k).solve(f)
    err = np.linalg.norm(k @ x - f, axis=0) / np.linalg.norm(f, axis=0)
    assert err.max() < 1e-6, err
    u = A @ x
    j = 0
    for p in parts:
        p.response(u[j : j + p.nd])
        j += p.nd
    return parts, err.max(), k.shape[0]


def join_dense(parts):
    return np.vstack([p.F for p in parts])


def vm(S):
    x, y, z, u, v, w = S.T
    return sqrt(
        0.5 * ((x - y) ** 2 + (y - z) ** 2 + (z - x) ** 2) + 3 * (u * u + v * v + w * w)
    )


Tnom = np.array([380.0, 470.0, 510.0])


def inputs(speed=1.0, power=21.0, T=Tnom):
    return np.r_[speed**2, power / 21.0, eps(T)]


def modes(parts, level, n, power=21, speeds=(1.0, 1.15), count=14):
    for p in [parts[0], parts[2]]:
        p.build(n)
    A = tie(parts, n)

    def red(B):
        return (A.conj().T @ B @ A).tocsc()

    K = red(block(parts, "K"))
    M = red(block(parts, "M"))
    D = red(block(parts, "K0"))
    out = []
    for speed in speeds:
        P = inputs(speed, power)
        Kg = red(block_diag([p.stiffness(P) for p in parts], format="csr"))
        Kt = K + Kg - (speed * om) ** 2 * D
        F = V * om * speed / (2 * pi)
        val, y = eigsh(
            Kt,
            k=count,
            M=M,
            sigma=0.0,
            which="LM",
            v0=np.random.default_rng(167).normal(size=A.shape[1]),
            tol=1e-11,
        )
        for i, j in enumerate(np.argsort(val)):
            f = np.sign(val[j]) * sqrt(abs(val[j])) / 2 / pi
            q = y[:, j]
            u = A @ q
            s = parts[0].nd
            sl = slice(s, s + parts[1].nd)
            frac = np.vdot(u[sl], parts[1].M @ u[sl]).real
            err = np.linalg.norm(Kt @ q - val[j] * (M @ q)) / np.linalg.norm(Kt @ q)
            order = {0: 1, 12: 1, 19: 2, 7: 3}[n]
            out.append(
                [
                    level,
                    power,
                    speed,
                    n,
                    i + 1,
                    f,
                    frac,
                    err,
                    F,
                    100 * (f / F - 1),
                    order,
                    100 * (f / (F * order) - 1),
                ]
            )
    return out


modecols = "level MW_rated speed harmonic mode Hz blade_kinetic_fraction residual vane_Hz delta_pct order delta_order_pct"


def project(p):
    s = p.s.copy()
    if p.name == "blade":
        c = np.cos(p.theta)[:, None]
        q = np.sin(p.theta)[:, None]
        x, y, z, u, v, w = p.s.transpose(1, 0, 2)
        s[:, 0] = x * c * c + y * q * q + 2 * u * c * q
        s[:, 1] = x * q * q + y * c * c - 2 * u * c * q
        s[:, 3] = (y - x) * c * q + u * (c * c - q * q)
        s[:, 4] = v * c - w * q
        s[:, 5] = v * q + w * c
    return s


def groups(p):
    # radial Gauss planes, weights from volume / radial increment
    shape = (p.N[0], -1, 3, 3 ** (len(p.N) - 1))
    ids = np.arange(p.ng).reshape(shape).transpose(0, 2, 1, 3).reshape(3 * p.N[0], -1)
    return ids


def cut(p):
    S = project(p)
    idx = groups(p)
    w = p.dv[idx]
    w = w / w.sum(axis=1)[:, None]
    net = np.einsum("ij,ijkl->ikl", w, S[idx])
    r = (p.r[idx] * w).sum(axis=1)
    tz = np.einsum("ij,ijk->ik", w, p.T[idx])
    # radial pull plus uniaxial bending on projected blade section
    if p.name == "blade":
        X = matrix([np.ones(p.ng), p.theta * p.r, p.z])[idx]
        Y = X.transpose(0, 2, 1) * w[:, None, :]
        bend = X @ np.linalg.solve(Y @ X, Y @ S[idx, 0, :])
    else:
        bend = None
    q = p.dv / p.r
    hoop = (q @ S[:, 1]) / q.sum()
    return r, net, tz, bend, hoop


def strength(p, level, power, speed, T, which, record):
    r, net, tz, bend, hoop = record
    fy, fu = limits(tz @ T)
    v = inputs(speed, power, T)
    m = v.copy()
    m[2:] = 0
    spin = m.copy()
    spin[1] = 0
    thermal = v - m

    def assess(k, section, measure):
        return np.maximum(
            measure(section @ (k * m + thermal)), measure(section @ (k * m))
        )

    def ratio(S, mat):
        k = np.argmax(S / mat)
        return [S[k], mat[k], mat[k] / S[k] - 1, r[k] * 1000]

    V = net @ v
    Y = assess(1.1, net, vm)
    U = assess(1.4, net, vm)
    B = vm(net @ (1.5 * spin))
    tag = [level, which, power, speed, p.name]
    peak = vm(p.s @ v)
    j = np.argmax(peak)
    loc = assess(1.1, p.s, vm)
    lf = limits(p.T @ T)[0]
    # spin-only mean hoop plane through axis, minimum UTS along that cut
    demand = 1.5 * (hoop @ spin)
    diam = [demand, min(fu) / demand - 1] if p.name != "blade" else ["", ""]
    lin = (
        [*ratio(assess(1.1, bend, lambda x: np.max(abs(x), axis=1)), fy)]
        if bend is not None
        else [""] * 4
    )
    if bend is not None:
        lin.extend(ratio(assess(1.4, bend, lambda x: np.max(abs(x), axis=1)), fu))
        lin.extend(ratio(np.max(abs(bend @ (1.5 * spin)), axis=1), fu))
    else:
        lin += [""] * 8
    row = tag + [
        vm(V).max(),
        *ratio(Y, fy),
        *ratio(U, fu),
        *ratio(B, fu),
        *diam,
        peak[j],
        p.r[j] * 1e3,
        p.z[j] * 1e3,
        1 / np.max(loc / lf) - 1,
        *lin,
    ]
    field = []
    if which == "base":
        for i in range(len(r)):
            br = bend[i] @ v if bend is not None else None
            field.append(
                tag
                + [
                    r[i] * 1e3,
                    tz[i] @ T,
                    *V[i],
                    vm(V)[i],
                    Y[i],
                    U[i],
                    B[i],
                    fy[i],
                    fu[i],
                    min(br) if br is not None else "",
                    max(br) if br is not None else "",
                ]
            )
    return row, field


strcols = "level case MW_rated speed part max_mem_vm_MPa Y_MPa Yref_MPa Y_MS Yr_mm U_MPa Uref_MPa U_MS Ur_mm spinU_MPa spinUref_MPa spinU_MS spinUr_mm diamU_MPa diamU_MS peak_vm_MPa peak_r_mm peak_z_mm localY_MS bendY_MPa bendYref_MPa bendY_MS bendYr_mm bendU_MPa bendUref_MPa bendU_MS bendUr_mm bendSpinU_MPa bendSpinUref_MPa bendSpinU_MS bendSpinUr_mm"
fieldcols = "level case MW_rated speed part r_mm K rr_MPa tt_MPa zz_MPa rt_MPa tz_MPa rz_MPa vm_MPa Y_MPa U_MPa spinU_MPa Yref_MPa Uref_MPa bendmin_MPa bendmax_MPa"


def coefficients(parts):
    D, P, S = parts

    def nodal(p, idx):
        return p.u[: p.nn].reshape(*p.shape, 5)[idx]

    G = nodal(S, -1)
    u = np.array(
        [
            np.interp(j * pitch, np.linspace(-W / 2, W / 2, len(G)), G[:, k])
            for j in (-1, 0, 1)
            for k in range(5)
        ]
    ).reshape(3, 5)
    u[:, 4] += rt - top
    u[:, :2] *= rt / top
    return (
        np.vstack(
            [
                nodal(D, 0).mean(axis=0),
                nodal(D, -1).mean(axis=0),
                nodal(S, 0).mean(axis=0),
                u,
            ]
        )
        * 1e3
    )


temps = {
    "base": Tnom,
    "uniform": np.full(3, 510.0),
    "steep": np.array([320.0, 470.0, 540.0]),
    "parent_hot": np.array([450.0, 620.0, 730.0]),
}


def statics(parts, level):
    rows = []
    fields = []
    checks = []
    for p in parts:
        record = cut(p)
        uniform = np.r_[0.0, 0.0, 0.001, 0.001, 0.001]
        checks.append(
            [
                level,
                p.name,
                *p.N,
                *([""] if len(p.N) == 2 else []),
                p.mass,
                p.ng,
                vm(p.s @ uniform).max(),
            ]
        )
        for name, T in temps.items():
            if name != "base" and level < 3:
                continue
            for speed in (1.0, 1.15):
                for power in (21, 27):
                    row, field = strength(p, level, power, speed, T, name, record)
                    rows.append(row)
                    fields += field
    save("strength" + str(level), strcols, rows)
    save("fields" + str(level), fieldcols, fields)
    save(
        "mesh" + str(level),
        "level part nr nz nt sector_kg points uniform_vm_MPa",
        checks,
    )
    save(
        "response" + str(level),
        "level station spin_mm torque_mm mm_per_bore_strain mm_per_root_strain mm_per_tip_strain",
        [
            [level, key, *c]
            for key, c in zip(
                ["bore", "rim", "shroud", "left", "middle", "right"],
                coefficients(parts),
            )
        ],
    )


def house(a_mm, T, mpa=0.0, E=Em):
    # free annulus, pressure sensitivity only, outer radius convention in layout
    o = a_mm + 9
    return a_mm * (eps(T) + mpa * 1e6 / E * ((a_mm**2 + o**2) / (o**2 - a_mm**2) + nu))


def gaps(G, size=10000):
    H = 450.0
    base = max(G[3:] @ inputs())
    rng = np.random.default_rng(201294)
    db, dr, dx, dy, px, py, bc, ang, Tb, Tr, Ts, Th, scale, E = (
        rng.normal(0, 0.05, size),
        rng.normal(0, 0.02, size),
        *rng.normal(0, 0.02, (2, size)),
        *rng.normal(0, 0.015, (2, size)),
        rng.uniform(0, 0.04, size),
        rng.uniform(0, 2 * pi, size),
        rng.uniform(320, 440, size),
        rng.uniform(430, 510, size),
        rng.uniform(480, 540, size),
        rng.uniform(375, 525, size),
        rng.uniform(0.95, 1.05, size),
        rng.uniform(0.95, 1.05, size),
    )
    # bore diameter tolerance, crest radius tolerance, runout phasor and offset of play,
    # plus shaft-bore radial offset with random azimuth
    ex = dx + px + bc * np.cos(ang)
    ey = dy + py + bc * np.sin(ang)
    ecc = np.hypot(ex, ey)
    raw = {
        "sample": np.arange(size),
        "dbore_mm": db,
        "dtip_mm": dr,
        "runx_mm": dx,
        "runy_mm": dy,
        "playx_mm": px,
        "playy_mm": py,
        "bore_offset_mm": bc,
        "angle_rad": ang,
        "ecc_mm": ecc,
        "bore_K": Tb,
        "root_K": Tr,
        "tip_K": Ts,
        "housing_K": Th,
        "alpha_scale": scale,
        "E_scale": E,
    }
    results = []
    bands = []
    for g in (0.24, 0.32):
        # invert rated 21 MW centreline minimum over three fins once
        cold = (126 + g + base) / (1 + eps(H)) - 126
        for speed, power in [(0, 0), (1.0, 21), (1.15, 21), (1.0, 27), (1.15, 27)]:
            tag = "g%d_%d_%d" % (round(g * 100), round(speed * 100), power)
            temp = H if speed else T0
            p = inputs(speed, power) if speed else np.zeros(5)
            rock = G @ p
            wh = max(rock[3:])
            dh = house(126 + cold, temp)
            med = cold + dh - wh
            if speed == 1 and power == 21:
                assert abs(med - g) < 1e-10
            exact = G[3:, :2] @ p[:2]
            heat = (
                G[3:, 2:] @ eps(np.array([Tb, Tr, Ts])) * scale
                if speed
                else np.zeros((3, size))
            )
            wheel = np.max(exact[:, None] / E + heat, axis=0)
            ho = house(126 + cold + db / 2, Th) * scale if speed else 0
            gap = cold + db / 2 - dr + ho - wheel
            near = gap - ecc
            raw[tag + "_mean"] = gap
            raw[tag + "_min"] = near
            # triangle inequality tail over changing runout phase
            sweep = gap - np.hypot(dx, dy) - np.hypot(px, py) - bc
            raw[tag + "_aligned"] = sweep
            for label, x in [("centre", gap), ("vector", near), ("aligned", sweep)]:
                bands.append(
                    [
                        g,
                        power,
                        speed,
                        label,
                        size,
                        x.min(),
                        *np.percentile(x, [1, 5, 50, 95, 99]),
                        x.max(),
                        sum(x <= 0),
                        np.mean(x <= 0),
                    ]
                )
            # pressure sensitivity assuming 25.3 MPa differential only as alternate case
            results.append(
                [
                    g,
                    power,
                    speed,
                    cold,
                    *rock,
                    max(exact),
                    max(G[3:, 2:] @ p[2:]),
                    dh,
                    med,
                    g + house(126 + g, temp) - wh,
                    house(126 + cold, temp, 25.3) - dh if speed else 0,
                ]
            )
    save(
        "gap",
        "target_mm MW_rated speed cold_mm bore_mm rim_mm band_mm left_mm middle_mm right_mm spin_torque_max_mm thermal_max_mm housing_mm centre_gap_mm if_cold_datum_mm case25p3_dh_extra_mm",
        results,
    )
    save(
        "bands",
        "target_mm MW_rated speed metric N min_mm p01 p05 p50 p95 p99 max_mm closed fraction",
        bands,
    )
    save("draws", " ".join(raw), zip(*raw.values()))


def verify(level, parts):
    # remove blades and compare 3D free annulus axial mean against plane stress
    p = parts[0]
    keep = np.ones(p.nd, bool)
    keep[p.nn : p.nn + p.shape[1]] = False
    keep[2 * p.nn + p.shape[1] // 2] = False
    x = np.zeros(p.nd)
    x[keep] = splu(p.K[keep][:, keep].tocsc()).solve(p.F[keep, 0]) * 1.15**2
    stress = (C @ (p.B @ x).reshape(6, -1))[1] / 1e6
    idx = groups(p)
    w = p.dv[idx]
    mean = (w * stress[idx]).sum(axis=1) / w.sum(axis=1)
    r = p.r[idx].mean(axis=1)
    exact = (
        rho
        * (om * 1.15) ** 2
        / 8
        * ((3 + nu) * (a * a + b * b + a * a * b * b / r**2) - (1 + 3 * nu) * r * r)
        / 1e6
    )
    # net torque in bore support from assembled reactions
    react = p.K @ p.u - p.F
    moment = -a * react[p.nn : p.nn + p.shape[1], 1].sum()
    analytical = 21e6 / (Z * om)
    # free spinning shroud analytic thin ring
    s = parts[2]
    keep = np.ones(s.nd, bool)
    keep[s.nn + s.shape[1] // 2] = False
    keep[2 * s.nn + s.shape[1] // 2] = False
    x = np.zeros(s.nd)
    x[keep] = splu(s.K[keep][:, keep].tocsc()).solve(s.F[keep, 0]) * 1.15**2
    hoop = (C @ (s.B @ x).reshape(6, -1))[1] / 1e6
    wm = s.dv / s.r
    hr = (hoop @ wm) / wm.sum()
    he = rho * (om * 1.15) ** 2 * (top * top + top * d + d * d) / 3 / 1e6
    # independent gross burst force balance on diametral cut through disc
    _, _, _, _, hs = cut(p)
    radial = (p.K @ p.u - p.F)[: p.nn, 0][-p.shape[1] :].sum()
    hd = (rho * om**2 * (b**3 - a**3) / 3 + radial / arc / W) / (b - a) / 1e6
    if exhibit:
        hd = (p.F[: p.nn, 0].sum() + radial) / (p.dv / p.r).sum() / 1e6
    # root reaction on disc equals blade outward load minus force shared by band
    return [
        level,
        np.max(abs(mean - exact)) if not exhibit else "",
        np.max(abs(mean / exact - 1)) * 100 if not exhibit else "",
        hr,
        he,
        100 * (hr / he - 1),
        moment,
        analytical,
        100 * (moment / analytical - 1),
        hs[0],
        hd,
        100 * (hs[0] / hd - 1),
    ]


def main():
    st = time.process_time()
    checks = []
    for i in range(5):
        parts, err, n = setup(i)
        v = verify(i, parts)
        assert abs(v[-1]) < 0.001 and abs(v[8]) < 0.001 and abs(v[5]) < 0.001
        statics(parts, i)
        gaps(coefficients(parts))
        checks.append([*v, n, err])
        save(
            "checks",
            "level max_hoop_abs_MPa max_hoop_pct band_MPa band_exact_MPa band_err_pct reaction_Nm target_Nm err_pct disc_MPa disc_force_MPa disc_err_pct dof max_rel_residual",
            checks,
        )
        print("static", i, time.process_time() - st, checks[-1], flush=True)
        if "--static" in sys.argv:
            continue
        rows = []
        for harmonic, power, count in [(12, 21, 14), (12, 27, 14)] + (
            [(19, 21, 28), (7, 21, 50)] if i == 2 and not exhibit else []
        ):
            rows += modes(parts, i, harmonic, power, count=count)
            save("modes" + str(i), modecols, rows)
            print("modes", i, harmonic, power, time.process_time() - st, flush=True)
        del parts


def show():
    global top, exhibit, prefix
    exhibit = True
    prefix = "show-"
    # tapered tooth width 1.30,0.92,0.25 at heights 0,0.23,2.00
    area = ((1.30 + 0.92) * 0.23 + (0.92 + 0.25) * 1.77) * 0.5 * 1e-6
    top = d + 0.002 + 3 * area / W
    main()


if __name__ == "__main__":
    if "--show" not in sys.argv:
        main()
    if "--stage" not in sys.argv:
        show()
