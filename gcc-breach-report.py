#!/usr/bin/env python3
import sys, json, html

def build_html(data):
    company = html.escape(data.get("company", "unknown"))
    date = html.escape(data.get("date", ""))
    summary = data.get("summary", {})
    emails = data.get("emails", [])
    total = summary.get("total_checked", 0)
    breached = summary.get("breached_count", 0)
    clean = summary.get("clean_count", 0)

    if breached == 0:
        status, color = "No known breaches found", "#16a34a"
    elif breached <= 2:
        status, color = "Some accounts exposed", "#d97706"
    else:
        status, color = "High exposure - action needed", "#dc2626"

    rows = ""
    for e in emails:
        em = html.escape(e.get("email", ""))
        if e.get("breached") is True:
            badge = '<span class="badge bad">BREACHED</span>'
            details = []
            for b in e.get("breaches", []):
                details.append(f"<li><strong>{html.escape(str(b.get('title') or b.get('name')))}</strong> ({html.escape(str(b.get('date')))})</li>")
            detail_html = "<ul>" + "".join(details) + "</ul>"
        elif e.get("breached") is False:
            badge = '<span class="badge ok">CLEAN</span>'
            detail_html = "<p>No known breaches in the public HIBP database.</p>"
        else:
            badge = '<span class="badge warn">CHECK FAILED</span>'
            detail_html = f"<p>{html.escape(str(e.get('error')))}</p>"
        rows += f'<div class="email-card"><div class="email-head"><strong>{em}</strong> {badge}</div>{detail_html}</div>'

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>GoldCoast Cyber Breach Report - {company}</title>
<style>
body {{ font-family: Arial, sans-serif; background: #f3f4f6; color: #111827; margin: 0; padding: 24px; }}
.container {{ max-width: 900px; margin: auto; background: #fff; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.08); overflow: hidden; }}
.header {{ background: #0f172a; color: #facc15; padding: 24px 32px; }}
.header h1 {{ margin: 0; font-size: 24px; }}
.header p {{ margin: 4px 0 0; color: #e5e7eb; font-size: 14px; }}
.content {{ padding: 28px 32px; }}
.score-box {{ display: flex; align-items: center; justify-content: space-between; background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 10px; padding: 20px; margin-bottom: 24px; }}
.rating {{ font-size: 18px; font-weight: bold; color: {color}; }}
.stats {{ display: flex; gap: 24px; }}
.stat {{ text-align: center; }}
.stat .num {{ font-size: 28px; font-weight: bold; }}
.stat .lbl {{ font-size: 12px; color: #6b7280; }}
h2 {{ font-size: 18px; border-bottom: 2px solid #facc15; padding-bottom: 6px; margin-top: 28px; }}
.email-card {{ border: 1px solid #e5e7eb; border-radius: 8px; padding: 14px; margin: 12px 0; background: #fafafa; }}
.email-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }}
.badge {{ padding: 3px 9px; border-radius: 5px; font-size: 12px; font-weight: bold; color: #fff; }}
.bad {{ background: #dc2626; }}
.ok {{ background: #16a34a; }}
.warn {{ background: #d97706; }}
.footer {{ padding: 18px 32px; background: #f9fafb; font-size: 12px; color: #6b7280; border-top: 1px solid #e5e7eb; }}
</style></head><body>
<div class="container">
<div class="header"><h1>GoldCoast Cyber</h1><p>Email &amp; Breach Exposure Report - {company}</p></div>
<div class="content">
<p><strong>Company:</strong> {company} &nbsp;|&nbsp; <strong>Date:</strong> {date}</p>
<div class="score-box">
<div><div><strong>Overall Result</strong></div><div class="rating">{status}</div></div>
<div class="stats">
<div class="stat"><div class="num">{total}</div><div class="lbl">Checked</div></div>
<div class="stat"><div class="num" style="color:#dc2626">{breached}</div><div class="lbl">Breached</div></div>
<div class="stat"><div class="num" style="color:#16a34a">{clean}</div><div class="lbl">Clean</div></div>
</div></div>
<h2>Account Results</h2>
{rows if rows else "<p>No emails checked.</p>"}
<h2>Recommended Actions</h2>
<ul>
<li>Reset passwords on any breached account immediately.</li>
<li>Enable 2FA on email and admin accounts.</li>
<li>Never reuse passwords across business and personal accounts.</li>
<li>Monitor staff emails periodically for new breach exposure.</li>
</ul>
</div>
<div class="footer">Prepared by GoldCoast Cyber - Practical cybersecurity for growing businesses.<br>Check performed using public breach data (HaveIBeenPwned) with authorization.<br><strong>Contact:</strong> 0372001980 | +233249391149</div>
</div></body></html>"""

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 gcc-breach-report.py reports/company-breach-YYYYMMDD.json")
        sys.exit(1)
    path = sys.argv[1]
    with open(path) as f:
        data = json.load(f)
    out_path = path.replace(".json", ".html")
    with open(out_path, "w") as f:
        f.write(build_html(data))
    print(f"[+] HTML report saved: {out_path}")
