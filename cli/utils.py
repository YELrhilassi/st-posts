import os
import datetime
import yaml
from rich.console import Console
from rich.prompt import Prompt
from cli.exceptions import DuplicateSlugError
from cli.constants import CONTENT_DIR, SCHEMAS_DIR

console = Console()


def _load_schema(schema_name: str) -> dict:
    schema_path = os.path.join(SCHEMAS_DIR, "templates", f"{schema_name}.yaml")
    if not os.path.exists(schema_path):
        raise FileNotFoundError(f"Schema '{schema_name}' not found at {schema_path}")
    with open(schema_path, "r") as f:
        loaded_schema = yaml.safe_load(f)
    
    if not isinstance(loaded_schema, dict):
        raise TypeError(f"Schema file '{schema_name}.yaml' is not a valid dictionary.")
    
    return loaded_schema


def _prompt_for_date(prompt: str, required: bool, default: str | None) -> str | None:
    if default is None:
        default = datetime.date.today().strftime("%Y-%m-%d")

    while True:
        value = Prompt.ask(prompt, default=default)
        if (value is not None and value != "") or not required:
            if value:
                try:
                    datetime.datetime.strptime(value, "%Y-%m-%d")
                    return value
                except ValueError:
                    console.print(
                        "[bold red]Invalid date format.[/bold red] Please use YYYY-MM-DD."
                    )
            elif not required:
                return value
        console.print("[bold red]This field is required.[/bold red]")


def _prompt_for_image(prompt: str, required: bool, default: str | None) -> str | None:
    images_dir = os.path.join(os.path.dirname(CONTENT_DIR), "images")
    if not os.path.exists(images_dir):
        console.print(
            "[bold yellow]Warning:[/bold yellow] 'images' directory not found."
        )
        return Prompt.ask(prompt, default=default)

    images = [
        f for f in os.listdir(images_dir) if os.path.isfile(os.path.join(images_dir, f))
    ]
    if not images:
        console.print(
            "[bold yellow]Warning:[/bold yellow] No images found in 'images' directory."
        )
        return Prompt.ask(prompt, default=default)

    console.print(prompt)
    for i, image_name in enumerate(images):
        console.print(f"  [cyan]{i + 1}[/cyan]: {image_name}")

    while True:
        choice = Prompt.ask("Choose an image (number), or enter a new filename")
        if choice.isdigit() and 1 <= int(choice) <= len(images):
            return images[int(choice) - 1]
        elif not choice and not required:
            return default
        elif choice:
            return choice
        else:
            console.print("[bold red]This field is required.[/bold red]")


def _prompt_for_link(
    prompt: str, required: bool, default: str | None, linked_type: str
) -> str | None:
    content_dir = os.path.join(CONTENT_DIR, linked_type)
    if not os.path.exists(content_dir):
        console.print(
            f"[bold yellow]Warning:[/bold yellow] Content directory for type '{linked_type}' not found."
        )
        return Prompt.ask(prompt, default=default)

    slugs = [
        f.replace(".yaml", "") for f in os.listdir(content_dir) if f.endswith(".yaml")
    ]
    if not slugs:
        console.print(
            f"[bold yellow]Warning:[/bold yellow] No content found for type '{linked_type}'."
        )
        return Prompt.ask(prompt, default=default)

    console.print(prompt)
    for i, slug in enumerate(slugs):
        console.print(f"  [cyan]{i + 1}[/cyan]: {slug}")

    while True:
        choice = Prompt.ask("Choose a slug (number), or enter a new one")
        if choice.isdigit() and 1 <= int(choice) <= len(slugs):
            return f"(@{linked_type}:{slugs[int(choice) - 1]})"
        elif not choice and not required:
            return default
        elif choice:
            return choice
        else:
            console.print("[bold red]This field is required.[/bold red]")


def _prompt_for_data(schema_name: str) -> dict:
    schema = _load_schema(schema_name)
    data = {}
    for field_name, field_props in schema.items():
        prompt = field_props.get("prompt", f"Enter {field_name}")
        required = field_props.get("required", False)
        field_type = field_props.get("type", "str")
        default = field_props.get("default", None)
        field_format = field_props.get("format", None)
        enum_values = field_props.get("enum") # New line to get enum values

        if field_type == "list" and "schema" in field_props:
            data[field_name] = _prompt_for_list_of_objects(
                field_name, field_props["schema"]
            )
            continue

        value = None # Initialize value

        if enum_values and isinstance(enum_values, list) and len(enum_values) > 0:
            console.print(prompt) # Print the prompt first
            for i, enum_val in enumerate(enum_values):
                console.print(f"  [cyan]{i + 1}[/cyan]: {enum_val}")

            while True:
                # Set default to the first enum value if no default is provided
                enum_default = str(default) if default is not None else enum_values[0]
                choice = Prompt.ask("Choose by number, or enter a new value", default=enum_default)
                if choice.isdigit() and 1 <= int(choice) <= len(enum_values):
                    value = enum_values[int(choice) - 1]
                    break
                elif not choice and not required: # If user enters nothing and not required, use default
                    value = enum_default
                    break
                elif choice: # User entered a new value
                    value = choice
                    break
                else:
                    console.print("[bold red]This field is required.[/bold red]")
        elif field_format == "image":
            value = _prompt_for_image(prompt, required, default)
        elif field_format == "link":
            linked_type = field_props.get("linked_type")
            if not linked_type:
                console.print(
                    f"[bold red]Error:[/bold red] Schema field '{field_name}' has format 'link' "
                    f"but no 'linked_type'."
                )
                value = Prompt.ask(
                    prompt, default=str(default) if default is not None else None
                )
            else:
                value = _prompt_for_link(prompt, required, default, linked_type)
        elif field_format == "date":
            value = _prompt_for_date(prompt, required, default)
        else:
            while True:
                value = Prompt.ask(
                    prompt, default=str(default) if default is not None else None
                )
                if (value is not None and value != "") or not required:
                    break
                console.print("[bold red]This field is required.[/bold red]")

        if field_type == "int":
            data[field_name] = int(value) if value else None
        elif field_type == "list":
            data[field_name] = (
                [item.strip() for item in value.split(",")] if value else []
            )
        elif field_type == "bool":
            data[field_name] = (
                value.lower() in ["true", "y", "yes"] if value else default
            )
        else:
            data[field_name] = value
    return data


