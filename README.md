# Content Management CLI

This is a command-line interface (CLI) tool for managing the content of the `st-posts` project. It provides a set of commands for validating content, generating templates, and performing other content management tasks.

## Installation

The CLI requires Python 3 and `pnpm`.

1.  **Create a virtual environment:**
    ```bash
    python3 -m venv cli/.venv
    ```

2.  **Install Python dependencies:**
    ```bash
    ./cli/.venv/bin/pip install -r cli/requirements.txt
    ```

3.  **Install Node.js dependencies:**
    ```bash
    pnpm install
    ```

## Usage

The main entry point for the CLI is the `cli.sh` script. You can run it directly or use the `pnpm` script:

```bash
pnpm run cli -- [COMMAND] [ARGS]...
```

### Commands

The following commands are available:

*   `validate`: Validates content files against their Pydantic models.
*   `generate`: Generates a markdown template for a content type.
*   `delete`: Soft-deletes a content file.
*   `search`: Searches for content files.
*   `stats`: Displays content statistics.
*   `check`: Checks all content files for schema validity.

### `validate`

The `validate` command is used to validate the content of your YAML files against the defined schemas.

**Usage:**
```bash
pnpm run cli -- validate --type <content-type>
```

*   `<content-type>`: The type of content to validate (e.g., `project`, `artwork`).

This command will:
1.  Automatically generate Pydantic models from the YAML schema templates.
2.  Iterate through all the `.yaml` files in the `content/<content-type>` directory.
3.  Validate each file against the corresponding Pydantic model.
4.  Report any validation errors with detailed information about the file, location, and error message.

### `generate`

The `generate` command is used to generate a markdown template for a content type. This template serves as a guide for creating new content files.

**Usage:**
```bash
pnpm run cli -- generate --type <content-type>
```

*   `<content-type>`: The type of content to generate a template for.

This command will create a `_template.md` file in the `content/<content-type>` directory, which will contain a human-readable description of the schema, including the fields, their types, and whether they are required.

## Customizing Content Types

The content types are defined by YAML schema templates located in `cli/schemas/templates`. You can customize existing content types or create new ones by modifying these YAML files.

### How to Customize:

1.  **Modify a Schema Template:**
    *   Open the relevant `.yaml` file in `cli/schemas/templates` (e.g., `project.yaml`).
    *   **Add a new field:** Add a new entry under `properties` with its `type` (e.g., `string`, `number`, `boolean`, `array`, `object`).
    *   **Remove a field:** Delete the entry for the field you want to remove from `properties`.
    *   **Change a field's type:** Update the `type` property of an existing field.
    *   **Change required status:** Add or remove the field's name from the `required` list at the top level of the schema.
    *   **Nested Objects and Arrays:** For complex types like `object` or `array`, you can define their structure directly within the `properties` or `items` sections, respectively.

2.  **Automatic Schema Regeneration:**
    *   After modifying a YAML schema template, you do **not** need to manually run a schema generation command.
    *   The `validate` command (and implicitly, the `generate` command) will automatically detect changes in the YAML templates and regenerate the corresponding Zod TypeScript schemas in `st-portfolio/types` before performing validation or template generation.

3.  **Update Content Files:**
    *   If you add or remove fields, remember to update your actual content YAML files in `content/<content-type>` accordingly.
    *   You can use the `generate` command to create an updated markdown template for your content type, which will reflect the changes in your schema.

By following these steps, you can easily adapt the content structure to your project's evolving requirements.

## Pydantic Schema Generation

The validation process is powered by Pydantic models that are automatically generated from the YAML schema templates located in `cli/schemas/templates`.

The `generate_pydantic.py` script is responsible for this generation. It reads the YAML templates and converts them into Pydantic models, which are then saved as Python files in `cli/schemas/pydantic`.

This approach ensures that there is a single source of truth for the data schemas (the YAML templates), while leveraging the power and robustness of Pydantic for validation in a pure Python environment. The generation process is handled automatically by the `validate` command, so you don't need to run it manually.