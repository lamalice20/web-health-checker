from flask import Flask, render_template, redirect, url_for, abort, request, session, send_file
from web_health import check_website, check_ssl, check_dns, check_redirects, save_to_csv
import csv
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'web_health_checker_secret_key'
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Créer le dossier static/csv s'il n'existe pas
os.makedirs('static/csv', exist_ok=True)

@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")

@app.route("/scan", methods=["GET", "POST"])
def scan():
    if request.method == "GET":
        return render_template("scanner.html")
    
    if request.method == "POST":
        urls = []
        scan_type = request.form.get('scan_type')
        csv_file = request.files.get('csv_file')
        report_file = request.files.get('report_file')
        single_url = request.form.get('url')
        
        print(f"Type de scan: {scan_type}")
        print(f"URL unique: {single_url}")
        print(f"Fichier CSV: {csv_file}")
        print(f"Fichier rapport: {report_file}")
        
        if scan_type == 'report' and report_file and report_file.filename:
            # Parse existing CSV report
            report_path = os.path.join(app.config['UPLOAD_FOLDER'], report_file.filename)
            report_file.save(report_path)
            results = []
            with open(report_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    results.append(row)
            
            # Store as scan
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            csv_filename = f"uploaded_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            csv_path = os.path.join('static', 'csv', csv_filename)
            
            # Copy the uploaded file
            import shutil
            shutil.copy(report_path, csv_path)
            
            if 'scans' not in session:
                session['scans'] = []
            session['scans'].insert(0, {  # Insert au début pour afficher le plus récent en premier
                'timestamp': timestamp,
                'results': results,
                'csv_filename': csv_filename,
                'url_count': len(results)
            })
            session.modified = True
            print(f"Rapport téléchargé: {len(results)} résultats")
            return redirect(url_for('analyse'))
            
        elif scan_type == 'bulk' and csv_file and csv_file.filename:
            # Parse CSV for URLs
            csv_path = os.path.join(app.config['UPLOAD_FOLDER'], csv_file.filename)
            csv_file.save(csv_path)
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                for row in reader:
                    if row and row[0].startswith(('http://', 'https://')):
                        urls.append(row[0].strip())
            print(f"CSV chargé: {len(urls)} URLs")
            
        elif scan_type == 'single' and single_url:
            urls = [single_url.strip()]
            print(f"URL unique: {single_url}")
        
        if urls:
            results = []
            total = len(urls)
            for i, url in enumerate(urls, 1):
                print(f"Scanning {i}/{total}: {url}")
                try:
                    result = check_website(url)
                    ssl_info = check_ssl(url)
                    dns_info = check_dns(url)
                    redirect_info = check_redirects(url)
                    full_result = {**result, **ssl_info, **dns_info, **redirect_info}
                    results.append(full_result)
                    print(f"  ✓ Scan terminé pour {url}")
                except Exception as e:
                    print(f"  ✗ Erreur pour {url}: {e}")
                    results.append({
                        'url': url,
                        'status': '❌ SCAN ERROR',
                        'error': str(e)
                    })
            
            # Save to CSV
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            csv_filename = f"scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            csv_path = os.path.join('static', 'csv', csv_filename)
            
            if save_to_csv(results, csv_path):
                print(f"CSV sauvegardé: {csv_filename}")
            else:
                print("Erreur lors de la sauvegarde CSV")
            
            # Store in session (ajouter au début)
            if 'scans' not in session:
                session['scans'] = []
            session['scans'].insert(0, {  # Insert au début
                'timestamp': timestamp,
                'results': results,
                'csv_filename': csv_filename,
                'url_count': len(urls)
            })
            session.modified = True
            
            print(f"Scan terminé. {len(results)} résultats.")
            return redirect(url_for('analyse'))
        else:
            print("Aucune URL à scanner")
            return redirect(url_for('scan'))
    
    return redirect(url_for('scan'))

@app.route("/analyse", methods=["GET"])
def analyse():
    scans = session.get('scans', [])
    print(f"Analyses chargées: {len(scans)} scans")
    return render_template("analyse.html", scans=scans)

@app.route("/download/<filename>", methods=["GET"])
def download_file(filename):
    csv_path = os.path.join('static', 'csv', filename)
    if os.path.exists(csv_path):
        return send_file(csv_path, as_attachment=True)
    abort(404)

@app.route("/archive/<int:scan_index>", methods=["POST"])
def archive_scan(scan_index):
    scans = session.get('scans', [])
    if 0 <= scan_index < len(scans):
        scan = scans.pop(scan_index)
        if 'archives' not in session:
            session['archives'] = []
        session['archives'].append(scan)
        session.modified = True
    return redirect(url_for('analyse'))

@app.route("/delete/<int:scan_index>", methods=["POST"])
def delete_scan(scan_index):
    scans = session.get('scans', [])
    if 0 <= scan_index < len(scans):
        scans.pop(scan_index)
        session.modified = True
    return redirect(url_for('analyse'))

@app.route("/archives", methods=["GET"])
def archives():
    archives = session.get('archives', [])
    return render_template("archives.html", archives=archives)

@app.route("/restore/<int:archive_index>", methods=["POST"])
def restore_archive(archive_index):
    archives = session.get('archives', [])
    if 0 <= archive_index < len(archives):
        scan = archives.pop(archive_index)
        if 'scans' not in session:
            session['scans'] = []
        session['scans'].append(scan)
        session.modified = True
    return redirect(url_for('archives'))

@app.route("/delete_archive/<int:archive_index>", methods=["POST"])
def delete_archive(archive_index):
    archives = session.get('archives', [])
    if 0 <= archive_index < len(archives):
        archives.pop(archive_index)
        session.modified = True
    return redirect(url_for('archives'))

@app.route("/dashboard", methods=["GET"])
def dashboard():
    scans = session.get('scans', [])
    current_month = datetime.now().strftime("%Y%m")
    
    # Nombre de requêtes ce mois
    monthly_scans = [s for s in scans if s['timestamp'].startswith(current_month)]
    requests_this_month = len(monthly_scans)
    
    # Stats sur les sites
    total_sites = sum(len(s['results']) for s in scans)
    online_sites = sum(1 for s in scans for r in s['results'] if 'ONLINE' in r.get('status', ''))
    offline_sites = total_sites - online_sites
    
    # Temps de réponse moyen
    response_times = [float(r.get('response_time', 0)) for s in scans for r in s['results'] if 'ONLINE' in r.get('status', '') and r.get('response_time')]
    avg_response_time = sum(response_times) / len(response_times) if response_times else 0
    
    stats = {
        'requests_this_month': requests_this_month,
        'online_sites': online_sites,
        'offline_sites': offline_sites,
        'avg_response_time': round(avg_response_time, 3)
    }
    
    return render_template("dashboard.html", stats=stats)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8080, debug=True)