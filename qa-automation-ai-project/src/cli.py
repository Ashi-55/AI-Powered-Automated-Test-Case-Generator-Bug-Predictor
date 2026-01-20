"""Command-line interface for QA Automation AI."""

import argparse
import sys
import json
from pathlib import Path
from src.diff_parser import DiffParser
from src.test_generator import TestCaseGenerator
from src.risk_classifier import RiskClassifier


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="AI-Powered Automated Test Case Generator & Bug Predictor"
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Parse diff command
    parse_cmd = subparsers.add_parser('parse', help='Parse PR diff')
    parse_cmd.add_argument('--diff', type=str, help='Path to diff file')
    parse_cmd.add_argument('--format', choices=['unified', 'requirements'], default='unified')
    
    # Generate tests command
    gen_cmd = subparsers.add_parser('generate', help='Generate test cases')
    gen_cmd.add_argument('--diff', type=str, help='Path to diff file')
    gen_cmd.add_argument('--requirements', type=str, help='Path to requirements file')
    gen_cmd.add_argument('--output', type=str, help='Output test file')
    
    # Assess risk command
    risk_cmd = subparsers.add_parser('assess', help='Assess code risk')
    risk_cmd.add_argument('--diff', type=str, help='Path to diff file')
    risk_cmd.add_argument('--report', action='store_true', help='Generate full report')
    
    args = parser.parse_args()
    
    if args.command == 'parse':
        handle_parse(args)
    elif args.command == 'generate':
        handle_generate(args)
    elif args.command == 'assess':
        handle_assess(args)
    else:
        parser.print_help()


def handle_parse(args):
    """Handle parse command."""
    if not args.diff:
        print("Error: --diff required")
        sys.exit(1)
    
    diff_path = Path(args.diff)
    if not diff_path.exists():
        print(f"Error: Diff file not found: {args.diff}")
        sys.exit(1)
    
    content = diff_path.read_text()
    parser = DiffParser()
    
    if args.format == 'unified':
        changes = parser.parse_unified_diff(content)
        print(f"\n📋 Parsed {len(changes)} code changes:\n")
        for i, change in enumerate(changes, 1):
            print(f"{i}. {change}")
    else:
        reqs = parser.parse_requirements(content)
        print("\n📋 Extracted Requirements:\n")
        for category, items in reqs.items():
            if items:
                print(f"{category.upper()}:")
                for item in items:
                    print(f"  • {item}")
                print()


def handle_generate(args):
    """Handle generate command."""
    if not args.diff and not args.requirements:
        print("Error: --diff or --requirements required")
        sys.exit(1)
    
    diff_path = Path(args.diff) if args.diff else None
    req_path = Path(args.requirements) if args.requirements else None
    
    generator = TestCaseGenerator()
    parser = DiffParser()
    
    # Parse changes
    changes = []
    if diff_path:
        content = diff_path.read_text()
        changes = parser.parse_unified_diff(content)
    
    # Parse requirements
    requirements = {}
    if req_path:
        content = req_path.read_text()
        requirements = parser.parse_requirements(content)
    
    # Generate tests
    tests = generator.generate_from_changes(changes, requirements)
    
    if not tests:
        tests = generator.generate_from_requirements(requirements)
    
    summary = generator.get_summary()
    
    print(f"\n✅ Generated Test Cases\n")
    print(f"Total Tests: {summary['total_tests']}")
    print(f"  - Unit Tests: {summary['unit_tests']}")
    print(f"  - Edge Cases: {summary['edge_case_tests']}")
    print(f"  - Security Tests: {summary['security_tests']}")
    print(f"  - Integration Tests: {summary['integration_tests']}")
    
    # Export if requested
    if args.output:
        output_path = Path(args.output)
        code = generator.export_pytest_file(str(output_path))
        output_path.write_text(code)
        print(f"\n📁 Tests exported to: {args.output}")
    else:
        # Show sample tests
        print("\n📝 Sample Generated Tests:\n")
        for test in tests[:3]:
            print(f"• {test.name} ({test.test_type})")
            print(f"  {test.description}")


def handle_assess(args):
    """Handle assess command."""
    if not args.diff:
        print("Error: --diff required")
        sys.exit(1)
    
    diff_path = Path(args.diff)
    if not diff_path.exists():
        print(f"Error: Diff file not found: {args.diff}")
        sys.exit(1)
    
    content = diff_path.read_text()
    parser = DiffParser()
    changes = parser.parse_unified_diff(content)
    
    classifier = RiskClassifier()
    assessments = classifier.classify_multiple(changes)
    
    if args.report:
        report = classifier.generate_report(assessments)
        print(report)
    else:
        print(f"\n🔍 Risk Assessment for {len(changes)} changes:\n")
        for assessment in assessments:
            risk_emoji = {
                'critical': '🔴',
                'high': '🟠',
                'medium': '🟡',
                'low': '🟢'
            }.get(assessment.risk_level, '❓')
            
            print(f"{risk_emoji} {assessment.file}")
            print(f"   Risk: {assessment.risk_level.upper()} ({assessment.risk_score:.1f}%)")
            print(f"   Bug Probability: {assessment.bug_probability:.1%}")
            if assessment.risk_factors:
                print(f"   Factors: {', '.join(assessment.risk_factors)}")
            print()
        
        summary = classifier.get_risk_summary(assessments)
        print(f"\n📊 Summary:")
        print(f"  Critical: {summary['critical']} | High: {summary['high']} | " 
              f"Medium: {summary['medium']} | Low: {summary['low']}")
        print(f"  Avg Risk Score: {summary['average_risk_score']:.1f}%")


if __name__ == '__main__':
    main()
