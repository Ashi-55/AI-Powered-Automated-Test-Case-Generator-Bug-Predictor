#!/usr/bin/env python
"""
Quick start script to demonstrate QA Automation AI capabilities
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.diff_parser import DiffParser
from src.test_generator import TestCaseGenerator
from src.risk_classifier import RiskClassifier


def print_header(text):
    """Print formatted header"""
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")


def main():
    """Run quick start demonstration"""
    
    print_header("🤖 QA Automation AI - Quick Start Demo")
    
    # Read sample diff
    diff_file = Path(__file__).parent / "sample_change.diff"
    if not diff_file.exists():
        print(f"❌ Sample diff not found: {diff_file}")
        return
    
    print(f"📂 Reading sample change from: {diff_file.name}")
    diff_content = diff_file.read_text()
    print(f"✅ Loaded {len(diff_content)} bytes of diff content\n")
    
    # Parse diff
    print_header("1️⃣  Parsing Code Changes")
    parser = DiffParser()
    changes = parser.parse_unified_diff(diff_content)
    
    print(f"Found {len(changes)} code changes:")
    for i, change in enumerate(changes, 1):
        print(f"  {i}. {change.file} - {change.change_type}")
    
    # Analyze complexity
    metrics = parser.analyze_change_complexity(changes)
    print(f"\n📊 Change Metrics:")
    print(f"  • Files affected: {metrics['files_affected']}")
    print(f"  • Total changes: {metrics['total_changes']}")
    print(f"  • Lines changed: {metrics['lines_changed']}")
    print(f"  • Additions: {metrics['additions']}")
    print(f"  • Modifications: {metrics['modifications']}")
    
    # Extract functions
    functions = parser.extract_functions_from_diff(changes)
    print(f"\n🔍 Identified {len(functions)} function(s): {', '.join(functions)}")
    
    # Generate tests
    print_header("2️⃣  Generating Test Cases")
    generator = TestCaseGenerator()
    tests = generator.generate_from_changes(changes, {})
    summary = generator.get_summary()
    
    print(f"Generated {summary['total_tests']} test cases:")
    print(f"  ✓ Unit Tests: {summary['unit_tests']}")
    print(f"  ✓ Edge Case Tests: {summary['edge_case_tests']}")
    print(f"  ✓ Security Tests: {summary['security_tests']}")
    print(f"  ✓ Integration Tests: {summary['integration_tests']}")
    
    print(f"\n📝 Sample Generated Tests:")
    for test in tests[:5]:
        print(f"  • {test.name}")
        print(f"    Type: {test.test_type}")
        print(f"    Description: {test.description}")
    
    # Export tests
    test_file = Path(__file__).parent / "test_generated_demo.py"
    test_code = generator.export_pytest_file(str(test_file))
    test_file.write_text(test_code)
    print(f"\n💾 Tests exported to: {test_file.name}")
    
    # Assess risk
    print_header("3️⃣  Analyzing Risk & Security")
    classifier = RiskClassifier()
    assessments = classifier.classify_multiple(changes)
    risk_summary = classifier.get_risk_summary(assessments)
    
    print(f"Risk Distribution:")
    print(f"  🔴 Critical: {risk_summary['critical']}")
    print(f"  🟠 High: {risk_summary['high']}")
    print(f"  🟡 Medium: {risk_summary['medium']}")
    print(f"  🟢 Low: {risk_summary['low']}")
    
    print(f"\n📈 Risk Metrics:")
    print(f"  • Average Risk Score: {risk_summary['average_risk_score']:.1f}%")
    print(f"  • Average Bug Probability: {risk_summary['average_bug_probability']:.1%}")
    print(f"  • Files at Risk: {risk_summary['files_at_risk']}")
    
    # Show detailed assessments
    print(f"\n🔍 Detailed Assessment:")
    for assessment in assessments:
        emoji = {
            'critical': '🔴',
            'high': '🟠',
            'medium': '🟡',
            'low': '🟢'
        }.get(assessment.risk_level, '?')
        
        print(f"\n  {emoji} {assessment.file}")
        print(f"     Risk Level: {assessment.risk_level.upper()}")
        print(f"     Risk Score: {assessment.risk_score:.1f}%")
        print(f"     Bug Probability: {assessment.bug_probability:.1%}")
        
        if assessment.risk_factors:
            print(f"     Risk Factors: {', '.join(assessment.risk_factors)}")
        
        if assessment.recommendations:
            print(f"     Recommendations:")
            for rec in assessment.recommendations[:3]:
                print(f"       • {rec}")
    
    # Generate full report
    print_header("4️⃣  Generating Risk Report")
    report = classifier.generate_report(assessments)
    print(report)
    
    # Save report
    report_file = Path(__file__).parent / "risk_report_demo.txt"
    report_file.write_text(report)
    print(f"📄 Report saved to: {report_file.name}")
    
    # Summary
    print_header("✨ Demo Complete!")
    print(f"""
Generated Files:
  • {test_file.name} - pytest test cases
  • {report_file.name} - Risk assessment report

Next Steps:
  1. Review generated tests: pytest {test_file.name} -v
  2. Review risk report: cat {report_file.name}
  3. Try CLI: python -m src.cli generate --help
  4. Run full tests: pytest tests/ -v

Visit the project for more:
  • README.md - Full documentation
  • EXAMPLES.md - Usage examples
  • tests/ - Unit tests
    """)


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
