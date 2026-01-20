# Example: Using QA Automation AI

This directory contains practical examples of how to use the QA Automation system.

## Example 1: Analyzing a PR Diff

### Sample Diff File (sample_change.diff)

```diff
--- a/user_auth.py
+++ b/user_auth.py
@@ -1,10 +1,20 @@
+import hashlib
 def login(username, password):
-    # TODO: encrypt password
-    user = db.query("SELECT * FROM users WHERE username = '" + username + "'")
+    # Hash password for security
+    hashed_pwd = hashlib.sha256(password.encode()).hexdigest()
+    
+    # Use parameterized query to prevent SQL injection
+    user = db.query("SELECT * FROM users WHERE username = ? AND password = ?", 
+                    (username, hashed_pwd))
     
     if user:
         return create_session(user)
     return None
```

### Run Analysis

```bash
# Generate tests
python -m src.cli generate --diff examples/sample_change.diff \
    --output examples/test_sample_generated.py

# Assess risk
python -m src.cli assess --diff examples/sample_change.diff --report
```

### Expected Output

```
✅ Generated Test Cases

Total Tests: 8
  - Unit Tests: 2
  - Edge Cases: 3
  - Security Tests: 2
  - Integration Tests: 1

🔍 Risk Assessment for 1 changes:

🟠 user_auth.py
   Risk: HIGH (65.3%)
   Bug Probability: 35.2%
   Factors: password usage, sql keyword
```

---

## Example 2: Parsing Requirements

### Sample Requirements File

Create `requirements.md`:

```markdown
## User Authentication Module

### Functional Requirements
- Users must be able to login with username and password
- Sessions expire after 30 minutes of inactivity
- Users can logout and clear their session
- Failed login attempts are logged

### Security Requirements
- Passwords must be hashed using SHA-256 or better
- SQL queries must use parameterized statements
- Session tokens must be cryptographically secure
- Brute force attacks must be prevented (max 5 attempts)

### Performance Requirements
- Login response must complete within 500ms
- Database queries must use indexed columns
- Session lookup must be O(1) complexity

### Edge Cases
- Handle missing username or password
- Handle very long passwords (>1000 chars)
- Handle special characters in username
- Handle concurrent login attempts
```

### Run

```bash
# Parse and generate tests
python -m src.cli generate --requirements requirements.md \
    --output examples/test_requirements_generated.py

# View results
pytest examples/test_requirements_generated.py -v
```

---

## Example 3: Full Workflow

```python
"""
Complete workflow example: Parse -> Generate -> Assess -> Report
"""

from src.diff_parser import DiffParser
from src.test_generator import TestCaseGenerator
from src.risk_classifier import RiskClassifier

# 1. Parse diff
parser = DiffParser()
with open('changes.diff') as f:
    changes = parser.parse_unified_diff(f.read())

functions = parser.extract_functions_from_diff(changes)
metrics = parser.analyze_change_complexity(changes)

print(f"📊 Found {len(functions)} functions: {functions}")
print(f"📈 Changed {metrics['files_affected']} files, {metrics['lines_changed']} lines")

# 2. Generate tests
generator = TestCaseGenerator()
tests = generator.generate_from_changes(changes, {})
summary = generator.get_summary()

print(f"\n✅ Generated {summary['total_tests']} tests")
for test_type, count in summary.items():
    if test_type != 'total_tests':
        print(f"   - {test_type}: {count}")

# Export tests
test_code = generator.export_pytest_file('test_generated.py')
with open('test_generated.py', 'w') as f:
    f.write(test_code)

# 3. Assess risk
classifier = RiskClassifier()
assessments = classifier.classify_multiple(changes)
risk_summary = classifier.get_risk_summary(assessments)

print(f"\n🔍 Risk Assessment:")
print(f"   Critical: {risk_summary['critical']}")
print(f"   High: {risk_summary['high']}")
print(f"   Average Risk Score: {risk_summary['average_risk_score']:.1f}%")

# 4. Generate report
report = classifier.generate_report(assessments)
print(report)

with open('risk_report.txt', 'w') as f:
    f.write(report)

print("\n✨ Analysis complete! Check test_generated.py and risk_report.txt")
```

---

## Example 4: Integration with CI/CD

### GitHub Actions Example

Add to your workflow:

```yaml
- name: QA Test Generation
  run: |
    python -m src.cli generate --diff ${{ github.event.pull_request.diff_url }} \
        --output tests/test_generated.py
    pytest tests/test_generated.py -v
    
- name: Risk Assessment
  run: |
    python -m src.cli assess --diff ${{ github.event.pull_request.diff_url }} \
        --report > risk_report.txt
    
- name: Upload Report
  uses: actions/upload-artifact@v3
  with:
    name: risk-report
    path: risk_report.txt
```

---

## Example 5: Custom Risk Assessment

```python
"""
Custom risk assessment for specific files
"""

from src.risk_classifier import RiskClassifier
from src.diff_parser import CodeChange

classifier = RiskClassifier()

# High-risk change
critical_change = CodeChange(
    file='database.py',
    old_code='',
    new_code='db.execute(user_query)',
    line_number=42,
    change_type='add'
)

assessment = classifier.assess_change(critical_change)

print(f"File: {assessment.file}")
print(f"Risk Level: {assessment.risk_level.upper()}")
print(f"Risk Score: {assessment.risk_score:.1f}%")
print(f"Bug Probability: {assessment.bug_probability:.1%}")
print(f"\nRecommendations:")
for rec in assessment.recommendations:
    print(f"  {rec}")
```

---

## Running Examples

```bash
# From project root
cd qa-automation-ai-project

# Run all examples
python examples/full_workflow_example.py

# Or use CLI directly
python -m src.cli generate --help
python -m src.cli assess --help
python -m src.cli parse --help
```

---

## Tips for Best Results

1. **Quality Diffs**: Ensure diffs have context lines for accurate parsing
2. **Clear Requirements**: Use consistent formatting for requirement documents
3. **Function Names**: Clear function names help with test generation
4. **Security Keywords**: Mention security concerns explicitly in code/comments
5. **Integration Testing**: Include related functions for integration test generation

---

## Troubleshooting

**Issue**: No tests generated
- **Fix**: Ensure diff contains valid Python function definitions

**Issue**: Risk assessment too high/low
- **Fix**: Check keyword detection in RiskClassifier.RISK_KEYWORDS

**Issue**: CLI command not found
- **Fix**: Run `pip install -e .` from project root

---

**Next Steps**: Integrate this into your PR review process and watch QA automation become your superpower! 🚀
