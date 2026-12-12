"""Generate all Section 6.3 data and vector figures with Python alone."""
import csv
from pathlib import Path
from model import Market, equilibrium, optimal
from plots import lines, heatmap

OUT = Path(__file__).resolve().parent / "results"
DISTS = ("uniform", "beta22")


def save(name, rows):
    with (OUT / (name+".csv")).open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def main():
    OUT.mkdir(exist_ok=True)
    cases = [optimal(d, phi, "uniform") for d in (2, 3) for phi in (.65, .85)]
    save("policy", cases)
    save("verification_value", [
        dict(d=a["d"], threshold=1.8/(.4+.6*(a["d"]+1)),
             gross_gain=a["loss"]-b["loss"])
        for a, b in zip(cases[::2], cases[1::2])])
    verification = [[optimal(d, i/1000, "uniform") for i in range(500,1001)]
                    for d in (2, 3)]
    save("figure7", sum(verification, []))
    lines(OUT/"figure7.svg", "Verification probability φ", [
        (title, "phi", [(f"d = {d}", rows, key)
                        for d, rows in zip((2,3), verification)], limits)
        for title, key, limits in [("Optimal subsidy", "s", (0,.55)),
                                   ("Pollution at optimum", "pollution", (.5,.8))]])
    pricing = [[equilibrium(i/1000, 1, dist) for i in range(951)] for dist in DISTS]
    save("figures8_9", sum(pricing, []))
    for n, keys, label, limits in [(8, ("q1","q2"), "Market share", (0,1)),
                                   (9, ("x1","x2"), "Purchase price", (.8,2.1))]:
        lines(OUT/f"figure{n}.svg", "Subsidy s", [
            (label+" · "+title, "s", [("Informal", rows, keys[0]),
             ("Certified", rows, keys[1])], limits)
            for title, rows in zip(("Uniform", "Beta(2,2)"), pricing)])
    for n, key, label in [(10,"dp","Pollution gap Δp"), (11,"dv","Value advantage Δv")]:
        rows = []
        for dist in DISTS:
            for j in range(31):
                m = Market(p1=.7+.02*j) if n == 10 else Market(v1=1.6+.8*j/30)
                for i in range(41):
                    r = optimal(3*i/40, 1, dist, m)
                    assert 0 < r["z"] < 1 and min(r["x1"],r["x2"]) > 0
                    rows.append(r)
        save(f"figure{n}", rows)
        heatmap(OUT/f"figure{n}.svg", rows, key, label)
    print("Wrote results to", OUT)


if __name__ == "__main__":
    main()
