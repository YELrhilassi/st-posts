import click
import os
import yaml
from rich.table import Table
from cli.utils import console
from cli.constants import CONTENT_DIR


@click.command()
@click.option('--keyword', required=True,
              help='Keyword to search for in titles, descriptions, and slugs.')
def search(keyword):
    """Searches for content files by keyword."""
    console.print(f"[bold blue]Searching for content matching: '{keyword}'[/bold blue]")
    found_items = []
    keyword_lower = keyword.lower()

    if not os.path.exists(CONTENT_DIR):
        console.print("[bold red]Error:[/bold red] Content directory not found.")
        return

    for content_type in os.listdir(CONTENT_DIR):
        content_type_dir = os.path.join(CONTENT_DIR, content_type)
        if not os.path.isdir(content_type_dir):
            continue

        for filename in os.listdir(content_type_dir):
            if filename.endswith('.yaml'):
                file_path = os.path.join(content_type_dir, filename)
                with open(file_path, 'r') as f:
                    data = yaml.safe_load(f)
                
                if not isinstance(data, dict):
                    continue # Skip this file if it's not a dictionary
                if data:
                    if (keyword_lower in data.get('title', '').lower()
                            or keyword_lower in data.get('description', '').lower()
                            or keyword_lower in data.get('slug', '').lower()):
                        found_items.append({'type': content_type,
                                            'title': data.get('title', ''),
                                            'slug': data.get('slug', ''),
                                            'file': filename})

    if found_items:
        console.print("\n[bold underline]Search Results:[/bold underline]")
        search_table = Table(show_header=True, header_style="bold magenta")
        search_table.add_column("Type")
        search_table.add_column("Title")
        search_table.add_column("Slug")
        search_table.add_column("File")
        for item in found_items:
            search_table.add_row(item['type'], item['title'], item['slug'],
                                 item['file'])
        console.print(search_table)
    else:
        console.print("[bold yellow]No content found matching the keyword.[/bold yellow]")

    console.print("[bold green]Search complete.[/bold green]")
