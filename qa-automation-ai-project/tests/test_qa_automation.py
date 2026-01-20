"""Tests for the QA Automation AI system."""

import pytest
from src.diff_parser import DiffParser, CodeChange
from src.test_generator import TestCaseGenerator
from src.risk_classifier import RiskClassifier


class TestDiffParser:
    """Tests for DiffParser."""
    
    def test_parse_unified_diff(self):
        """Test parsing unified diff format."""
        diff_content = """--- a/test.py
+++ b/test.py
@@ -1,3 +1,4 @@
+def new_function():
 def old_function():
     pass
"""
        parser = DiffParser()
        changes = parser.parse_unified_diff(diff_content)
        
        assert len(changes) > 0
        assert any(c.change_type == 'add' for c in changes)
    
    def test_parse_requirements(self):
        """Test parsing requirements document."""
        requirements_text = """
        - User must be able to login
        - Security: Password must be encrypted
        - Performance: Response time < 1s
        - Accessibility: WCAG 2.1 AA compliance
        """
        
        parser = DiffParser()
        reqs = parser.parse_requirements(requirements_text)
        
        assert len(reqs['functional']) > 0
        assert len(reqs['security']) > 0
        assert len(reqs['performance']) > 0
    
    def test_extract_functions_from_diff(self):
        """Test function extraction."""
        changes = [
            CodeChange(
                file='test.py',
                old_code='def func1(): pass',
                new_code='def func1(): return 42',
                line_number=1,
                change_type='modify'
            ),
            CodeChange(
                file='test.py',
                old_code='',
                new_code='def func2(): pass',
                line_number=5,
                change_type='add'
            )
        ]
        
        parser = DiffParser()
        functions = parser.extract_functions_from_diff(changes)
        
        assert 'func1' in functions
        assert 'func2' in functions
    
    def test_analyze_change_complexity(self):
        """Test complexity analysis."""
        changes = [
            CodeChange('a.py', 'old', 'new', 1, 'add'),
            CodeChange('b.py', 'old', 'new', 2, 'modify'),
            CodeChange('c.py', 'old', '', 3, 'remove'),
        ]
        
        parser = DiffParser()
        metrics = parser.analyze_change_complexity(changes)
        
        assert metrics['total_changes'] == 3
        assert metrics['files_affected'] == 3
        assert metrics['additions'] == 1


class TestTestCaseGenerator:
    """Tests for TestCaseGenerator."""
    
    def test_generate_from_changes(self):
        """Test test case generation from changes."""
        changes = [
            CodeChange(
                file='auth.py',
                old_code='def login(): pass',
                new_code='def login(user): return user.authenticate()',
                line_number=1,
                change_type='modify'
            )
        ]
        
        generator = TestCaseGenerator()
        tests = generator.generate_from_changes(changes, {})
        
        assert len(tests) > 0
        assert any('login' in t.name for t in tests)
    
    def test_generate_from_requirements(self):
        """Test test case generation from requirements."""
        requirements = {
            'functional': ['User login', 'User logout'],
            'security': ['Password encryption'],
            'performance': ['Fast response'],
        }
        
        generator = TestCaseGenerator()
        tests = generator.generate_from_requirements(requirements)
        
        assert len(tests) > 0
        assert any(t.test_type == 'security' for t in tests)
    
    def test_export_pytest_file(self):
        """Test pytest file export."""
        generator = TestCaseGenerator()
        generator.generate_from_requirements({
            'functional': ['Test feature']
        })
        
        output = generator.export_pytest_file('test_generated.py')
        
        assert 'def test_' in output
        assert 'pytest' in output
        assert 'import' in output
    
    def test_get_summary(self):
        """Test summary generation."""
        changes = [
            CodeChange('test.py', 'old', 'new', 1, 'modify')
        ]
        
        generator = TestCaseGenerator()
        generator.generate_from_changes(changes, {})
        summary = generator.get_summary()
        
        assert 'total_tests' in summary
        assert summary['total_tests'] > 0


class TestRiskClassifier:
    """Tests for RiskClassifier."""
    
    def test_assess_change_low_risk(self):
        """Test low risk change assessment."""
        change = CodeChange(
            file='utils.py',
            old_code='# comment',
            new_code='# updated comment',
            line_number=1,
            change_type='modify'
        )
        
        classifier = RiskClassifier()
        assessment = classifier.assess_change(change)
        
        assert assessment.file == 'utils.py'
        assert assessment.risk_score >= 0
        assert assessment.risk_score <= 100
    
    def test_assess_change_high_risk(self):
        """Test high risk change assessment."""
        change = CodeChange(
            file='auth.py',
            old_code='',
            new_code='password = input()\nquery = "SELECT * FROM users WHERE pwd = " + password',
            line_number=1,
            change_type='add'
        )
        
        classifier = RiskClassifier()
        assessment = classifier.assess_change(change)
        
        assert assessment.risk_level in ['high', 'critical']
        assert assessment.risk_score > 40
        assert len(assessment.risk_factors) > 0
    
    def test_detect_sql_injection(self):
        """Test SQL injection detection."""
        change = CodeChange(
            file='db.py',
            old_code='',
            new_code="query = f\"SELECT * FROM users WHERE id = {user_input}\"",
            line_number=1,
            change_type='add'
        )
        
        classifier = RiskClassifier()
        assessment = classifier.assess_change(change)
        
        assert assessment.bug_probability > 0
    
    def test_classify_multiple(self):
        """Test classifying multiple changes."""
        changes = [
            CodeChange('a.py', 'old', 'new', 1, 'modify'),
            CodeChange('b.py', 'old', 'new', 2, 'modify'),
        ]
        
        classifier = RiskClassifier()
        assessments = classifier.classify_multiple(changes)
        
        assert len(assessments) == 2
    
    def test_get_risk_summary(self):
        """Test risk summary generation."""
        changes = [
            CodeChange('a.py', '', 'delete from users', 1, 'add'),
            CodeChange('b.py', 'old', 'new', 2, 'modify'),
        ]
        
        classifier = RiskClassifier()
        assessments = classifier.classify_multiple(changes)
        summary = classifier.get_risk_summary(assessments)
        
        assert 'total_changes' in summary
        assert 'average_risk_score' in summary
        assert summary['total_changes'] == 2
    
    def test_generate_report(self):
        """Test report generation."""
        changes = [
            CodeChange('test.py', '', 'password = input()', 1, 'add'),
        ]
        
        classifier = RiskClassifier()
        assessments = classifier.classify_multiple(changes)
        report = classifier.generate_report(assessments)
        
        assert 'SUMMARY' in report
        assert 'FINDINGS' in report
        assert len(report) > 0


class TestIntegration:
    """Integration tests."""
    
    def test_full_workflow(self):
        """Test complete workflow: diff -> tests -> risk."""
        # Create sample change
        changes = [
            CodeChange(
                file='auth.py',
                old_code='def login(): pass',
                new_code='def login(user, pwd): return authenticate(user, pwd)',
                line_number=1,
                change_type='modify'
            )
        ]
        
        # Generate tests
        generator = TestCaseGenerator()
        tests = generator.generate_from_changes(changes, {})
        assert len(tests) > 0
        
        # Assess risk
        classifier = RiskClassifier()
        assessments = classifier.classify_multiple(changes)
        assert len(assessments) > 0
        
        # Verify integration
        assert assessments[0].risk_level is not None
        assert len(assessments[0].risk_factors) >= 0


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
