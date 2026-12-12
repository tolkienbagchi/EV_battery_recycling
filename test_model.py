import unittest
from model import BASE, equilibrium, optimal


class TestModel(unittest.TestCase):
    def test_reported_results(self):
        for d, phi, s, pollution, loss in [
            (2,.65,0,.73333,1.46667), (2,.85,.04844,.71961,1.46572),
            (3,.65,.02367,.72821,2.19987), (3,.85,.40138,.61961,2.13533)
        ]:
            r = optimal(d, phi, "uniform")
            for key, expected in zip(("s","pollution","loss"), (s,pollution,loss)):
                self.assertAlmostEqual(r[key], expected, places=5)
        for dist, rho in [("uniform",2/3), ("beta22",.713454)]:
            self.assertAlmostEqual(equilibrium(0,1,dist)["rho"], rho, places=5)

    def test_incidence_and_unilateral_deviations(self):
        for dist in ("uniform","beta22"):
            for phi in (.65,.85,1):
                for s in (0,.2,.5,.8):
                    r = equilibrium(s,phi,dist)
                    h = 1e-6
                    slope = 1+(equilibrium(s+h,phi,dist)["x2"]-r["x2"])/h
                    self.assertAlmostEqual(r["rho"], slope, delta=1e-5)
                    for i, v in [(1,BASE.v1),(2,BASE.v2)]:
                        profit = (v-r[f"x{i}"])*r[f"q{i}"]
                        for k in range(2001):
                            bid = v*k/2000
                            gap = bid-r["x2"] if i==1 else r["x1"]-bid
                            z = min(1,max(0,(gap-phi*s)/BASE.dp))
                            F = z if dist=="uniform" else 3*z*z-2*z**3
                            self.assertLessEqual((v-bid)*(F if i==1 else 1-F),
                                                 profit+1e-10)

    def test_policy_against_subsidy_grid(self):
        for dist in ("uniform","beta22"):
            for d in (0,1,2,3):
                best = optimal(d,1,dist)
                for k in range(951):
                    alternative = equilibrium(k/1000,1,dist,d=d)
                    self.assertLessEqual(best["loss"],alternative["loss"]+1e-10)
