import os
import click
from rich.console import Console
import yaml

console = Console()

def get_content_types():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    templates_dir = os.path.join(script_dir, '..', 'schemas', 'templates')
    return [f.replace('.yaml', '') for f in os.listdir(templates_dir) if f.endswith('.yaml')]

def generate_markdown_template(schema_content, type):
    lines = [f'# Template for {type} content\n']
    lines.append('This file describes the required fields and their types for creating new content.\n')

    properties = schema_content.get('properties', {})
    required_fields = schema_content.get('required', [])

    for prop_name, prop_details in properties.items():
        is_required = prop_name in required_fields
        prop_type = prop_details.get('type', 'any')
        lines.append(f'## `{prop_name}`')
        lines.append(f'- **Type**: `{prop_type}`')
        lines.append(f'- **Required**: {"Yes" if is_required else "No"}')
        if 'items' in prop_details:
            items = prop_details['items']
            item_type = items.get('type', 'any')
            lines.append(f'- **Items (for arrays)**: `{item_type}`')
            if 'properties' in items:
                lines.append('  - **Object Properties**:')
                for sub_prop_name, sub_prop_details in items['properties'].items():
                    sub_is_required = sub_prop_name in items.get('required', [])
                    sub_prop_type = sub_prop_details.get('type', 'any')
                    lines.append(f'    - `{sub_prop_name}`: type `{sub_prop_type}`, required: {"Yes" if sub_is_required else "No"}')

    return "\n".join(lines)


@click.command()
@click.option('--type', type=click.Choice(get_content_types()), required=True,
              help='Type of content to generate a template for.')
def generate(type):
    """Generates a markdown template for a content type."""
    console.print(f"[bold blue]Generating template for {type}...[/bold blue]")

    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.join(script_dir, '..', '..')
    schema_path = os.path.join(project_root, 'cli', 'schemas', 'templates', f'{type}.yaml')
    output_dir = os.path.join(project_root, 'content', type)
    output_path = os.path.join(output_dir, '_template.md')

    if not os.path.exists(schema_path):
        console.print(f"[bold red]Error:[/bold red] Schema not found at {schema_path}")
        return

    os.makedirs(output_dir, exist_ok=True)

    with open(schema_path, 'r') as f:
        schema_content = yaml.safe_load(f)

    markdown_content = generate_markdown_template(schema_content, type)

    with open(output_path, 'w') as f:
        f.write(markdown_content)

    console.print(f"[bold green]Successfully generated template at {output_path}[/bold green]")

if __name__ == '__main__':
    generate()
