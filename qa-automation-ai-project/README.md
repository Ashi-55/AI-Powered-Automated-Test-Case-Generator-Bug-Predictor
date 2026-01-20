# 🤖 AI-Powered Automated Test Case Generator & Bug Predictor

**A Professional QA Engineering Tool for Automated Test Generation, Bug Prediction, and Risk Assessment**

This project demonstrates advanced QA automation combined with ML-based risk classification, positioning you for QA Automation + AI engineering roles.

---

## 🎯 Key Features

### 1. **Automated Test Case Generation**
- Reads PR diffs and requirements documents
- Generates unit tests, edge cases, security tests, and integration tests
- Produces pytest-compatible test code
- Smart test pattern recognition

### 2. **ML-Based Risk & Bug Prediction**
- Analyzes code changes for risk indicators
- Detects common vulnerabilities (SQL injection, XSS, path traversal, etc.)
- Calculates bug probability using pattern matching
- Generates actionable recommendations

### 3. **Requirements & Diff Parsing**
- Parses unified diff format (git diffs)
- Extracts requirements from documents
- Analyzes change complexity
- Function-level code analysis

### 4. **CI/CD Integration**
- GitHub Actions workflows
- Automated test execution
- Coverage reporting
- Security scanning (Bandit, Flake8)

---

## 📋 Tech Stack

- **Language**: Python 3.8+
- **Testing**: PyTest, pytest-cov
- **ML**: scikit-learn, numpy, pandas
- **CI/CD**: GitHub Actions
- **Code Quality**: Black, Flake8, Bandit

---

## 🚀 Getting Started

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/qa-automation-ai.git
cd qa-automation-ai

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e .
```

### Quick Start

```bash
# Generate test cases from a diff
qa-generator generate --diff your_changes.diff --output tests/test_generated.py

# Assess risk in code changes
qa-generator assess --diff your_changes.diff --report

# Parse requirements
qa-generator parse --requirements requirements.txt --format requirements
```

---

## 📖 Usage Examples

### 1. Generate Tests from PR Diff

```bash
# Create a sample diff
cat > changes.diff << 'EOF'
--- a/auth.py
+++ b/auth.py
@@ -1,3 +1,5 @@
+def login(username, password):
+    return authenticate(username, password)
 def logout():
     clear_session()
EOF

# Generate tests
qa-generator generate --diff changes.diff --output tests/test_auth_generated.py

# Run generated tests
pytest tests/test_auth_generated.py -v
```

### 2. Assess Code Risk

```bash
# Analyze a diff for security risks
qa-generator assess --diff changes.diff --report

# Output shows:
# - Risk levels (critical/high/medium/low)
# - Bug probability percentages
# - Identified risk factors
# - Testing recommendations
```

### 3. Extract Requirements and Generate Tests

```bash
# Parse requirements
cat > requirements.md << 'EOF'
## Functional Requirements
- Users can login with username and password
- Sessions expire after 30 minutes

## Security Requirements
- Passwords must be encrypted
- SQL injection must be prevented

## Performance Requirements
- Login response time < 500ms
EOF

# Generate tests from requirements
qa-generator generate --requirements requirements.md --output tests/test_requirements.py
```

---

## 🏗️ Project Structure

```
qa-automation-ai-project/
├── src/
│   ├── __init__.py
│   ├── cli.py                 # CLI interface
│   ├── diff_parser.py         # Parse diffs & requirements
│   ├── test_generator.py      # Generate test cases
│   └── risk_classifier.py     # ML-based risk classification
├── tests/
│   └── test_qa_automation.py  # Unit & integration tests
├── .github/workflows/
│   ├── qa-analysis.yml        # Main QA pipeline
│   └── code-quality.yml       # Code quality checks
├── requirements.txt
├── setup.py
└── README.md
```

---

## 🧠 How It Works

### Test Case Generation Pipeline

```
Code Changes (Diff)
    ↓
Extract Functions & Patterns
    ↓
Apply Test Templates
    ├─ Unit Tests
    ├─ Edge Cases
    ├─ Security Tests
    └─ Integration Tests
    ↓
Generate Pytest Code
```

### Risk Assessment Pipeline

```
Code Changes (Diff)
    ↓
Extract Keywords & Patterns
    ↓
Analyze Metrics
    ├─ Risk Keywords
    ├─ Bug Patterns
    ├─ Change Complexity
    └─ File Impact
    ↓
ML Classification
    ↓
