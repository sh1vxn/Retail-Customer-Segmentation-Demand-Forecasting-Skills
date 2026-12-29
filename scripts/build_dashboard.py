"""Build the README dashboard (PNG) and the interactive dashboard (HTML).

All numbers are copied from the outputs of the notebook
'Retail Customer Segmentation & Demand Forecasting Skills.ipynb'
(the raw dataset is not stored in this repo; get it from Kaggle).
Run:  python scripts/build_dashboard.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "docs" / "images"

# ---- values taken from the notebook output ---------------------------------
KPIS = {"Total sales": "$1.47M", "Customers": "1,923", "Invoices": "3,992", "Forecast MAPE": "20.7%"}
# Segment names re-assigned from the cluster profiles (see README "Known issues")
SEGMENTS = [
    # name, customers, avg recency (days), avg frequency, avg spend ($)
    ("Champions / VIP", 15, 13.87, 21.40, 14344.75),
    ("Loyal high-value", 194, 16.76, 5.92, 2365.16),
    ("Recent / occasional", 1118, 27.16, 1.61, 511.50),
    ("Lost / at-risk", 596, 89.00, 1.22, 377.72),
]
COLORS = ["#7c3aed", "#2563eb", "#10b981", "#ef4444"]
FC = json.loads((ROOT / "docs" / "forecast_data.json").read_text())
N_FIT = 15  # 15 weeks of history; the last 8 rows are the forecast (periods=8 in the notebook)


def revenue(seg):
    return seg[1] * seg[4]


def build_png():
    fig = plt.figure(figsize=(16, 9.5))
    fig.suptitle("Retail Customer Segmentation & Demand Forecasting - Dashboard",
                 fontsize=17, fontweight="bold")
    gs = fig.add_gridspec(3, 4, height_ratios=[0.4, 1.2, 1.2], hspace=0.55, wspace=0.4)

    for i, (k, v) in enumerate(KPIS.items()):
        ax = fig.add_subplot(gs[0, i])
        ax.axis("off")
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, color="#eff6ff", transform=ax.transAxes))
        ax.text(0.5, 0.58, v, ha="center", va="center", fontsize=24, fontweight="bold",
                color="#1d4ed8", transform=ax.transAxes)
        ax.text(0.5, 0.17, k, ha="center", va="center", fontsize=11, color="#6b7280",
                transform=ax.transAxes)

    names = [s[0] for s in SEGMENTS]
    # customers per segment
    ax = fig.add_subplot(gs[1, 0])
    ax.barh(names, [s[1] for s in SEGMENTS], color=COLORS)
    ax.set_title("Customers per segment")
    ax.invert_yaxis()
    for y, s in enumerate(SEGMENTS):
        ax.text(s[1], y, f" {s[1]:,}", va="center", fontsize=9)
    ax.set_xlim(0, 1400)

    # revenue share
    ax = fig.add_subplot(gs[1, 1])
    rev = [revenue(s) for s in SEGMENTS]
    ax.pie(rev, labels=None, colors=COLORS, autopct="%1.0f%%", startangle=90,
           wedgeprops=dict(width=0.45), pctdistance=0.78, textprops=dict(fontsize=9, color="white"))
    ax.set_title("Revenue share by segment")

    # avg spend (log)
    ax = fig.add_subplot(gs[1, 2])
    ax.barh(names, [s[4] for s in SEGMENTS], color=COLORS)
    ax.set_xscale("log")
    ax.invert_yaxis()
    ax.set_yticklabels([])
    ax.set_title("Avg spend per customer ($, log)")
    for y, s in enumerate(SEGMENTS):
        ax.text(s[4], y, f" ${s[4]:,.0f}", va="center", fontsize=9)
    ax.set_xlim(100, 60000)

    # recency
    ax = fig.add_subplot(gs[1, 3])
    ax.barh(names, [s[2] for s in SEGMENTS], color=COLORS)
    ax.invert_yaxis()
    ax.set_yticklabels([])
    ax.set_title("Avg days since last purchase")
    for y, s in enumerate(SEGMENTS):
        ax.text(s[2], y, f" {s[2]:.0f}", va="center", fontsize=9)
    ax.set_xlim(0, 110)

    # forecast
    ax = fig.add_subplot(gs[2, :])
    x = list(range(len(FC["ds"])))
    ax.fill_between(x, FC["lower"], FC["upper"], color="#bfdbfe", alpha=0.6, label="Confidence interval")
    ax.plot(x[:N_FIT], FC["yhat"][:N_FIT], color="#1d4ed8", lw=2.5, label="Fitted (history)")
    ax.plot(x[N_FIT - 1:], FC["yhat"][N_FIT - 1:], color="#ea580c", lw=2.5, ls="--",
            label="Forecast (next 8 weeks)")
    ax.axvline(N_FIT - 0.5, color="grey", ls=":")
    ax.set_xticks(x[::2])
    ax.set_xticklabels([d[5:] for d in FC["ds"]][::2], fontsize=9)
    ax.set_title("Weekly sales forecast (Prophet) - week starting (MM-DD)")
    ax.set_ylabel("Weekly sales ($)")
    ax.legend(loc="upper right")
    fig.savefig(IMG / "dashboard.png", dpi=130, bbox_inches="tight")
    print("saved", IMG / "dashboard.png")


def build_html():
    seg = [dict(name=s[0], customers=s[1], recency=s[2], frequency=s[3], spend=s[4],
                revenue=revenue(s), color=c) for s, c in zip(SEGMENTS, COLORS)]
    gallery = [("top_products", "Top 10 products"), ("top_countries", "Top 10 countries"),
               ("top_customers", "Top 10 customers"), ("monthly_sales", "Monthly sales"),
               ("sales_by_day", "Sales by weekday"), ("elbow", "Elbow method (k-means)"),
               ("segments_scatter", "RFM scatter (original labels)"),
               ("forecast_components", "Forecast components")]
    imgs = "".join(f'<figure><img src="docs/images/{n}.png" alt="{t}"><figcaption>{t}</figcaption></figure>'
                   for n, t in gallery)
    kpis = "".join(f'<div class="kpi"><b>{v}</b><span>{k}</span></div>' for k, v in KPIS.items())
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Retail Segmentation &amp; Forecast Dashboard</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
body{{font-family:Segoe UI,Arial,sans-serif;margin:0;background:#f8fafc;color:#111827}}
header{{background:#1e3a8a;color:#fff;padding:18px 28px}} h1{{margin:0;font-size:22px}}
main{{max-width:1200px;margin:auto;padding:20px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px}}
.kpi{{background:#fff;border-radius:10px;padding:16px;box-shadow:0 1px 4px #0002;text-align:center}}
.kpi b{{display:block;font-size:28px;color:#1d4ed8}} .kpi span{{color:#6b7280}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(380px,1fr));gap:14px;margin-top:14px}}
.card{{background:#fff;border-radius:10px;padding:10px;box-shadow:0 1px 4px #0002}}
.wide{{grid-column:1/-1}} h2{{margin:26px 0 6px}}
.gallery{{display:grid;grid-template-columns:repeat(auto-fit,minmax(360px,1fr));gap:14px}}
figure{{margin:0;background:#fff;border-radius:10px;padding:10px;box-shadow:0 1px 4px #0002}}
figure img{{width:100%}} figcaption{{text-align:center;color:#6b7280;font-size:13px}}
select{{padding:6px;margin:6px}}
</style></head><body>
<header><h1>Retail Customer Segmentation &amp; Demand Forecasting</h1>
<div>UK online retailer, Dec 2010 - Mar 2011 (cleaned sample)</div></header>
<main>
<div class="kpis">{kpis}</div>
<div class="grid">
 <div class="card"><div id="cust"></div></div>
 <div class="card"><div id="rev"></div></div>
 <div class="card"><div id="spend"></div></div>
 <div class="card"><div id="rec"></div></div>
 <div class="card wide"><label>Zoom: <select id="zoom">
  <option value="all">All weeks</option><option value="hist">History only</option>
  <option value="fc">Forecast only</option></select></label><div id="fc"></div></div>
</div>
<h2>Exploratory charts (from the notebook)</h2><div class="gallery">{imgs}</div>
</main>
<script>
const seg={json.dumps(seg)}, fc={json.dumps(FC)}, nfit={N_FIT};
const names=seg.map(s=>s.name), cols=seg.map(s=>s.color);
const lay=(t)=>({{title:t,margin:{{t:40,l:130,r:20,b:40}},height:320}});
Plotly.newPlot('cust',[{{type:'bar',orientation:'h',y:names,x:seg.map(s=>s.customers),marker:{{color:cols}}}}],lay('Customers per segment'));
Plotly.newPlot('rev',[{{type:'pie',hole:.5,labels:names,values:seg.map(s=>s.revenue),marker:{{colors:cols}}}}],{{title:'Revenue share',height:320,margin:{{t:40}}}});
Plotly.newPlot('spend',[{{type:'bar',orientation:'h',y:names,x:seg.map(s=>s.spend),marker:{{color:cols}}}}],{{...lay('Avg spend per customer ($, log)'),xaxis:{{type:'log'}}}});
Plotly.newPlot('rec',[{{type:'bar',orientation:'h',y:names,x:seg.map(s=>s.recency),marker:{{color:cols}}}}],lay('Avg days since last purchase'));
function draw(mode){{
 let a=0,b=fc.ds.length; if(mode==='hist') b=nfit; if(mode==='fc') a=nfit-1;
 const ds=fc.ds.slice(a,b);
 Plotly.newPlot('fc',[
  {{x:ds,y:fc.upper.slice(a,b),mode:'lines',line:{{width:0}},showlegend:false}},
  {{x:ds,y:fc.lower.slice(a,b),mode:'lines',fill:'tonexty',fillcolor:'rgba(147,197,253,.35)',line:{{width:0}},name:'Confidence interval'}},
  {{x:fc.ds.slice(0,nfit),y:fc.yhat.slice(0,nfit),mode:'lines+markers',name:'Fitted',line:{{color:'#1d4ed8'}},visible:mode==='fc'?'legendonly':true}},
  {{x:fc.ds.slice(nfit-1),y:fc.yhat.slice(nfit-1),mode:'lines+markers',name:'Forecast',line:{{color:'#ea580c',dash:'dash'}},visible:mode==='hist'?'legendonly':true}}
 ],{{title:'Weekly sales forecast (Prophet)',hovermode:'x unified',template:'plotly_white',height:420,yaxis:{{title:'Weekly sales ($)'}}}});
}}
draw('all'); document.getElementById('zoom').onchange=e=>draw(e.target.value);
</script></body></html>"""
    (ROOT / "dashboard.html").write_text(html, encoding="utf-8")
    print("saved", ROOT / "dashboard.html")


if __name__ == "__main__":
    build_png()
    build_html()
