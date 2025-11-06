import click
import os
import yaml
from rich.panel import Panel
from cli.utils import console, _load_schema
from cli.constants import CONTENT_DIR, SCHEMAS_DIR


def get_available_schemas():
    templates_dir = os.path.join(SCHEMAS_DIR, 'templates')
    return [f.replace('.yaml', '') for f in os.listdir(templates_dir) if f.endswith('.yaml')]


@click.command()
def check():
    """Checks all content files for schema validity."""
    console.print("[bold blue]Starting schema validation...[/bold blue]")
    errors_found = False

    for schema_name in get_available_schemas():
        output_dir = os.path.join(CONTENT_DIR, schema_name)
        if not os.path.exists(output_dir):
            continue

        schema = _load_schema(schema_name)

        for filename in os.listdir(output_dir):
            if filename.endswith('.yaml'):
                file_path = os.path.join(output_dir, filename)
                with open(file_path, 'r') as f:
                    data = yaml.safe_load(f)

                try:
                    for field_name, field_props in schema.items():
                        if field_props.get('required', False) and field_name not in data:
                            raise ValueError(f"Missing required field: {field_name}")
                    console.print(f"[green]✓ {schema_name.capitalize()}:[/green] {filename}")
                except (ValueError, TypeError) as e:
                    errors_found = True
                    console.print(f"[red]✗ {schema_name.capitalize()}:[/red] {filename}")
                    console.print(Panel(str(e), title="[red]Validation Error[/red]",
                                        border_style="red"))

    if errors_found:
        console.print("[bold red]Validation finished with errors.[/bold red]")
    else:
        console.print("[bold green]All content files are valid![/bold green]")