Generate Risk Report + Recommendations
```

---

## 🔐 Security Test Types

The system automatically generates tests for:

- **SQL Injection**: Detects SQL query patterns
- **XSS (Cross-Site Scripting)**: Flags script injection risks
- **Path Traversal**: Identifies directory traversal vulnerabilities
- **Authentication**: Tests auth/password handling
- **Input Validation**: Checks input sanitization
- **Buffer Overflow**: Detects unsafe data operations

---

## 📊 Risk Assessment Levels

| Level | Risk Score | Description | Action |
|-------|-----------|-------------|--------|
| 🟢 Low | 0-40 | Safe changes | Basic testing |
| 🟡 Medium | 40-60 | Minor risks | Standard testing |
| 🟠 High | 60-80 | Significant risks | Enhanced testing |
| 🔴 Critical | 80-100 | Severe risks | Security review |

---

## 🔬 API Examples

### DiffParser

```python
from src.diff_parser import DiffParser

parser = DiffParser()

# Parse unified diff
with open('changes.diff') as f:
    changes = parser.parse_unified_diff(f.read())

# Parse requirements
with open('requirements.txt') as f:
    reqs = parser.parse_requirements(f.read())

# Extract functions
functions = parser.extract_functions_from_diff(changes)

# Analyze complexity
metrics = parser.analyze_change_complexity(changes)
```

### TestCaseGenerator

```python
from src.test_generator import TestCaseGenerator

generator = TestCaseGenerator()

# Generate from changes
tests = generator.generate_from_changes(changes, requirements)

# Generate from requirements only
tests = generator.generate_from_requirements(requirements)

# Export to file
code = generator.export_pytest_file('test_output.py')

# Get summary
summary = generator.get_summary()
print(f"Generated {summary['total_tests']} tests")
```

### RiskClassifier

```python
from src.risk_classifier import RiskClassifier

classifier = RiskClassifier()

# Assess single change
assessment = classifier.assess_change(change)
print(f"Risk: {assessment.risk_level}")
print(f"Bug Probability: {assessment.bug_probability:.1%}")

# Classify multiple
assessments = classifier.classify_multiple(changes)

# Get summary
summary = classifier.get_risk_summary(assessments)

# Generate report
report = classifier.generate_report(assessments)
print(report)
```

---

## 🧪 Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test class
pytest tests/test_qa_automation.py::TestRiskClassifier -v

# Run and stop at first failure
pytest tests/ -x

# Run with detailed output
pytest tests/ -vv --tb=long
```

---

## 🔄 GitHub Actions Integration

The project includes two automated workflows:

### 1. QA Analysis Pipeline (`qa-analysis.yml`)
- Runs on: PR events, push to main/develop
- Performs: Test execution, coverage analysis
- Output: Coverage reports, PR comments

### 2. Code Quality Pipeline (`code-quality.yml`)
- Runs: Code formatting checks (Black, isort)
- Lint checks: Flake8
- Security scanning: Bandit
- Artifacts: Security report

**Trigger locally:**
```bash
# Install GitHub CLI
gh workflow run qa-analysis.yml
gh workflow run code-quality.yml
```

---

## 💼 Career Value

This project demonstrates:

✅ **QA Automation Skills**
- Test generation and automation
- PyTest and testing frameworks
- CI/CD integration

✅ **AI/ML Application**
- Pattern recognition
- Risk classification
- Bug prediction

✅ **Software Engineering**
- Code analysis and parsing
- System design and architecture
- CLI tool development

✅ **DevOps**
- GitHub Actions workflows
- Code quality automation
- Coverage tracking

---

## 🎓 Learning Resources

- [PyTest Documentation](https://docs.pytest.org/)
- [scikit-learn Guide](https://scikit-learn.org/stable/)
- [GitHub Actions Docs](https://docs.github.com/en/actions)
- [Git Diff Format](https://git-scm.com/docs/git-diff)

---

## 🤝 Contributing

Contributions welcome! Areas to extend:

- [ ] Support for more diff formats (github, gitlab)
- [ ] Additional ML models (random forest, SVM)
- [ ] Test coverage metrics
- [ ] Integration with more VCS platforms
- [ ] Web dashboard for reports
- [ ] Language-specific generators (Java, C++, Go)

---

## 📄 License

MIT License - see LICENSE file for details

---

## 👤 Author

Created as a demonstration of QA Engineering + AI integration for modern software development.

---

## 📞 Support

For issues or questions:
1. Check GitHub Issues
2. Review documentation above
3. Examine test cases for usage examples

---

**Make your automation visible. Make it valuable. Make it your differentiator.** 🚀
