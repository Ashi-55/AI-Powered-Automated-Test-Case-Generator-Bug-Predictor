"""AI-powered test case generation based on code changes and requirements."""

import re
from typing import List, Dict, Tuple
from dataclasses import dataclass
from src.diff_parser import CodeChange, DiffParser


@dataclass
class TestCase:
    """Represents a generated test case."""
    name: str
    test_type: str  # 'unit', 'integration', 'edge_case', 'security'
    function_name: str
    input_data: Dict
    expected_output: str
    assertions: List[str]
    description: str
    
    def to_pytest_format(self) -> str:
        """Convert to pytest test case."""
        assertions_code = '\n    '.join(self.assertions)
        return f"""def test_{self.name}():
    \"\"\"
    Test: {self.description}
    Type: {self.test_type}
    \"\"\"
    # Arrange
    input_data = {repr(self.input_data)}
    
    # Act
    result = {self.function_name}(**input_data)
    
    # Assert
    {assertions_code}
"""


class TestCaseGenerator:
    """Generates test cases using AI patterns."""
    
    # Common test patterns
    TEST_PATTERNS = {
        'null_check': {
            'description': 'Test handling of null/None values',
            'template': "assert {func}(None) raises TypeError",
            'assertions': ['assert result is not None', 'assert isinstance(result, expected_type)']
        },
        'boundary': {
            'description': 'Test boundary conditions',
            'inputs': [0, 1, -1, float('inf'), float('-inf')],
        },
        'type_validation': {
            'description': 'Test input type validation',
            'inputs': ['string', 123, 45.6, [], {}],
        },
        'empty_input': {
            'description': 'Test with empty inputs',
            'inputs': ['', [], {}, None],
        },
        'large_input': {
            'description': 'Test with large datasets',
            'inputs': ['x' * 10000, list(range(10000))],
        }
    }
    
    def __init__(self):
        self.generated_tests: List[TestCase] = []
    
    def generate_from_changes(self, changes: List[CodeChange], requirements: Dict[str, List[str]]) -> List[TestCase]:
        """
        Generate test cases from code changes and requirements.
        
        Args:
            changes: List of code changes from diff
            requirements: Requirements dictionary
            
        Returns:
            List of generated test cases
        """
        self.generated_tests = []
        
        # Extract function names
        parser = DiffParser()
        functions = parser.extract_functions_from_diff(changes)
        
        # Generate tests for each function
        for func in functions:
            # Generate unit tests
            self._generate_unit_tests(func, changes)
            
            # Generate edge case tests
            self._generate_edge_case_tests(func)
            
            # Generate security tests if needed
            if self._requires_security_testing(func, changes):
                self._generate_security_tests(func)
        
        # Generate integration tests
        if len(functions) > 1:
            self._generate_integration_tests(functions)
        
        return self.generated_tests
    
    def _generate_unit_tests(self, func_name: str, changes: List[CodeChange]) -> None:
        """Generate unit tests for a function."""
        # Test basic functionality
        test = TestCase(
            name=f"{func_name}_basic",
            test_type="unit",
            function_name=func_name,
            input_data={'test_input': 'valid_data'},
            expected_output='success',
            assertions=[
                'assert result is not None',
                'assert len(result) > 0'
            ],
            description=f"Test basic functionality of {func_name}"
        )
        self.generated_tests.append(test)
        
        # Test with valid inputs
        test = TestCase(
            name=f"{func_name}_valid_inputs",
            test_type="unit",
            function_name=func_name,
            input_data={'value': 42, 'name': 'test'},
            expected_output='processed',
            assertions=[
                'assert isinstance(result, (int, dict, list))',
                'assert result is not None'
            ],
            description=f"Test {func_name} with valid inputs"
        )
        self.generated_tests.append(test)
    
    def _generate_edge_case_tests(self, func_name: str) -> None:
        """Generate edge case tests."""
        edge_cases = [
            {
                'name': f"{func_name}_empty",
                'input': {},
                'description': f"Test {func_name} with empty input"
            },
            {
                'name': f"{func_name}_null",
                'input': {'value': None},
                'description': f"Test {func_name} with null value"
            },
            {
                'name': f"{func_name}_boundary",
                'input': {'value': 0, 'limit': 1},
                'description': f"Test {func_name} with boundary values"
            }
        ]
        
        for case in edge_cases:
            test = TestCase(
                name=case['name'],
                test_type="edge_case",
                function_name=func_name,
                input_data=case['input'],
                expected_output='handled',
                assertions=['assert result is not None'],
                description=case['description']
            )
            self.generated_tests.append(test)
    
    def _generate_security_tests(self, func_name: str) -> None:
        """Generate security-related tests."""
        security_tests = [
            {
                'name': f"{func_name}_sql_injection",
                'input': {'query': "'; DROP TABLE users; --"},
                'description': f"Test {func_name} against SQL injection"
            },
            {
                'name': f"{func_name}_xss_prevention",
                'input': {'data': '<script>alert("xss")</script>'},
                'description': f"Test {func_name} XSS prevention"
            },
            {
                'name': f"{func_name}_input_sanitization",
                'input': {'data': '../../../etc/passwd'},
                'description': f"Test {func_name} path traversal prevention"
            }
        ]
        
        for test_case in security_tests:
            test = TestCase(
                name=test_case['name'],
                test_type="security",
                function_name=func_name,
                input_data=test_case['input'],
                expected_output='sanitized',
                assertions=['assert result is not None', 'assert "DROP" not in str(result)'],
                description=test_case['description']
            )
            self.generated_tests.append(test)
    
    def _generate_integration_tests(self, functions: List[str]) -> None:
        """Generate integration tests for multiple functions."""
        test = TestCase(
            name="integration_workflow",
            test_type="integration",
            function_name=f"{functions[0]}_then_{functions[-1] if len(functions) > 1 else functions[0]}",
            input_data={'initial_data': 'test'},
            expected_output='integrated',
            assertions=[
                'assert result is not None',
                'assert len(result) >= 0'
            ],
            description=f"Integration test for {', '.join(functions)}"
        )
        self.generated_tests.append(test)
    
    def _requires_security_testing(self, func_name: str, changes: List[CodeChange]) -> bool:
        """Check if function requires security testing."""
        security_keywords = ['auth', 'password', 'login', 'token', 'query', 'sql', 'request', 'data']
        
        for change in changes:
            code = (change.old_code + change.new_code).lower()
            if any(keyword in code for keyword in security_keywords):
                return True
        
        return False
    
    def generate_from_requirements(self, requirements: Dict[str, List[str]]) -> List[TestCase]:
        """
        Generate test cases directly from requirements.
        
        Args:
            requirements: Requirements dictionary
            
        Returns:
            List of generated test cases
        """
        self.generated_tests = []
        
        # Generate tests for each requirement
        for category, reqs in requirements.items():
            for idx, req in enumerate(reqs):
                test = TestCase(
                    name=f"{category}_test_{idx}",
                    test_type=category,
                    function_name="test_function",
                    input_data={'requirement': req},
                    expected_output='satisfied',
                    assertions=['assert True'],  # Placeholder
                    description=f"Test requirement: {req}"
                )
                self.generated_tests.append(test)
        
        return self.generated_tests
    
    def export_pytest_file(self, filename: str) -> str:
        """
        Export test cases as a pytest file.
        
        Args:
            filename: Output filename
            
        Returns:
            Generated pytest code
        """
        header = '''"""
Auto-generated test cases by AI Test Generator.
Generated from PR diffs and requirements.
"""

import pytest


'''
        
        body = '\n\n'.join(test.to_pytest_format() for test in self.generated_tests)
        
        footer = f'''

# Test execution: pytest {filename} -v --cov
# For HTML report: pytest {filename} --html=report.html
'''
        
        return header + body + footer
    
    def get_summary(self) -> Dict[str, int]:
        """Get summary of generated tests."""
        return {
            'total_tests': len(self.generated_tests),
            'unit_tests': sum(1 for t in self.generated_tests if t.test_type == 'unit'),
            'edge_case_tests': sum(1 for t in self.generated_tests if t.test_type == 'edge_case'),
            'security_tests': sum(1 for t in self.generated_tests if t.test_type == 'security'),
            'integration_tests': sum(1 for t in self.generated_tests if t.test_type == 'integration'),
        }
