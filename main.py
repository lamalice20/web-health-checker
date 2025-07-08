from web_health import check_website, check_multiple, save_to_csv, check_ssl, check_redirects, check_dns
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import track
from rich import box
import argparse
import sys
from datetime import datetime

console = Console()

def display_banner():
    banner = """
    ██╗    ██╗███████╗██████╗  ██████╗ ██████╗ ██╗  ██╗
    ██║    ██║██╔════╝██╔══██╗██╔════╝██╔═══██╗██║  ██║
    ██║ █╗ ██║█████╗  ██████╔╝██║     ██║   ██║███████║
    ██║███╗██║██╔══╝  ██╔══██╗██║     ██║   ██║██╔══██║
    ╚███╔███╔╝███████╗██████╔╝╚██████╗╚██████╔╝██║  ██║
     ╚══╝╚══╝ ╚══════╝╚═════╝  ╚═════╝ ╚═════╝ ╚═╝  ╚═╝
    """
    console.print(Panel.fit(banner, style="bold blue"))
    console.print(f"[dim]Web Health Checker Pro - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]\n")

def analyze_results(urls, full_scan=False):
    """Effectue les vérifications avec gestion séparée des résultats"""
    console.print("\n[bold]🔍 Analyse en cours...[/bold]")
    results = []
    
    for url in track(urls, description="Vérification..."):
        # Vérification de base
        result = check_website(url)
        
        # Vérifications supplémentaires seulement si --full
        if full_scan:
            if 'ONLINE' in result['status']:
                result.update(check_ssl(url))
                result.update(check_dns(url))
            
            # Toujours vérifier les redirections
            redirect_info = check_redirects(url)
            result.update(redirect_info)
            
            if redirect_info.get('redirects', False):
                result['final_url'] = redirect_info['redirect_url']
        
        results.append(result)
    
    return results

def display_full_report(results):
    """Affiche un rapport complet avec mise en forme riche"""
    table = Table(
        title="[bold]Résultats de vérification[/bold]",
        box=box.ROUNDED,
        header_style="bold magenta",
        show_lines=True
    )
    
    # Colonnes de base
    table.add_column("URL", style="cyan", no_wrap=True)
    table.add_column("Statut", justify="center", style="bold")
    table.add_column("Temps", justify="right")
    table.add_column("Code", justify="center")
    
    # Colonnes optionnelles pour le scan complet
    if any('ssl_status' in r for r in results):
        table.add_column("SSL", justify="center")
        table.add_column("DNS", justify="center")
        table.add_column("Redir", justify="center")
    
    # Remplissage du tableau
    online_count = 0
    total_time = 0
    
    for result in results:
        is_online = 'ONLINE' in result['status']
        online_count += 1 if is_online else 0
        response_time = result.get('response_time', 0)
        total_time += response_time if response_time else 0
        
        # Conversion de toutes les valeurs en str pour Rich
        row = [
            str(result['url']),
            "[green]✅ ONLINE[/green]" if is_online else f"[red]{result['status']}[/red]",
            f"{response_time:.3f}s" if response_time else "N/A",
            str(result.get('status_code', 'N/A'))
        ]
        
        if 'ssl_status' in result:
            row.extend([
                "[green]✅[/green]" if result.get('ssl_valid') else "[red]❌[/red]",
                "[green]✅[/green]" if 'RESOLVED' in result.get('dns_status', '') else "[red]❌[/red]",
                str(result.get('redirect_code', '')) if result.get('redirects') else "-"
            ])
        
        table.add_row(*row)
    
    console.print(table)
    
    # Affichage des stats
    stats = Panel.fit(
        f"""📊 [bold]Statistiques[/bold]
• Sites vérifiés : {len(results)}
• Disponibilité : [green]{online_count} en ligne[/green] / [red]{len(results)-online_count} hors ligne[/red]
• Temps moyen : [yellow]{total_time/max(1, online_count):.3f}s[/yellow]""",
        border_style="blue"
    )
    console.print(stats)

def export_results(results):
    """Gère l'export avec nom de fichier daté"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"web_status_{timestamp}.csv"
    
    if save_to_csv(results, filename):
        console.print(f"\n💾 [green]Export réussi :[/green] [underline]{filename}[/underline]")
    else:
        console.print("\n❌ [red]Échec de l'export CSV[/red]")

def main():
    display_banner()
    
    parser = argparse.ArgumentParser(description="Web Health Checker Pro")
    parser.add_argument('urls', nargs='*', help="URLs à vérifier")
    parser.add_argument('--file', help="Fichier contenant des URLs")
    parser.add_argument('--full', action='store_true', help="Scan complet (SSL+DNS+Redirections)")
    args = parser.parse_args()
    
    # Récupération des URLs
    urls = args.urls
    
    if args.file:
        try:
            with open(args.file, 'r') as f:
                urls.extend([line.strip() for line in f if line.strip()])
        except Exception as e:
            console.print(f"[red]Erreur lecture fichier : {str(e)}[/red]")
            sys.exit(1)
    
    if not urls:
        console.print("[yellow]Aucune URL fournie, utilisation des sites par défaut...[/yellow]")
        urls = [
            "https://google.com",
            "https://github.com",
            "https://example.com"
        ]
    
    # Analyse et affichage
    results = analyze_results(urls, args.full)
    display_full_report(results)
    export_results(results)

if __name__ == "__main__":
    main()