# st-posts CLI

A CLI tool for managing content in the `st-posts` repository.

## Overview

This CLI provides a set of commands to streamline the creation and management of content files. It uses a dynamic schema system that allows you to define the structure of your content using YAML files.

## Commands

*   `generate`: Generates a new content file based on a schema.
*   `check`: Checks all content files for schema validity.
*   `delete`: Deletes a content file.
*   `search`: Searches for content files.
*   `stats`: Shows statistics about the content.

## Dynamic Schemas

The CLI uses a dynamic schema system that allows you to define the structure of your content using YAML files. These schema files are located in the `st-posts/cli/schemas/templates` directory.

To create a new content type, simply add a new YAML schema file to this directory. The name of the file will be used as the content type.

The schema file defines the fields for the content type, including the field name, type, whether it's required, and a prompt to be displayed to the user.

### Example Schema (`project.yaml`)

```yaml
title:
  type: str
  required: true
  prompt: "Enter project title"
subtitle:
  type: str
  required: false
  prompt: "Enter project subtitle"
description:
  type: str
  required: true
  prompt: "Enter project description"
category:
  type: str
  required: true
  prompt: "Enter project category"
tags:
  type: list
  required: false
  prompt: "Enter project tags (comma-separated)"
featured:
  type: bool
  required: false
  prompt: "Is this a featured project?"
  default: false
image:
  type: str
  required: true
  prompt: "Enter project image URL"
imageAlt:
  type: str
  required: true
  prompt: "Enter project image alt text"
sections:
  type: list
  required: true
  schema:
    id:
      type: int
      required: true
    text:
      type: str
      required: true
    image:
      type: str
      required: false
    imageAlt:
      type: str
      required: false
```

## Usage

To use the CLI, you can use the `pnpm cli` command from the root of the monorepo.

### `generate`

To generate a new content file, use the `generate` command with the `--type` option.

```bash
pnpm cli generate --type project
```

The CLI will then prompt you for the data for the new content file based on the schema.

### `check`

To check all content files for schema validity, use the `check` command.

```bash
pnpm cli check
```

The CLI will iterate through all content files and validate them against their corresponding schemas.
