# Payload structure

The submit script sends a single JSON object as the request body to `Post.ashx`. Top-level shape:

```json
{
  "Header": {
    "Comment": ""
  },
  "FormData": {
    "<table_name>": { "<column_name>": <value>, ... },
    "<grid_table_name>": [
      {
        "RelationRowGuid": "<server-assigned>",
        "RowPrimaryKeys": "<server-assigned>",
        "<column_name>": <value>,
        ...
      }
    ]
  }
}
```

## `Header.Comment`

Free-text comment. The BPM UI exposes this as an optional "备注" field. Empty string is fine.

## `FormData.<table>` (Section I / Section II fields)

For the RBM form, single-row fields are written to a table called `Form` (best guess — verify with `submit.py schema`).

| Key | Type | Value | Required |
|-----|------|-------|----------|
| `ProjectSupervisor` | string | Slug from dropdown, e.g. `lanhuili` | yes |
| `GroupNO` | string | 8-digit RBM group id, e.g. `20250652` | yes |
| `GroupProjectTitle` | string | Full project title | yes |
| `InfoLessTenThousandFlag` | bool | `true` for <RMB 10,000, `false` otherwise | yes |
| `InfoBelongTo` | string | `Goods` / `Service` / `Goods-Biochemical` | yes |

> **Field-name caveat.** The keys above are best-effort. The actual server-side names come from the YZSoft form definition and may differ. Run `submit.py schema --save schema.json` to discover them. If the server returns `Data format error!`, those names are almost certainly wrong.

## `FormData.<grid_table>` (Item rows)

For the RBM form, the items table is called `PurchaseList` (best guess — same caveat).

Each row is an object with:

| Key | Type | Value | Required |
|-----|------|-------|----------|
| `RelationRowGuid` | string | Server-assigned row identifier | only on updates; first POST may omit |
| `RowPrimaryKeys` | string | Server-assigned primary key | only on updates; first POST may omit |
| `Description` | string | ≤ 100 chars | yes |
| `Reason` | string | ≤ 100 chars | yes |
| `BrandModel` | string | ≤ 100 chars | yes |
| `Function` | string | ≤ 100 chars | yes |
| `UsageFrequency` | string | ≤ 100 chars | yes |
| `PlacementLocation` | string | ≤ 100 chars | yes |
| `Quantity` | number | integer | yes |
| `UnitPrice` | number | RMB | yes |
| `TotalPrice` | number | RMB, equals `Quantity × UnitPrice` | yes (server may auto-calc) |

> **Grid-row identifiers on first POST.** The first time you submit a new application, the server may auto-create the grid row without needing `RelationRowGuid` / `RowPrimaryKeys`. If your submission fails with a 4xx or business-rule error mentioning row identity, capture a payload from the browser skill to see what those identifiers look like.

## Multi-item submissions

Add more objects to the `PurchaseList` array:

```json
"PurchaseList": [
  { "Description": "...", "Quantity": 1, "UnitPrice": 880, ... },
  { "Description": "...", "Quantity": 1, "UnitPrice": 50, ... }
]
```

Each item must independently satisfy the `maxlength=100` constraint on every text field.

## Verifying payload shape

After building, dry-run to print what will be sent:

```bash
python3 scripts/submit.py run --payload my-payload.json --dry-run
```

If the printed JSON doesn't match what you intended (especially the `FormData` keys), the keys are wrong and the server will reject.

## Diffing against a browser capture

If you have a successful browser submission:

1. In browser DevTools, find the `POST .../Post.ashx` request.
2. Right-click → Copy → Copy request body (or use the "Payload" tab).
3. Save to a file.
4. Compare key-by-key against your hand-written payload:

```bash
diff <(jq -S '.. | keys?' captured-payload.json) \
     <(jq -S '.. | keys?' my-payload.json)
```

The first divergence is usually the wrong key name.
