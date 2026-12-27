import argparse
import csv
import json
import sys
from pathlib import Path
from typing import List, Dict, Tuple

class Part:
    """Represents a printable part.

    Attributes
    ----------
    part_id: str
        Identifier from the CSV.
    name: str
        Human readable name.
    volume: float
        Material volume in cubic centimetres.
    time: float
        Estimated print time in minutes.
    """

    def __init__(self, part_id: str, name: str, volume: float, time: float):
        self.part_id = part_id
        self.name = name
        self.volume = volume
        self.time = time

    def to_dict(self) -> Dict[str, float | str]:
        return {'part_id': self.part_id, 'name': self.name, 'volume_cm3': self.volume, 'time_min': self.time}

def parse_parts(csv_path: Path) -> List[Part]:
    parts: List[Part] = []
    with csv_path.open(newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                part_id = row['part_id'].strip()
                name = row['name'].strip()
                volume = float(row['volume_cm3'].strip())
                time = float(row['time_min'].strip())
                if volume <= 0 or time <= 0:
                    continue
                parts.append(Part(part_id, name, volume, time))
            except (KeyError, ValueError):
                continue
    return parts

def parse_limits(json_path: Path) -> Tuple[float, float]:
    with json_path.open() as f:
        data = json.load(f)
    max_material = float(data['max_material_cm3'])
    max_time = float(data['max_time_min'])
    return (max_material, max_time)

def dfs_search(parts: List[Part], idx: int, current: List[Part], vol: float, time_: float, max_vol: float, max_time: float, best: Dict[str, float | List[Part] | int]) -> None:
    if vol > max_vol or time_ > max_time:
        return
    size = len(current)
    if size > best['size'] or (size == best['size'] and vol < best['volume']):
        best['size'] = size
        best['volume'] = vol
        best['time'] = time_
        best['subset'] = list(current)
    if idx >= len(parts):
        return
    part = parts[idx]
    current.append(part)
    dfs_search(parts, idx + 1, current, vol + part.volume, time_ + part.time, max_vol, max_time, best)
    current.pop()
    dfs_search(parts, idx + 1, current, vol, time_, max_vol, max_time, best)

def write_report(result_path: Path, report: Dict) -> None:
    with open(result_path, 'w', encoding='utf-8') as stream:
        json.dump(report, stream, indent=2)

def main(argv: List[str] | None=None) -> None:
    parser = argparse.ArgumentParser(description='Select best batch of parts for a 3‑D printer.')
    parser.add_argument('--parts', required=True, help='Path to CSV file with parts.')
    parser.add_argument('--limits', required=True, help='Path to JSON file with limits.')
    parser.add_argument('--json-output', help='Optional path to write a JSON report.')
    args = parser.parse_args(argv)
    parts_path = Path(args.parts)
    limits_path = Path(args.limits)
    parts = parse_parts(parts_path)
    if not parts:
        print('No valid parts found.')
        sys.exit(1)
    max_material, max_time = parse_limits(limits_path)
    best: Dict[str, float | List[Part] | int] = {'size': 0, 'volume': 0.0, 'time': 0.0, 'subset': []}
    dfs_search(parts, 0, [], 0.0, 0.0, max_material, max_time, best)
    if best['size'] == 0:
        print('Infeasible')
        sys.exit(1)
    headers = ['part_id', 'name', 'volume_cm3', 'time_min']
    rows = [p.to_dict() for p in best['subset']]
    col_widths = {h: len(h) for h in headers}
    for row in rows:
        for h in headers:
            col_widths[h] = max(col_widths[h], len(str(row[h])))
    header_line = ' | '.join((f'{h:<{col_widths[h]}}' for h in headers))
    separator = '-+-'.join(('-' * col_widths[h] for h in headers))
    print(header_line)
    print(separator)
    for row in rows:
        line = ' | '.join((f'{row[h]:<{col_widths[h]}}' for h in headers))
        print(line)
    total_parts = best['size']
    total_material = best['volume']
    total_time = best['time']
    print(f'Total parts: {total_parts}, Total material: {total_material:.1f} cm3, Total time: {total_time:.1f} min')
    if args.json_output:
        report = {'selected_parts': [p.to_dict() for p in best['subset']], 'summary': {'total_parts': total_parts, 'total_material_cm3': total_material, 'total_time_min': total_time}}
        write_report(Path(args.json_output), report)
if __name__ == '__main__':
    main()
