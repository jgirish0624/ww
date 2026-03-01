from flask import Flask, request, redirect
import csv
import os
from datetime import datetime

app = Flask(__name__)

DATA_FILE = 'submissions.csv'


def ensure_file():
    # create file with basic header if it doesn't yet exist
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['timestamp_utc', 'ip'])


@app.route('/', methods=['GET'])
def index():
    # serve the static HTML page
    return open('index.html', encoding='utf-8').read()


@app.route('/submit', methods=['POST'])
def submit():
    # handle JSON submissions from fetch
    data = request.get_json(silent=True)
    if not data:
        # fallback to form data if necessary
        data = request.form.to_dict(flat=True)
    
    # Flatten nested dictionaries if any (like data['vision']['goal'])
    def flatten(d, parent_key='', sep='_'):
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if isinstance(v, dict):
                items.extend(flatten(v, new_key, sep=sep).items())
            else:
                items.append((new_key, v))
        return dict(items)

    flat_data = flatten(data)
    ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    flat_data['timestamp_utc'] = datetime.utcnow().isoformat()
    flat_data['ip'] = ip

    # read existing headers
    existing = []
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            existing = reader.fieldnames or []
            rows = list(reader)
    else:
        rows = []

    # update fieldnames
    new_fields = ['timestamp_utc', 'ip']
    for k in flat_data.keys():
        if k not in new_fields:
            new_fields.append(k)
    
    # Ensure all existing fields are captured in new_fields to avoid data loss
    for f in existing:
        if f not in new_fields:
            new_fields.append(f)

    # if header changed (new keys added) rewrite entire file
    if set(new_fields) != set(existing):
        with open(DATA_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=new_fields)
            writer.writeheader()
            for r in rows:
                writer.writerow(r)
            writer.writerow(flat_data)
    else:
        # just append
        with open(DATA_FILE, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=existing)
            writer.writerow(flat_data)

    return {"status": "success"}, 200


@app.route('/admin', methods=['GET'])
def admin():
    # Simple password protection
    pw = request.args.get('pw')
    if pw != 'girish':
        return '''
        <body style="background:#0f172a; color:#f1f5f9; font-family:sans-serif; display:flex; align-items:center; justify-content:center; height:100vh;">
            <div style="text-align:center; padding:40px; border:1px solid rgba(255,255,255,0.1); border-radius:20px; background:rgba(30,41,59,0.5); backdrop-filter:blur(10px);">
                <h1 style="color:#f472b6;">🔒 Access Restricted</h1>
                <p>Authorized Admin Credentials Required.</p>
            </div>
        </body>
        ''', 403

    rows = []
    fieldnames = []
    try:
        with open(DATA_FILE, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames or []
            for r in reader:
                rows.append(r)
    except FileNotFoundError:
        pass

    # Premium Dashboard HTML
    header_cells = ''.join(f'<th>{fn.replace("_", " ").title()}</th>' for fn in fieldnames)
    
    rows_html = ""
    for r in rows:
        cells = "".join(f'<td>{r.get(fn,"")}</td>' for fn in fieldnames)
        rows_html += f"<tr>{cells}</tr>"

    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Command Center | Reset Journey</title>
        <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap" rel="stylesheet">
        <style>
            :root {{
                --accent: #4f46e5;
                --bg: #0f172a;
                --card: rgba(30, 41, 59, 0.7);
                --text: #f1f5f9;
                --muted: #94a3b8;
            }}
            body {{
                background: var(--bg);
                color: var(--text);
                font-family: 'Outfit', sans-serif;
                margin: 0;
                padding: 40px;
                background-image: radial-gradient(circle at 15% 50%, rgba(79, 70, 229, 0.1), transparent 50%);
            }}
            .container {{
                max-width: 1200px;
                margin: 0 auto;
            }}
            .header {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 30px;
            }}
            h1 {{
                font-size: 32px;
                font-weight: 700;
                background: linear-gradient(135deg, #4f46e5, #f472b6);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                margin: 0;
            }}
            .stats {{
                font-size: 14px;
                background: var(--card);
                padding: 8px 16px;
                border-radius: 20px;
                border: 1px solid rgba(255,255,255,0.1);
            }}
            .table-container {{
                background: var(--card);
                border-radius: 24px;
                border: 1px solid rgba(255,255,255,0.1);
                overflow: hidden;
                backdrop-filter: blur(20px);
                box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                text-align: left;
            }}
            th {{
                padding: 18px 20px;
                background: rgba(255,255,255,0.05);
                color: var(--muted);
                font-weight: 600;
                font-size: 12px;
                text-transform: uppercase;
                letter-spacing: 1px;
                border-bottom: 1px solid rgba(255,255,255,0.1);
            }}
            td {{
                padding: 16px 20px;
                font-size: 14px;
                border-bottom: 1px solid rgba(255,255,255,0.05);
            }}
            tr:hover {{
                background: rgba(255,255,255,0.02);
            }}
            tr:last-child td {{
                border-bottom: none;
            }}
            .empty {{
                padding: 60px;
                text-align: center;
                color: var(--muted);
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🛡️ COMMAND CENTER</h1>
                <div class="stats">{len(rows)} Total Submissions</div>
            </div>
            <div class="table-container">
                { "<table><thead><tr>" + header_cells + "</tr></thead><tbody>" + rows_html + "</tbody></table>" if rows else '<div class="empty">No journey logs detected yet. The world is waiting...</div>' }
            </div>
        </div>
    </body>
    </html>
    '''



if __name__ == '__main__':
    ensure_file()
    app.run(host='0.0.0.0', port=5000, debug=True)
