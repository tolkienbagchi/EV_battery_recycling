"""Small SVG renderer for the two-panel manuscript figures."""
from html import escape

COLORS = ("#18559a", "#bf470b")


def chart():
    return ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="445" viewBox="0 0 1100 445">',
            '<rect width="100%" height="100%" fill="white"/>',
            '<g font-family="Arial, sans-serif" fill="#192f43">']


def text(g, x, y, value, size=15, anchor="middle"):
    g.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}">{escape(str(value))}</text>')


def axes(g, panel, title, xlabel, xr, yr):
    left = 78+540*panel
    text(g, left+205, 32, title, 19)
    for i in range(5):
        x, y = left+100*i, 360-65*i
        text(g, x, 385, f"{xr[0]+(xr[1]-xr[0])*i/4:.4g}")
        text(g, left-9, y+5, f"{yr[0]+(yr[1]-yr[0])*i/4:.4g}", anchor="end")
        g.append(f'<path d="M{left} {y}h400 M{x} 100v260" stroke="#dae2ea"/>')
    text(g, left+200, 421, xlabel, 16)
    return left


def finish(g, path):
    path.write_text("\n".join(g+["</g></svg>"]), encoding="utf8")


def lines(path, xlabel, panels):
    g = chart()
    for i, (title, key, series, yr) in enumerate(panels):
        data = series[0][1]
        xr = data[0][key], data[-1][key]
        left = axes(g, i, title, xlabel, xr, yr)
        for j, (label, rows, value) in enumerate(series):
            x = left+48+180*j
            dash = 'stroke-dasharray="8 4"' if j else ''
            style = f'stroke="{COLORS[j]}" stroke-width="3" fill="none" {dash}'
            g.append(f'<path d="M{x} 67h36" {style}/>')
            text(g, x+45, 72, label, anchor="start")
            points = []
            for r in rows:
                px = left+400*(r[key]-xr[0])/(xr[1]-xr[0])
                py = 360-260*(r[value]-yr[0])/(yr[1]-yr[0])
                assert 100-1e-8 <= py <= 360+1e-8
                points.append(f"{px:.3f},{py:.3f}")
            g.append(f'<polyline points="{" ".join(points)}" {style}/>')
    finish(g, path)


def heatmap(path, rows, key, label):
    g = chart()
    maximum = max(r["s"] for r in rows)

    def color(t):
        return "#" + "".join(f"{round(a+(b-a)*t):02x}"
                             for a,b in zip((239,246,251), (18,74,130)))

    for i, title in enumerate(("Uniform","Beta(2,2)")):
        left = axes(g, i, "Optimal subsidy · "+title, "Pollution damage d",
                    (0,3), (rows[0][key], rows[-1][key]))
        text(g, left, 75, label, anchor="start")
        for k in range(100):
            g.append(f'<rect x="{left+192+1.55*k}" y="60" width="1.7" height="16" fill="{color(k/99)}"/>')
        text(g, left+182, 74, 0)
        text(g, left+375, 74, f"{maximum:.3f}")
        g.append('<g shape-rendering="crispEdges">')
        for k, r in enumerate(rows[i*1271:(i+1)*1271]):
            j, h = divmod(k, 41)
            x, y = left+400*h/41, 100+260*(30-j)/31
            g.append(f'<rect x="{x}" y="{y}" width="{400/41}" height="{260/31}" fill="{color(r["s"]/maximum)}"/>')
        g.append('</g>')
    finish(g, path)
