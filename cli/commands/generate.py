import os
import click
import datetime
from rich.prompt import Prompt
from cli.exceptions import DuplicateSlugError
from cli.utils import console, _get_unique_slug, _create_content_file, _prompt_for_data
from cli.id_manager import id_manager, slugify
from cli.constants import CONTENT_DIR, SCHEMAS_DIR


def get_available_schemas():
    templates_dir = os.path.join(SCHEMAS_DIR, 'templates')
    return [f.replace('.yaml', '') for f in os.listdir(templates_dir) if f.endswith('.yaml')]


@click.command()
@click.option('--type', type=click.Choice(get_available_schemas()), required=True,
              help='Type of content to generate.')
def generate(type):
    """Generates a new content file based on a schema."""
    console.print(f"[bold green]Generating new {type} content...[/bold green]")

    data = _prompt_for_data(type)

    while True:
        slug = Prompt.ask("Enter slug", default=slugify(data.get('title', '')))
        if not slug:
            console.print("[bold red]Error:[/bold red] Slug cannot be empty.")
            continue
        try:
            output_dir = os.path.join(CONTENT_DIR, type)
            _get_unique_slug(slug, type, output_dir)
            break
        except DuplicateSlugError as e:
            console.print(f"[bold red]Error:[/bold red] {e}")
            console.print("[bold yellow]Please try again with a different slug.[/bold yellow]")

    data['slug'] = slug
    data['id'] = id_manager.get_next_id(type)
    data['publishedAt'] = datetime.datetime.now().isoformat()

    output_dir = os.path.join(CONTENT_DIR, type)
    file_path = _create_content_file(data, output_dir)

    console.print(f"[bold green]Successfully generated {type} content at:[/bold green] "
                  f"[cyan]{file_path}[/cyan]")
