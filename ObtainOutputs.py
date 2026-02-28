#!/usr/bin/env python3
"""
Script to extract mission segment data from NDARC Output.out files
and write to CSV format.

Extracts for each of 8 segments: ground_distance, air_distance, ground_speed,
power_required_equiv; and segment_time_4.
"""

import csv
from pathlib import Path


def parse_float_value(value_str):
    """Parse a float value from string, handling various formats."""
    try:
        value_str = value_str.strip().rstrip('.')
        return float(value_str)
    except (ValueError, AttributeError):
        return None


def extract_segment_data(file_path):
    """Extract segment data from Output.out file.
    Returns only: ground_distance, air_distance, ground_speed, power_required_equiv (8 segments each), segment_time_4.
    """
    with open(file_path, 'r') as f:
        lines = f.readlines()

    data = {
        'segment_time_4': None,
        'ground_distance': [None] * 8,
        'air_distance': [None] * 8,
        'ground_speed': [None] * 8,
        'power_required_equiv': [None] * 8,
    }

    for i, line in enumerate(lines):
        # Segment time (segment 4)
        if 'Segment time' in line and 'min' in line:
            parts = line.split()
            if len(parts) >= 5:
                try:
                    idx = parts.index('min')
                    if idx + 4 < len(parts):
                        data['segment_time_4'] = parse_float_value(parts[idx + 4])
                except (ValueError, IndexError):
                    pass

        # Ground distance
        if 'ground distance' in line and 'nm' in line:
            parts = line.split()
            try:
                idx = parts.index('nm')
                for seg in range(8):
                    if idx + 1 + seg < len(parts):
                        val = parse_float_value(parts[idx + 1 + seg])
                        if val is not None:
                            data['ground_distance'][seg] = val
            except (ValueError, IndexError):
                pass

        # Air distance
        if 'air distance' in line and 'nm' in line and 'range contribution' not in lines[max(0, i-2):i]:
            parts = line.split()
            try:
                idx = parts.index('nm')
                for seg in range(8):
                    if idx + 1 + seg < len(parts):
                        val = parse_float_value(parts[idx + 1 + seg])
                        if val is not None:
                            data['air_distance'][seg] = val
            except (ValueError, IndexError):
                pass

        # Ground speed
        if 'ground speed' in line and 'knots' in line:
            parts = line.split()
            try:
                idx = parts.index('knots')
                for seg in range(8):
                    if idx + 1 + seg < len(parts):
                        val = parse_float_value(parts[idx + 1 + seg])
                        if val is not None:
                            data['ground_speed'][seg] = val
            except (ValueError, IndexError):
                pass

        # Power required (equiv)
        if 'Power required (equiv)' in line and 'hp' in line:
            parts = line.split()
            try:
                idx = parts.index('hp')
                for seg in range(8):
                    if idx + 1 + seg < len(parts):
                        val = parse_float_value(parts[idx + 1 + seg])
                        if val is not None:
                            data['power_required_equiv'][seg] = val
            except (ValueError, IndexError):
                pass

    return data


def write_csv(all_cases_data, output_file):
    """Write extracted data from all cases to CSV file."""
    with open(output_file, 'w', newline='') as f:
        writer = csv.writer(f)

        headers = ['Case']
        headers.append('Segment Time (min) - Segment 4')
        for seg in range(1, 9):
            headers.append(f'Ground distance (nm) - Segment {seg}')
        for seg in range(1, 9):
            headers.append(f'Air distance (nm) - Segment {seg}')
        for seg in range(1, 9):
            headers.append(f'Ground speed (knots) - Segment {seg}')
        for seg in range(1, 9):
            headers.append(f'Power required (equiv) (hp) - Segment {seg}')

        writer.writerow(headers)

        for case_num, data in sorted(all_cases_data.items()):
            row = [case_num]
            row.append(data['segment_time_4'])
            for seg in range(8):
                row.append(data['ground_distance'][seg])
            for seg in range(8):
                row.append(data['air_distance'][seg])
            for seg in range(8):
                row.append(data['ground_speed'][seg])
            for seg in range(8):
                row.append(data['power_required_equiv'][seg])
            writer.writerow(row)


def main():
    """Main function."""
    base_dir = Path(__file__).parent / 'Tasks' / 'LongMissionDOERuns'

    all_cases_data = {}

    for case_num in range(1, 271):
        case_dir = base_dir / f'Case_{case_num}'
        output_file_path = case_dir / 'Output.out'

        if not output_file_path.exists():
            print(f"Warning: {output_file_path} not found, skipping Case {case_num}")
            continue

        print(f"Processing Case {case_num}...")

        try:
            data = extract_segment_data(output_file_path)
            all_cases_data[case_num] = data
        except Exception as e:
            print(f"Error processing Case {case_num}: {e}")
            continue

    csv_output = Path(__file__).parent / 'Case_Outputs.csv'
    write_csv(all_cases_data, csv_output)

    print(f"\nData extracted from {len(all_cases_data)} cases and written to: {csv_output}")


if __name__ == '__main__':
    main()
