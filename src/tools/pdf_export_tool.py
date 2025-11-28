from weasyprint import HTML
import os
from pathlib import Path

def generate_pdf(report, out_dir="outputs"):
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    html = "<html><body>"
    html += f"<h1>{report['topic']}</h1>"
    html += f"<h2>Executive summary</h2><p>{report['executive_summary']}</p>"
    html += f"<h2>Key points</h2><ul>"
    for f in report.get("top_bullets", []):
        html += f"<li>{f}</li>"
    html += "</ul>"
    html += f"<h2>Deep dive</h2><pre>{report['deep_dive']}</pre>"
    html += "</body></html>"
    out_path = os.path.join(out_dir, f"{report['report_id']}.pdf")
    HTML(string=html).write_pdf(out_path)
    return out_path
