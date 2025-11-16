# Template for project content

This file describes the required fields and their types for creating new content.

## `id`
- **Type**: `number`
- **Required**: Yes
## `slug`
- **Type**: `string`
- **Required**: Yes
## `title`
- **Type**: `string`
- **Required**: Yes
## `subtitle`
- **Type**: `string`
- **Required**: No
## `type`
- **Type**: `string`
- **Required**: Yes
## `category`
- **Type**: `string`
- **Required**: Yes
## `tags`
- **Type**: `array`
- **Required**: No
- **Items (for arrays)**: `string`
## `cover_image`
- **Type**: `string`
- **Required**: No
## `created_at`
- **Type**: `string`
- **Required**: Yes
## `updated_at`
- **Type**: `string`
- **Required**: Yes
## `sections`
- **Type**: `array`
- **Required**: Yes
- **Items (for arrays)**: `object`
  - **Object Properties**:
    - `id`: type `number`, required: Yes
    - `type`: type `string`, required: Yes
    - `title`: type `string`, required: No
    - `paragraphs`: type `array`, required: Yes
    - `media`: type `array`, required: No
    - `cta`: type `object`, required: No