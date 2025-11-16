import os
import click
import yaml
import json
import subprocess
import tempfile
from rich.console import Console
from .generate_zod import generate_zod

console = Console()

def get_content_types():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.join(script_dir, '..', '..')
    content_dir = os.path.join(project_root, 'content')
    return [d for d in os.listdir(content_dir) if os.path.isdir(os.path.join(content_dir, d))]

def process_paragraphs(data):
    if isinstance(data, dict):
        for key, value in data.items():
            if key == 'paragraphs' and isinstance(value, list):
                new_paragraphs = []
                for item in value:
                    if isinstance(item, str) and item.startswith('#image:'):
                        new_paragraphs.append({
                            'type': 'image',
                            'src': item.split(':', 1)[1].strip()
                        })
                    else:
                        new_paragraphs.append(item)
                data[key] = new_paragraphs
            else:
                process_paragraphs(value)
    elif isinstance(data, list):
        for item in data:
            process_paragraphs(item)
    return data

@click.command()
@click.option('--type', type=click.Choice(get_content_types()), required=True,
              help='Type of content to validate.')
def validate(type):
    """Validates content files against their Zod schemas."""
    console.print(f"[bold blue]Validating {type} content...[/bold blue]")

    # Generate Zod schemas
    result = click.get_current_context().invoke(generate_zod)
    if result != 0:
        return

    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.join(script_dir, '..', '..')
    content_dir = os.path.join(project_root, 'content', type)
    
    schema_path = os.path.relpath(os.path.join(project_root, '..', f'st-portfolio/types/{type}.ts'), project_root)
    if not os.path.exists(os.path.join(project_root, schema_path)):
        console.print(f"[bold red]Error:[/bold red] Schema not found at {schema_path}")
        return

    if not os.path.exists(content_dir):
        console.print(f"[bold red]Error:[/bold red] Content directory not found at {content_dir}")
        return

    has_errors = False
    for filename in os.listdir(content_dir):
        if filename.endswith('.yaml'):
            filepath = os.path.join(content_dir, filename)
            with open(filepath, 'r') as f:
                try:
                    data = yaml.safe_load(f)
                    processed_data = process_paragraphs(data)
                    # Debug print
                    console.print(f"Processed data for {filepath}: {processed_data}")

                    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json', dir=project_root) as tmp:
                        json.dump(processed_data, tmp)
                        tmp_path = os.path.relpath(tmp.name, project_root)
                    
                    validator_path = 'cli/zod_validator.ts'
                    ts_node_path = os.path.join(project_root, 'node_modules', '.bin', 'ts-node')

                    # Running tsx with the validator script
                    result = subprocess.run(
                        ['tsx', validator_path, schema_path, tmp_path],
                        capture_output=True,
                        text=True,
                        cwd=project_root
                    )

                    os.remove(os.path.join(project_root, tmp_path))

                    if result.returncode != 0:
                        has_errors = True
                        console.print(f"[bold red]Validation failed for {filepath}:[/bold red]")
                        try:
                            errors = json.loads(result.stdout)
                            for error in errors.get('issues', []):
                                path = ".".join(map(str, error.get('path', [])))
                                console.print(f"  - [yellow]Path:[/yellow] {path}")
                                console.print(f"    [yellow]Message:[/yellow] {error.get('message')}")
                        except json.JSONDecodeError:
                            console.print(result.stderr)
                    else:
                        console.print(f"[green]Validation successful for {filepath}[/green]")

                except yaml.YAMLError as e:
                    has_errors = True
                    console.print(f"[bold red]Error parsing YAML file {filepath}:[/bold red] {e}")

    if not has_errors:
        console.print("[bold green]All content is valid![/bold green]")

if __name__ == '__main__':
    validate()