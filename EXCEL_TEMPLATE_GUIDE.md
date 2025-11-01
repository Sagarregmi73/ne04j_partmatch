# Excel Template Guide

Guide for creating Excel files for bulk part and replacement uploads.

## File Format Requirements

- **File Type**: `.xlsx` or `.xls`
- **Encoding**: UTF-8 recommended
- **Structure**: 3+ rows (headers, labels, data)

## Template Structure

### Row 1: Headers (Display Only)
Human-readable column headers for reference. These are ignored by the parser.

### Row 2: Labels (Required - Case Sensitive)
System labels that map data to database fields.

**Required Labels:**
- `input_partnumber` - Input part number
- `output_partnumber` - Replacement part number  
- `match` - Match type (perfect/partial/no match)
- `material` - Material specification
- `diameter` - Diameter specification
- `thread` - Thread specification
- `grade` - Grade specification
- `hardness` - Hardness specification

**Optional Labels:**
- `note1` - Additional note 1
- `note2` - Additional note 2
- `note3` - Additional note 3

### Row 3+: Data Rows
Actual part and replacement data.

## Example Template

| Part Number | Replacement | Match Type | Material | Diameter | Thread | Grade | Hardness | Note 1 | Note 2 | Note 3 |
|-------------|-------------|------------|----------|----------|--------|-------|----------|--------|--------|--------|
| input_partnumber | output_partnumber | match | material | diameter | thread | grade | hardness | note1 | note2 | note3 |
| PN12345 | PN67890 | perfect | Steel | 10mm | M10 | 8.8 | HRC35 | Zinc plated | ISO 9001 | High strength |
| PN12345 | PN11111 | partial | Steel | 10mm | M10 | 10.9 | HRC40 | Black oxide | ISO 9001 | Higher grade |
| PN22222 | PN33333 | no match | Aluminum | 8mm | M8 | 6.8 | HRC30 | Anodized | | |

## Match Types

### perfect
Creates a REPLACEMENT edge with `match_type="perfect"`.
- Indicates exact replacement
- Full compatibility
- Recommended for direct substitution

### partial  
Creates a REPLACEMENT edge with `match_type="partial"`.
- Indicates partial compatibility
- Some differences in specifications
- May require verification before substitution

### no match
Does NOT create a REPLACEMENT edge.
- Parts are created but not linked
- Used to import parts without relationships
- Can add relationships later via API

## Validation Rules

### Required Fields (Cannot be Empty)
- `input_partnumber`
- `output_partnumber`
- `material`
- `diameter`
- `thread`
- `grade`
- `hardness`

### Optional Fields (Can be Empty)
- `note1`
- `note2`
- `note3`
- `match` (if empty, treated as "no match")

### Data Types
- All fields are stored as strings
- Leading/trailing whitespace is automatically trimmed
- Empty cells are treated as empty strings

## Composite Key

Each part is uniquely identified by a composite key:
```
partnumber|material|diameter|thread|grade|hardness|note1|note2|note3
```

**Example:**
```
PN12345|Steel|10mm|M10|8.8|HRC35|Zinc plated|ISO 9001|High strength
```

This prevents duplicate parts with the same specifications.

## Best Practices

### 1. Consistent Formatting
Use consistent terminology:
- Material: "Steel", "Aluminum", "Brass" (not "steel", "aluminium")
- Diameter: "10mm", "1/4in" (consistent units)
- Thread: "M10", "UNC-20" (standard notation)

### 2. Complete Specifications
Fill all required fields for every row:
- Incomplete rows will generate errors
- Errors are reported in upload response

### 3. Bidirectional Relationships
The system automatically handles bidirectional searches:
- If A → B exists, searching B also returns A
- No need to create B → A manually

### 4. Batch Size
For large files:
- 1000-5000 rows per file is optimal
- Very large files may timeout
- Split into multiple files if needed

### 5. Testing
Before uploading production data:
1. Test with small file (5-10 rows)
2. Verify data in database
3. Check replacement queries work correctly
4. Then upload full dataset

## Common Mistakes

### ❌ Incorrect Label Row
```
Row 2: Input Part | Output Part | Match | ...
```
Should be:
```
Row 2: input_partnumber | output_partnumber | match | ...
```

### ❌ Empty Required Fields
```
PN12345 | PN67890 | perfect | | 10mm | M10 | 8.8 | HRC35
```
Material is empty - will cause validation error.

### ❌ Wrong Match Type
```
PN12345 | PN67890 | exact | Steel | ...
```
Should be "perfect", "partial", or "no match".

### ❌ Inconsistent Data
```
Row 3: PN12345 | ... | Steel | 10mm | ...
Row 5: PN12345 | ... | steel | 10mm | ...
```
Creates two different parts due to different composite keys.

## Error Handling

Upload response includes errors:
```json
{
  "summary": {
    "parts_created": 8,
    "replacements_created": 5,
    "errors": [
      "Row 4: Missing required fields",
      "Row 7: Invalid match type 'exact'"
    ]
  }
}
```

Fix errors and re-upload. Successfully processed rows are not duplicated due to composite key.

## Sample Data

### Example 1: Perfect Match
Both parts have identical specs except partnumber:

| input_partnumber | output_partnumber | match | material | diameter | thread | grade | hardness |
|------------------|-------------------|-------|----------|----------|--------|-------|----------|
| PN-ACME-001 | PN-BETA-001 | perfect | Steel | 10mm | M10 | 8.8 | HRC35 |

### Example 2: Partial Match
Output part has higher grade:

| input_partnumber | output_partnumber | match | material | diameter | thread | grade | hardness |
|------------------|-------------------|-------|----------|----------|--------|-------|----------|
| PN-ACME-002 | PN-GAMMA-005 | partial | Steel | 10mm | M10 | 10.9 | HRC40 |

### Example 3: No Match
Just importing parts without relationship:

| input_partnumber | output_partnumber | match | material | diameter | thread | grade | hardness |
|------------------|-------------------|-------|----------|----------|--------|-------|----------|
| PN-NEW-001 | PN-NEW-002 | no match | Aluminum | 8mm | M8 | 6.8 | HRC30 |

## Advanced Usage

### Multiple Replacements
Same input can have multiple outputs:

| input_partnumber | output_partnumber | match | material | ... |
|------------------|-------------------|-------|----------|-----|
| PN001 | PN002 | perfect | Steel | ... |
| PN001 | PN003 | partial | Steel | ... |
| PN001 | PN004 | partial | Steel | ... |

### Chained Replacements
Create chains: A → B, B → C, C → D

The graph structure allows traversing the entire chain.

### Self-Referential
A part can reference itself (usually avoided):

| input_partnumber | output_partnumber | match | ... |
|------------------|-------------------|-------|-----|
| PN001 | PN001 | perfect | ... |

## Performance Tips

1. **Pre-sort data** by partnumber for faster processing
2. **Remove duplicates** before upload
3. **Validate locally** before uploading large files
4. **Use batch uploads** during off-peak hours
5. **Monitor errors** and fix data quality issues

## Support

For template issues:
- Check label row spelling (Row 2)
- Verify all required fields are filled
- Ensure match type is valid
- Review error messages in upload response
- Check API documentation for detailed field requirements

## Downloads

Sample Excel templates available at:
- `/samples/part_replacement_template.xlsx` (if provided)
- Create your own following this guide
