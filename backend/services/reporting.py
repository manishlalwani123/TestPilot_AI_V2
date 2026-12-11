
import csv
import json

from datetime import datetime, timezone
from pathlib import Path
from jinja2 import Template


# HTML REPORT TEMPLATE
HTML = Template('''<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>TestPilot report</title>

<style>
body {
    font: 15px Arial;
    margin: 36px;
    color: #172033;
}

h1 {
    color: #5b5ce2;
}

.stats {
    display: flex;
    gap: 12px;
}

.stat {
    padding: 16px;
    background: #f1f2fa;
    border-radius: 10px;
}

table {
    border-collapse: collapse;
    width: 100%;
    margin-top: 22px;
}

td, th {
    padding: 10px;
    border-bottom: 1px solid #ddd;
    text-align: left;
    word-break: break-all;
}

.PASS {
    color: green;
}

.FAIL, .ERROR {
    color: #c33;
}
</style>
</head>

<body>

<h1>TestPilot AI — Website Test Report</h1>

<p>{{ url }} · {{ created }}</p>

<div class="stats">
    <div class="stat">Links: <b>{{ total }}</b></div>
    <div class="stat">Passed: <b>{{ passed }}</b></div>
    <div class="stat">Failed: <b>{{ failed }}</b></div>
</div>

<h2>Link results</h2>

<table>
<tr>
    <th>Status</th>
    <th>HTTP</th>
    <th>Link</th>
    <th>Details</th>
</tr>

{% for r in results %}
<tr>
    <td class="{{ r.status }}">{{ r.status }}</td>
    <td>{{ r.status_code or '' }}</td>
    <td>{{ r.url }}</td>
    <td>{{ r.details }}</td>
</tr>
{% endfor %}

</table>

<h2>Page elements</h2>

<p>Buttons: {{ buttons }} · Forms: {{ forms }}</p>
<p>Screenshot: {{ screenshot }}</p>

</body>
</html>
''')


def write_reports(run_id, result, reports_dir):

    # CREATE REPORT DIRECTORY
    reports_dir = Path(reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)

    created = datetime.now(timezone.utc).isoformat()

    link_results = result.get("link_results", [])

    # 1. CSV REPORT

    csv_path = reports_dir / f"{run_id}.csv"

    base_fields = [
        "status",
        "status_code",
        "url",
        "text",
        "details"
    ]

    # Automatically detect additional fields such as 'passed'
    extra_fields = list(dict.fromkeys(
        key
        for row in link_results
        for key in row.keys()
        if key not in base_fields
    ))

    fields = base_fields + extra_fields

    with csv_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        writer.writeheader()
        writer.writerows(link_results)

    # 2. HTML REPORT

    html_path = reports_dir / f"{run_id}.html"

    summary = result.get("summary", {})
    scan = result.get("scan", {})

    html_path.write_text(
        HTML.render(
            url=result.get("url", ""),
            created=created,
            total=summary.get("total_links", 0),
            passed=summary.get("passed", 0),
            failed=summary.get("failed", 0),
            results=link_results,
            buttons=len(scan.get("buttons", [])),
            forms=len(scan.get("forms", [])),
            screenshot=scan.get("screenshot", "")
        ),
        encoding="utf-8"
    )

    # 3. JSON REPORT

    json_path = reports_dir / f"{run_id}.json"

    json_path.write_text(
        json.dumps(result, indent=2, default=str),
        encoding="utf-8"
    )

    # RETURN GENERATED REPORT FILES

    return {
        "csv": csv_path.name,
        "html": html_path.name,
        "json": json_path.name
    }
