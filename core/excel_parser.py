from typing import List, Dict, Any, Tuple
import openpyxl
from openpyxl.worksheet.worksheet import Worksheet
from domain.entities.part import Part
from domain.entities.replacement import Replacement, MatchType


class ExcelParser:
    """
    Parser for Excel files containing part replacement data.
    Expected format:
    - Row 1: Headers (descriptive)
    - Row 2: Labels with separate input and output specs
    - Row 3+: Data rows
    
    Supports two formats:
    1. Separate input/output: input_partnumber, input_material, ..., output_partnumber, output_material, ..., match
    2. Legacy shared: input_partnumber, output_partnumber, match, material, diameter, ... (shared specs)
    """

    # Required fields for input part
    INPUT_REQUIRED = ['input_material', 'input_diameter', 'input_hardness', 'input_finish', 'input_shape']
    INPUT_OPTIONAL = ['input_coating', 'input_layer', 'input_treatment']
    
    # Required fields for output part  
    OUTPUT_REQUIRED = ['output_material', 'output_diameter', 'output_hardness', 'output_finish', 'output_shape']
    OUTPUT_OPTIONAL = ['output_coating', 'output_layer', 'output_treatment']
    
    # Legacy format fields (backward compatibility)
    LEGACY_REQUIRED = ['material', 'diameter', 'thread', 'grade', 'hardness']
    LEGACY_OPTIONAL = ['note1', 'note2', 'note3']
    
    @staticmethod
    def parse_excel(file_path: str) -> Tuple[List[Part], List[Replacement], List[str]]:
        """
        Parse Excel file and extract parts and replacements.
        
        Returns:
            Tuple of (parts_list, replacements_list, errors_list)
        """
        workbook = openpyxl.load_workbook(file_path)
        sheet = workbook.active
        
        if sheet.max_row < 3:
            raise ValueError("Excel file must have at least 3 rows (headers, labels, data)")
        
        # Parse structure
        labels = ExcelParser._parse_labels(sheet)
        parts, replacements, errors = ExcelParser._parse_data_rows(sheet, labels)
        
        workbook.close()
        return parts, replacements, errors
    
    @staticmethod
    def _parse_labels(sheet: Worksheet) -> Dict[str, int]:
        """Parse row 2 to get column mappings"""
        labels = {}
        for col_idx, cell in enumerate(sheet[2], start=1):
            if cell.value:
                label = str(cell.value).strip().lower()
                labels[label] = col_idx
        
        # Validate required labels
        if 'input_partnumber' not in labels:
            raise ValueError("Missing required label: input_partnumber")
        if 'output_partnumber' not in labels:
            raise ValueError("Missing required label: output_partnumber")
        if 'match' not in labels:
            raise ValueError("Missing required label: match")
        
        # Detect format: new (separate input/output) or legacy (shared)
        has_input_specs = 'input_material' in labels
        has_legacy_specs = 'material' in labels
        
        if has_input_specs:
            # New format: validate input and output specs
            for field in ExcelParser.INPUT_REQUIRED:
                if field not in labels:
                    raise ValueError(f"Missing required label: {field}")
            for field in ExcelParser.OUTPUT_REQUIRED:
                if field not in labels:
                    raise ValueError(f"Missing required label: {field}")
        elif has_legacy_specs:
            # Legacy format: validate shared specs
            for field in ExcelParser.LEGACY_REQUIRED:
                if field not in labels:
                    raise ValueError(f"Missing required label: {field}")
        else:
            raise ValueError("Invalid format: must have either input_material/output_material or material")
        
        return labels
    
    @staticmethod
    def _parse_data_rows(sheet: Worksheet, labels: Dict[str, int]) -> Tuple[List[Part], List[Replacement], List[str]]:
        """Parse data rows (from row 3 onwards)"""
        parts_dict: Dict[str, Part] = {}
        replacements: List[Replacement] = []
        errors: List[str] = []
        
        # Detect format
        is_new_format = 'input_material' in labels
        
        for row_idx in range(3, sheet.max_row + 1):
            try:
                row_data = ExcelParser._extract_row_data(sheet, row_idx, labels)
                
                # Skip empty rows
                if not row_data.get('input_partnumber') or not row_data.get('output_partnumber'):
                    continue
                
                if is_new_format:
                    # New format: separate input and output specs
                    # Create input part
                    input_part = Part(
                        partnumber=row_data['input_partnumber'],
                        material=row_data.get('input_material', ''),
                        diameter=row_data.get('input_diameter', ''),
                        thread=row_data.get('input_finish', ''),  # Finish → thread
                        grade=row_data.get('input_shape', ''),    # Shape → grade
                        hardness=row_data.get('input_hardness', ''),
                        note1=row_data.get('input_coating', ''),  # Coating → note1
                        note2=row_data.get('input_layer', ''),    # Layer → note2
                        note3=row_data.get('input_treatment', '')  # Treatment → note3
                    )
                    
                    # Create output part
                    output_part = Part(
                        partnumber=row_data['output_partnumber'],
                        material=row_data.get('output_material', ''),
                        diameter=row_data.get('output_diameter', ''),
                        thread=row_data.get('output_finish', ''),
                        grade=row_data.get('output_shape', ''),
                        hardness=row_data.get('output_hardness', ''),
                        note1=row_data.get('output_coating', ''),
                        note2=row_data.get('output_layer', ''),
                        note3=row_data.get('output_treatment', '')
                    )
                else:
                    # Legacy format: shared specs for both parts
                    input_part = Part(
                        partnumber=row_data['input_partnumber'],
                        material=row_data.get('material', ''),
                        diameter=row_data.get('diameter', ''),
                        thread=row_data.get('thread', ''),
                        grade=row_data.get('grade', ''),
                        hardness=row_data.get('hardness', ''),
                        note1=row_data.get('note1', ''),
                        note2=row_data.get('note2', ''),
                        note3=row_data.get('note3', '')
                    )
                    
                    output_part = Part(
                        partnumber=row_data['output_partnumber'],
                        material=row_data.get('material', ''),
                        diameter=row_data.get('diameter', ''),
                        thread=row_data.get('thread', ''),
                        grade=row_data.get('grade', ''),
                        hardness=row_data.get('hardness', ''),
                        note1=row_data.get('note1', ''),
                        note2=row_data.get('note2', ''),
                        note3=row_data.get('note3', '')
                    )
                
                # Add parts to dictionary
                parts_dict[input_part.get_composite_key()] = input_part
                parts_dict[output_part.get_composite_key()] = output_part
                
                # Create replacement if not "no match"
                match_value = row_data.get('match', '').lower().strip()
                if match_value and match_value != 'no match':
                    try:
                        match_type = MatchType.PERFECT if match_value == 'perfect' else MatchType.PARTIAL
                        replacement = Replacement(
                            input_partnumber=row_data['input_partnumber'],
                            output_partnumber=row_data['output_partnumber'],
                            match_type=match_type
                        )
                        replacements.append(replacement)
                    except ValueError:
                        errors.append(f"Row {row_idx}: Invalid match type '{match_value}'")
                
            except Exception as e:
                errors.append(f"Row {row_idx}: {str(e)}")
        
        return list(parts_dict.values()), replacements, errors
    
    @staticmethod
    def _extract_row_data(sheet: Worksheet, row_idx: int, labels: Dict[str, int]) -> Dict[str, str]:
        """Extract data from a single row"""
        row_data = {}
        for label, col_idx in labels.items():
            cell = sheet.cell(row=row_idx, column=col_idx)
            value = cell.value
            row_data[label] = str(value).strip() if value is not None else ""
        return row_data
    
    @staticmethod
    def _validate_row_data(row_data: Dict[str, str]) -> bool:
        """Validate that required fields are not empty"""
        required_keys = ['input_partnumber', 'output_partnumber'] + ExcelParser.REQUIRED_FIELDS
        for key in required_keys:
            if key not in row_data or not row_data[key]:
                return False
        return True
