import os
import yaml
from rich.console import Console
import click

console = Console()

def yaml_to_zod_type(prop_details, is_optional, prop_name=None):
    """Converts YAML property details to a Zod type string."""
    if prop_name == 'paragraphs':
        return 'z.array(z.union([z.string(), z.object({ type: z.literal(\'image\'), src: z.string().min(1) })]))'

    yaml_type = prop_details.get("type")
    zod_type = "z.any()"

    if yaml_type == "string":
        zod_type = "z.string()"
    elif yaml_type == "number":
        zod_type = "z.number()"
    elif yaml_type == "boolean":
        zod_type = "z.boolean()"
    elif yaml_type == "array":
        items = prop_details.get("items", {})
        item_type = yaml_to_zod_type(items, False)
        zod_type = f"z.array({item_type})"
    elif yaml_type == "object":
        properties = prop_details.get("properties", {})
        required_fields = prop_details.get("required", [])
        shape_parts = []
        for p_name, details in properties.items():
            prop_is_optional = p_name not in required_fields
            shape_parts.append(f"        '{p_name}': {yaml_to_zod_type(details, prop_is_optional, p_name)}")
        
        shape = "{{\n{}\n    }}".format(",\n".join(shape_parts))
        zod_type = f"z.object({shape})"

    if is_optional:
        zod_type += ".optional()"
    
    return zod_type

def generate_zod_schema(schema_name, schema_content):
    """Generates a Zod schema string from parsed YAML content."""
    schema_name_capitalized = schema_name.capitalize()
    zod_schema_lines = ["import { z } from 'zod';\n"]
    
    if schema_content.get('type') == 'object':
        properties = schema_content.get("properties", {})
        required_fields = schema_content.get("required", [])
        
        zod_schema_lines.append(f"export const {schema_name_capitalized}Schema = z.object({{ ")

        for prop_name, prop_details in properties.items():
            is_optional = prop_name not in required_fields
            zod_type = yaml_to_zod_type(prop_details, is_optional, prop_name)
            zod_schema_lines.append(f"    {prop_name}: {zod_type},")

        zod_schema_lines.append(" });\n")
        zod_schema_lines.append(f"export type {schema_name_capitalized} = z.infer<typeof {schema_name_capitalized}Schema>;")
    else:
        zod_schema_lines.append(f"// Unsupported schema type for: {schema_name}")

    return "\n".join(zod_schema_lines)

@click.command()
@click.option(
    "--yaml-dir",
    default="cli/schemas/templates",
    help="Directory containing YAML schema files.",
)
@click.option(
    "--output-dir",
    default="../st-portfolio/types",
    help="Directory to write generated Zod TypeScript files.",
)
def generate_zod(yaml_dir, output_dir):
    """
    Reads YAML schema files, generates Zod schemas, and writes them to TypeScript files.
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.join(script_dir, '..', '..')
    
    absolute_yaml_dir = os.path.join(project_root, yaml_dir)
    absolute_output_dir = os.path.join(project_root, output_dir)

    console.print(f"[bold blue]Generating Zod schemas from {absolute_yaml_dir} to {absolute_output_dir}...[/bold blue]")

    os.makedirs(absolute_output_dir, exist_ok=True)

    for filename in os.listdir(absolute_yaml_dir):
        if filename.endswith(".yaml"):
            schema_name = os.path.splitext(filename)[0]
            yaml_filepath = os.path.join(absolute_yaml_dir, filename)
            output_filepath = os.path.join(absolute_output_dir, f"{schema_name}.ts")

            with open(yaml_filepath, "r") as f:
                yaml_content = yaml.safe_load(f)

            if yaml_content:
                zod_schema_content = generate_zod_schema(schema_name, yaml_content)
                with open(output_filepath, "w") as f:
                    f.write(zod_schema_content)
                console.print(f"[green]Generated {output_filepath}[/green]")
            else:
                console.print(f"[yellow]Skipping empty YAML file: {filename}[/yellow]")

    console.print("[bold green]Zod schema generation complete![/bold green]")
    return 0

if __name__ == "__main__":
    generate_zod()
