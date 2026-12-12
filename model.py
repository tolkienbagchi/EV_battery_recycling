"""Section 4. Deterministic two-channel equilibrium and policy calculations."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Market:
    v1: float = 2.0
    v2: float = 1.6
    p1: float = 1.0
    p2: float = 0.4

    @property
    def dp(self):
        return self.p1 - self.p2

    @property
    def dv(self):
        return self.v1 - self.v2


BASE = Market()


def terms(z, dist):
    """Return F, f, f' and H from Eqs. 7 and 15."""
    if dist == "uniform":
        return z, 1, 0, 3*z - 1
    if dist != "beta22":
        raise ValueError(dist)
    F = z*z*(3 - 2*z)
    f = 6*z*(1-z)
    return F, f, 6-12*z, z + (2*F-1)/f


def bisect_root(fn, lo=0., hi=1.):
    """Increasing function with a bracketed root. Avoid endpoint densities."""
    for _ in range(55):
        mid = (lo+hi)/2
        if mid == lo or mid == hi:
            break
        if fn(mid) < 0:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def equilibrium(s, phi, dist, m=BASE, d=0.):
    if not (0 < phi <= 1 and s >= 0 and m.dp > 0 and d >= 0):
        raise ValueError("Outside model domain")
    target = (m.dv-phi*s)/m.dp
    z = (1+target)/3 if dist == "uniform" else bisect_root(
        lambda t: terms(t, dist)[3]-target)
    if not -1e-12 <= z <= 1+1e-12:
        raise ValueError("Outside the interior branch")
    z = max(0., min(z, 1.))
    F, f, fp, H = terms(z, dist)
    x1 = m.v1-m.dp*F/f
    x2 = m.v2-m.dp*(1-F)/f
    if min(x1, x2) < -1e-10 or abs(H-target) > 1e-9:
        raise ValueError("Infeasible solution")
    # Eqs. 22–26. The informal channel receives undetected claims.
    Rp = 1-F*fp/f**2
    Mp = -1-(1-F)*fp/f**2
    rho = 1 + phi*Mp/(1+Rp-Mp)
    pollution = m.p2+m.dp*F
    leakage = s*(1-phi)*F
    spending = s*(1-F)+leakage
    return dict(dist=dist, phi=phi, d=d, dp=m.dp, dv=m.dv, s=s, z=z,
                q1=F, q2=1-F, x1=x1, x2=x2, rho=rho, pollution=pollution,
                leakage=leakage, spending=spending, loss=d*pollution+spending)


def optimal(d, phi, dist, m=BASE):
    """Minimize Eq. 26 on the feasible branch for the manuscript grids."""
    base = equilibrium(0, phi, dist, m, d)
    if dist == "uniform":
        if min(m.v1, m.v2) < m.dp:
            raise ValueError("Uniform price condition violated")
        stationary = (phi*(m.dv+m.dp*(d+1))-3*m.dp)/(2*phi**2)
        s = min((m.dv+m.dp)/phi, max(0., stationary))
    else:
        # As s rises, z falls. Stop at x2=0. Eq. 29 maps z back to s.
        def price2(t):
            F, f, _, _ = terms(t, dist)
            return m.v2-m.dp*(1-F)/f

        def subsidy(t):
            return max(0., (m.dv-m.dp*terms(t, dist)[3])/phi)

        def loss(t):
            F = terms(t, dist)[0]
            return d*(m.p2+m.dp*F) + subsidy(t)*(1-phi*F)

        low, high = bisect_root(price2), base["z"]
        step = (high-low)/1500
        grid = [low+i*step for i in range(1501)]
        j = min(range(len(grid)), key=lambda i: loss(grid[i]))
        a, b = grid[max(0, j-1)], grid[min(1500, j+1)]
        for _ in range(60):
            u, v = (2*a+b)/3, (a+2*b)/3
            if loss(u) <= loss(v):
                b = v
            else:
                a = u
        best = min([high, low, grid[j], (a+b)/2], key=loss)
        s = 0. if best == high else subsidy(best)
    return equilibrium(s, phi, dist, m, d)