def _prompt_for_list_of_objects(field_name: str, schema: dict) -> list:
    items = []
    while True:
        add_another = Prompt.ask(f"Add another {field_name[:-1]}?", default="y")
        if add_another.lower() not in ["y", "yes"]:
            break
        item_data = {}
        for sub_field_name, sub_field_props in schema.items():
            prompt = sub_field_props.get("prompt", f"Enter {sub_field_name}")
            required = sub_field_props.get("required", False)
            field_type = sub_field_props.get("type", "str")
            default = sub_field_props.get("default", None)
            field_format = sub_field_props.get("format", None)
            enum_values = sub_field_props.get("enum") # New line to get enum values

            if sub_field_name == "id" and sub_field_props.get("type") == "int":
                item_data[sub_field_name] = len(items) + 1
                console.print(
                    f"[bold green]Auto-assigned ID:[/bold green] {item_data[sub_field_name]}"
                )
                continue

            value = None # Initialize value

            if enum_values and isinstance(enum_values, list) and len(enum_values) > 0:
                console.print(prompt) # Print the prompt first
                for i, enum_val in enumerate(enum_values):
                    console.print(f"  [cyan]{i + 1}[/cyan]: {enum_val}")

                while True:
                    # Set default to the first enum value if no default is provided
                    enum_default = str(default) if default is not None else enum_values[0]
                    choice = Prompt.ask("Choose by number, or enter a new value", default=enum_default)
                    if choice.isdigit() and 1 <= int(choice) <= len(enum_values):
                        value = enum_values[int(choice) - 1]
                        break
                    elif not choice and not required: # If user enters nothing and not required, use default
                        value = enum_default
                        break
                    elif choice: # User entered a new value
                        value = choice
                        break
                    else:
                        console.print("[bold red]This field is required.[/bold red]")
            elif field_format == "image":
                value = _prompt_for_image(prompt, required, default)
            elif field_format == "link":
                linked_type = sub_field_props.get("linked_type")
                if not linked_type:
                    console.print(
                        f"[bold red]Error:[/bold red] Schema field '{sub_field_name}' has format 'link' "
                        f"but no 'linked_type'."
                    )
                    value = Prompt.ask(
                        prompt, default=str(default) if default is not None else None
                    )
                else:
                    value = _prompt_for_link(prompt, required, default, linked_type)
            elif field_format == "date":
                value = _prompt_for_date(prompt, required, default)
            else:
                while True:
                    value = Prompt.ask(
                        prompt, default=str(default) if default is not None else None
                    )
                    if (value is not None and value != "") or not required:
                        break
                    console.print("[bold red]This field is required.[/bold red]")

            if field_type == "int":
                item_data[sub_field_name] = int(value) if value else None
            else:
                item_data[sub_field_name] = value
        items.append(item_data)
    return items


def _get_unique_slug(slug: str, content_type: str, output_dir: str) -> str:
    file_path = os.path.join(output_dir, f"{slug}.yaml")
    if os.path.exists(file_path):
        raise DuplicateSlugError(
            f"A {content_type} file with slug '{slug}' "
            f"already exists at {file_path}"
        )
    return slug


def _create_content_file(content_data: dict, output_dir: str) -> str:
    file_name = f"{content_data['slug']}.yaml"
    os.makedirs(output_dir, exist_ok=True)
    file_path = os.path.join(output_dir, file_name)

    # Define preferred order for metadata keys
    preferred_keys = ["id", "slug", "title", "publishedAt"]
    # Create an ordered dictionary with preferred keys first
    ordered_data = {}
    for key in preferred_keys:
        if key in content_data:
            ordered_data[key] = content_data[key]

    # Add remaining keys
    for key in content_data:
        if key not in preferred_keys:
            ordered_data[key] = content_data[key]

    with open(file_path, "w") as f:
        yaml.dump(ordered_data, f, sort_keys=False)
    return file_path
