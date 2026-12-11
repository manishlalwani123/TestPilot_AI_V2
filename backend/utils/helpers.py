import csv, json
from datetime import datetime, timezone
from pathlib import Path
from jinja2 import Template

HTML = Template('''<!doctype html><html><head><meta charset="utf-8"><title>TestPilot report</title>
<style>body{font:15px Arial;margin:36px;color:#172033}h1{color:#5b5ce2}.stats{display:flex;gap:12px}.stat{padding:16px;background:#f1f2fa;border-radius:10px}table{border-collapse:collapse;width:100%;margin-top:22px}td,th{padding:10px;border-bottom:1px solid #ddd;text-align:left;word-break:break-all}.PASS{color:green}.FAIL,.ERROR{color:#c33}</style></head><body>
<h1>TestPilot AI — Website Test Report</h1><p>{{ url }} · {{ created }}</p><div class="stats"><div class="stat">Links: <b>{{ total }}</b></div><div class="stat">Passed: <b>{{ passed }}</b></div><div class="stat">Failed: <b>{{ failed }}</b></div></div>
<h2>Link results</h2><table><tr><th>Status</th><th>HTTP</th><th>Link</th><th>Details</th></tr>{% for r in results %}<tr><td class="{{r.status}}">{{r.status}}</td><td>{{r.status_code or ''}}</td><td>{{r.url}}</td><td>{{r.details}}</td></tr>{% endfor %}</table>
<h2>Page elements</h2><p>Buttons: {{ buttons }} · Forms: {{ forms }}</p><p>Screenshot: {{ screenshot }}</p></body></html>''')


def write_reports(run_id, result, reports_dir):
    created = datetime.now(timezone.utc).isoformat()
    csv_path = reports_dir / f"{run_id}.csv"
    fields = ["status", "status_code", "url", "text", "details"]
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(result["link_results"])
    html_path = reports_dir / f"{run_id}.html"
    html_path.write_text(HTML.render(url=result["url"], created=created,
        total=result["summary"]["total_links"], passed=result["summary"]["passed"],
        failed=result["summary"]["failed"], results=result["link_results"],
        buttons=len(result["scan"]["buttons"]), forms=len(result["scan"]["forms"]),
        screenshot=result["scan"]["screenshot"]), encoding="utf-8")
    json_path = reports_dir / f"{run_id}.json"
    json_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return {"csv": csv_path.name, "html": html_path.name, "json": json_path.name}
