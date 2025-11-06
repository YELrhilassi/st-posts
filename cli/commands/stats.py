import click
import os
import yaml
from rich.table import Table
from cli.utils import console
from cli.constants import CONTENT_DIR


@click.command()
def stats():
    """Displays statistics about the content files."""
    console.print("[bold blue]Fetching content statistics...[/bold blue]")

    if not os.path.exists(CONTENT_DIR):
        console.print("[bold red]Error:[/bold red] Content directory not found.")
        return

    for content_type in os.listdir(CONTENT_DIR):
        content_type_dir = os.path.join(CONTENT_DIR, content_type)
        if not os.path.isdir(content_type_dir):
            continue

        total_files = 0
        active_files = 0
        deleted_files = 0

        for filename in os.listdir(content_type_dir):
            if filename.endswith('.yaml'):
                total_files += 1
                file_path = os.path.join(content_type_dir, filename)
                with open(file_path, 'r') as f:
                    data = yaml.safe_load(f)
                
                if not isinstance(data, dict):
                    continue # Skip this file if it's not a dictionary

                if data:
                    if data.get('deleted', False):
                        deleted_files += 1
                    else:
                        active_files += 1

        console.print(f"\n[bold underline]{content_type.capitalize()} Statistics:[/bold underline]")
        stats_table = Table(show_header=True, header_style="bold magenta")
        stats_table.add_column("Metric")
        stats_table.add_column("Value")
        stats_table.add_row(f"Total {content_type.capitalize()}s",
                            str(total_files))
        stats_table.add_row(f"Active {content_type.capitalize()}s",
                            str(active_files))
        stats_table.add_row(f"Deleted {content_type.capitalize()}s",
                            str(deleted_files))
        console.print(stats_table)

    console.print("\n[bold green]Statistics fetching complete.[/bold green]")
