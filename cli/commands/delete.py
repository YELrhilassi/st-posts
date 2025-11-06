import click
import os
import yaml
from cli.utils import console
from cli.constants import CONTENT_DIR


def get_available_content_types():
    if not os.path.exists(CONTENT_DIR):
        return []
    return [d for d in os.listdir(CONTENT_DIR) if os.path.isdir(os.path.join(CONTENT_DIR, d))]


@click.command()
@click.option('--type', type=click.Choice(get_available_content_types()), required=True,
              help='Type of content to delete.')
@click.option('--slug', required=True, help='Slug of the content to delete.')
def delete(type, slug):
    """Soft-deletes a content file by marking it as deleted."""
    console.print(f"[bold yellow]Attempting to soft-delete {type} "
                  f"with slug: {slug}...[/bold yellow]")

    target_dir = os.path.join(CONTENT_DIR, type)

    file_path = os.path.join(target_dir, f"{slug}.yaml")

    if not os.path.exists(file_path):
        console.print(f"[bold red]Error:[/bold red] File not found at "
                      f"[cyan]{file_path}[/cyan]")
        return

    with open(file_path, 'r') as f:
        loaded_data = yaml.safe_load(f)

    if not isinstance(loaded_data, dict):
        console.print(f"[bold red]Error:[/bold red] Content file at [cyan]{file_path}[/cyan] is not a valid dictionary.")
        return

    data = loaded_data


    if data.get('deleted') is True:
        console.print(f"[bold yellow]Warning:[/bold yellow] {type} with slug '{slug}' "
                      f"is already marked as deleted.")
        return

    data['deleted'] = True

    with open(file_path, 'w') as f:
        yaml.dump(data, f, sort_keys=False)

    console.print(f"[bold green]Successfully soft-deleted {type} "
                  f"with slug: {slug}.[/bold green]")
    console.print(f"[green]File updated:[/green] [cyan]{file_path}[/cyan]")
