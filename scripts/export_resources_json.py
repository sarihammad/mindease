#!/usr/bin/env python3
"""Export crisis resources to various formats."""

import json
import csv
import sys
from pathlib import Path


def load_crisis_resources(resource_file: str = "./resources/crisis_resources.sample.json"):
    """Load crisis resources from JSON file."""
    try:
        with open(resource_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: Resource file {resource_file} not found")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in {resource_file}: {e}")
        sys.exit(1)


def export_to_csv(resources: dict, output_file: str = "crisis_resources.csv"):
    """Export resources to CSV format."""
    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['country', 'emergency', 'crisis', 'resource_name', 'resource_number', 'resource_url', 'resource_type']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        
        for country, data in resources.items():
            emergency = data.get('emergency', '')
            crisis = data.get('crisis', '')
            
            # Write emergency and crisis info
            writer.writerow({
                'country': country,
                'emergency': emergency,
                'crisis': crisis,
                'resource_name': 'Emergency Services',
                'resource_number': emergency,
                'resource_url': '',
                'resource_type': 'emergency'
            })
            
            # Write individual resources
            for resource in data.get('resources', []):
                writer.writerow({
                    'country': country,
                    'emergency': emergency,
                    'crisis': crisis,
                    'resource_name': resource.get('name', ''),
                    'resource_number': resource.get('number', ''),
                    'resource_url': resource.get('url', ''),
                    'resource_type': resource.get('type', '')
                })


def export_to_markdown(resources: dict, output_file: str = "crisis_resources.md"):
    """Export resources to Markdown format."""
    with open(output_file, 'w', encoding='utf-8') as md_file:
        md_file.write("# Crisis Resources by Country\n\n")
        md_file.write("**Important**: These are sample resources. Please verify and localize for your region.\n\n")
        
        for country, data in resources.items():
            if country == 'default':
                continue
                
            md_file.write(f"## {country}\n\n")
            
            # Emergency and crisis numbers
            emergency = data.get('emergency', '')
            crisis = data.get('crisis', '')
            
            if emergency:
                md_file.write(f"**Emergency**: {emergency}\n\n")
            if crisis:
                md_file.write(f"**Crisis Hotline**: {crisis}\n\n")
            
            # Resources
            resources_list = data.get('resources', [])
            if resources_list:
                md_file.write("### Resources\n\n")
                for resource in resources_list:
                    name = resource.get('name', '')
                    number = resource.get('number', '')
                    url = resource.get('url', '')
                    resource_type = resource.get('type', '')
                    
                    md_file.write(f"- **{name}**")
                    if number:
                        md_file.write(f": {number}")
                    if url:
                        md_file.write(f" - [{url}]({url})")
                    if resource_type:
                        md_file.write(f" ({resource_type})")
                    md_file.write("\n")
            
            md_file.write("\n---\n\n")


def export_to_json_compact(resources: dict, output_file: str = "crisis_resources_compact.json"):
    """Export resources in compact JSON format."""
    compact_resources = {}
    
    for country, data in resources.items():
        compact_resources[country] = {
            'emergency': data.get('emergency', ''),
            'crisis': data.get('crisis', ''),
            'resources': [
                {
                    'name': r.get('name', ''),
                    'number': r.get('number', ''),
                    'url': r.get('url', ''),
                    'type': r.get('type', '')
                }
                for r in data.get('resources', [])
            ]
        }
    
    with open(output_file, 'w', encoding='utf-8') as json_file:
        json.dump(compact_resources, json_file, indent=2, ensure_ascii=False)


def validate_resources(resources: dict) -> list:
    """Validate resource data and return issues."""
    issues = []
    
    for country, data in resources.items():
        if not isinstance(data, dict):
            issues.append(f"Country {country}: Data is not a dictionary")
            continue
        
        # Check required fields
        if 'emergency' not in data:
            issues.append(f"Country {country}: Missing emergency number")
        
        if 'crisis' not in data:
            issues.append(f"Country {country}: Missing crisis hotline")
        
        # Check resources
        resources_list = data.get('resources', [])
        if not isinstance(resources_list, list):
            issues.append(f"Country {country}: Resources is not a list")
            continue
        
        for i, resource in enumerate(resources_list):
            if not isinstance(resource, dict):
                issues.append(f"Country {country}, Resource {i}: Not a dictionary")
                continue
            
            if 'name' not in resource:
                issues.append(f"Country {country}, Resource {i}: Missing name")
            
            if 'number' not in resource and 'url' not in resource:
                issues.append(f"Country {country}, Resource {i}: Missing both number and URL")
    
    return issues


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Export crisis resources to various formats')
    parser.add_argument('--input', '-i', default='./resources/crisis_resources.sample.json',
                       help='Input JSON file (default: ./resources/crisis_resources.sample.json)')
    parser.add_argument('--format', '-f', choices=['csv', 'md', 'json', 'all'], default='all',
                       help='Output format (default: all)')
    parser.add_argument('--output-dir', '-o', default='./exports',
                       help='Output directory (default: ./exports)')
    parser.add_argument('--validate', '-v', action='store_true',
                       help='Validate resources and exit')
    
    args = parser.parse_args()
    
    # Load resources
    print(f"Loading resources from {args.input}...")
    resources = load_crisis_resources(args.input)
    
    # Validate if requested
    if args.validate:
        print("Validating resources...")
        issues = validate_resources(resources)
        if issues:
            print("❌ Validation issues found:")
            for issue in issues:
                print(f"  - {issue}")
            sys.exit(1)
        else:
            print("✅ All resources are valid")
            sys.exit(0)
    
    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(exist_ok=True)
    
    # Export based on format
    if args.format in ['csv', 'all']:
        csv_file = output_dir / 'crisis_resources.csv'
        print(f"Exporting to CSV: {csv_file}")
        export_to_csv(resources, str(csv_file))
    
    if args.format in ['md', 'all']:
        md_file = output_dir / 'crisis_resources.md'
        print(f"Exporting to Markdown: {md_file}")
        export_to_markdown(resources, str(md_file))
    
    if args.format in ['json', 'all']:
        json_file = output_dir / 'crisis_resources_compact.json'
        print(f"Exporting to compact JSON: {json_file}")
        export_to_json_compact(resources, str(json_file))
    
    print("✅ Export completed!")
    
    # Show summary
    total_countries = len([k for k in resources.keys() if k != 'default'])
    total_resources = sum(len(data.get('resources', [])) for data in resources.values())
    
    print(f"\nSummary:")
    print(f"  Countries: {total_countries}")
    print(f"  Total resources: {total_resources}")
    print(f"  Output directory: {output_dir}")


if __name__ == "__main__":
    main()
