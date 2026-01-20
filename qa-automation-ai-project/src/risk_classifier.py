"""ML-based risk classification for code changes and bug prediction."""

import re
import numpy as np
from typing import List, Dict, Tuple
from dataclasses import dataclass
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.preprocessing import StandardScaler
from src.diff_parser import CodeChange


@dataclass
class RiskAssessment:
    """Risk assessment result for a code change."""
    file: str
    risk_level: str  # 'low', 'medium', 'high', 'critical'
    risk_score: float  # 0-100
    risk_factors: List[str]
    bug_probability: float  # 0-1
    recommendations: List[str]
    
    def __repr__(self) -> str:
        return f"RiskAssessment(file={self.file}, level={self.risk_level}, score={self.risk_score:.1f}%)"


class RiskClassifier:
    """Predicts risk levels and bug probability using ML."""
    
    # Risk factor keywords
    RISK_KEYWORDS = {
        'critical': ['delete', 'drop', 'execute', 'eval', 'exec', 'remove', 'truncate'],
        'high': ['password', 'token', 'key', 'secret', 'auth', 'sql', 'query', 'shell'],
        'medium': ['database', 'file', 'network', 'thread', 'process', 'loop', 'recursion'],
        'low': ['log', 'comment', 'import', 'constant', 'print']
    }
    
    # Bug patterns (from common vulnerabilities)
    BUG_PATTERNS = {
        'null_pointer': r'\..*\(None\)|None\s*\[|None\s*\.',
        'sql_injection': r"query\s*=.*f['\"]|'.*{.*}'|format\(.*input",
        'path_traversal': r'\.\./|\.\\\|os\.path\s*join.*\.\.',
        'race_condition': r'read.*write|write.*read|concurrent|threading',
        'buffer_overflow': r'fixed\s*size|buffer\[|array\[.*\]',
        'type_mismatch': r'int\(.*str|str\(.*int|type\(.*!=',
        'logic_error': r'if.*else.*if|or\s+True|and\s+False',
        'resource_leak': r'open\(|\.connect\(|\.create\(.*without.*close',
    }
    
    def __init__(self):
        self.model = None
        self.vectorizer = TfidfVectorizer(max_features=100)
        self.scaler = StandardScaler()
        self._train_default_model()
    
    def _train_default_model(self) -> None:
        """Train on default risky code patterns."""
        training_data = [
            "DELETE FROM users WHERE id = 1",
            "password = input()",
            "exec(user_input)",
            "os.system(command)",
            "SQL query injection",
            "import random; secret = random.randint(1, 100)",
            "for loop in range(1000000):",
            "print('hello world')",
            "x = 5  # constant value",
            "subprocess.call(shell_command)",
        ]
        
        training_labels = [1, 1, 1, 1, 1, 0, 0, 0, 0, 1]  # 1=risky, 0=safe
        
        try:
            X = self.vectorizer.fit_transform(training_data)
            self.model = MultinomialNB()
            self.model.fit(X, training_labels)
        except Exception as e:
            print(f"Warning: Could not train model: {e}")
    
    def assess_change(self, change: CodeChange) -> RiskAssessment:
        """
        Assess risk level of a code change.
        
        Args:
            change: CodeChange object
            
        Returns:
            RiskAssessment result
        """
        risk_factors = []
        risk_score = 0.0
        
        # Analyze code for risk keywords
        code = change.old_code + change.new_code
        
        for level, keywords in self.RISK_KEYWORDS.items():
            for keyword in keywords:
                if re.search(r'\b' + keyword + r'\b', code, re.IGNORECASE):
                    risk_factors.append(f"{keyword} usage")
                    level_score = {'critical': 40, 'high': 30, 'medium': 20, 'low': 10}
                    risk_score += level_score[level]
        
        # Detect bug patterns
        bug_probability = self._calculate_bug_probability(code)
        
        # Analyze change complexity
        change_metrics = self._analyze_change_metrics(change)
        risk_score += change_metrics['complexity_score']
        
        # Normalize score
        risk_score = min(100, risk_score)
        
        # Determine risk level
        if risk_score >= 80:
            risk_level = 'critical'
        elif risk_score >= 60:
            risk_level = 'high'
        elif risk_score >= 40:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        # Generate recommendations
        recommendations = self._generate_recommendations(risk_factors, risk_level)
        
        return RiskAssessment(
            file=change.file,
            risk_level=risk_level,
            risk_score=risk_score,
            risk_factors=list(set(risk_factors)),
            bug_probability=bug_probability,
            recommendations=recommendations
        )
    
    def _calculate_bug_probability(self, code: str) -> float:
        """
        Calculate probability of bugs in code using patterns.
        
        Args:
            code: Code content
            
        Returns:
            Bug probability (0-1)
        """
        bug_matches = 0
        
        for pattern_name, pattern in self.BUG_PATTERNS.items():
            if re.search(pattern, code, re.IGNORECASE):
                bug_matches += 1
        
        # Normalize
        probability = min(1.0, bug_matches / len(self.BUG_PATTERNS))
        
        return probability
    
    def _analyze_change_metrics(self, change: CodeChange) -> Dict[str, float]:
        """Analyze metrics of code change for complexity."""
        metrics = {
            'lines_changed': len(change.new_code.split('\n')),
            'complexity_score': 0.0
        }
        
        # Score based on change size
        if metrics['lines_changed'] > 100:
            metrics['complexity_score'] = 25
        elif metrics['lines_changed'] > 50:
            metrics['complexity_score'] = 15
        elif metrics['lines_changed'] > 20:
            metrics['complexity_score'] = 10
        else:
            metrics['complexity_score'] = 5
        
        # Score based on change type
        if change.change_type == 'remove':
            metrics['complexity_score'] *= 1.2  # Removals are riskier
        elif change.change_type == 'add':
            metrics['complexity_score'] *= 1.1
        
        return metrics
    
    def _generate_recommendations(self, risk_factors: List[str], level: str) -> List[str]:
        """Generate testing recommendations."""
        recommendations = []
        
        if level == 'critical':
            recommendations.extend([
                "🔴 CRITICAL: Requires comprehensive security review",
                "Add security testing (SQL injection, auth, input validation)",
                "Perform manual code review by senior engineer",
                "Run static analysis tools (bandit, pylint)",
                "Add monitoring and logging"
            ])
        elif level == 'high':
            recommendations.extend([
                "🟠 HIGH: Enhanced testing required",
                "Add unit tests for all code paths",
                "Include edge case and boundary tests",
                "Review for common vulnerabilities"
            ])
        elif level == 'medium':
            recommendations.extend([
                "🟡 MEDIUM: Standard testing required",
                "Add unit tests",
                "Include basic edge cases"
            ])
        else:
            recommendations.extend([
                "🟢 LOW: Standard testing sufficient",
                "Add basic unit tests"
            ])
        
        if 'loop' in str(risk_factors) or 'recursion' in str(risk_factors):
            recommendations.append("Add performance tests for loops/recursion")
        
        if 'password' in str(risk_factors) or 'token' in str(risk_factors):
            recommendations.append("Add encryption and secure storage tests")
        
        return recommendations
    
    def classify_multiple(self, changes: List[CodeChange]) -> List[RiskAssessment]:
        """
        Classify multiple code changes.
        
        Args:
            changes: List of CodeChange objects
            
        Returns:
            List of RiskAssessment results
        """
        return [self.assess_change(change) for change in changes]
    
    def get_risk_summary(self, assessments: List[RiskAssessment]) -> Dict[str, any]:
        """
        Get summary of risk assessments.
        
        Args:
            assessments: List of RiskAssessment results
            
        Returns:
            Summary dictionary
        """
        return {
            'total_changes': len(assessments),
            'critical': sum(1 for a in assessments if a.risk_level == 'critical'),
            'high': sum(1 for a in assessments if a.risk_level == 'high'),
            'medium': sum(1 for a in assessments if a.risk_level == 'medium'),
            'low': sum(1 for a in assessments if a.risk_level == 'low'),
            'average_risk_score': np.mean([a.risk_score for a in assessments]),
            'average_bug_probability': np.mean([a.bug_probability for a in assessments]),
            'files_at_risk': len([a for a in assessments if a.risk_level in ['high', 'critical']])
        }
    
    def generate_report(self, assessments: List[RiskAssessment]) -> str:
        """
        Generate a detailed risk report.
        
        Args:
            assessments: List of RiskAssessment results
            
        Returns:
            Formatted report string
        """
        summary = self.get_risk_summary(assessments)
        
        report = f"""
╔════════════════════════════════════════════════════════════╗
║          AI-POWERED RISK ASSESSMENT REPORT                ║
╚════════════════════════════════════════════════════════════╝

SUMMARY
───────────────────────────────────────────────────────────
Total Changes Analyzed: {summary['total_changes']}
Critical Risk: {summary['critical']}
High Risk: {summary['high']}
Medium Risk: {summary['medium']}
Low Risk: {summary['low']}

Average Risk Score: {summary['average_risk_score']:.1f}%
Average Bug Probability: {summary['average_bug_probability']:.1%}
Files at Risk (High/Critical): {summary['files_at_risk']}

DETAILED FINDINGS
───────────────────────────────────────────────────────────
"""
        
        # Sort by risk score descending
        sorted_assessments = sorted(assessments, key=lambda a: a.risk_score, reverse=True)
        
        for assessment in sorted_assessments[:10]:  # Top 10 risky changes
            report += f"""
FILE: {assessment.file}
Risk Level: {assessment.risk_level.upper()} ({assessment.risk_score:.1f}%)
Bug Probability: {assessment.bug_probability:.1%}
Risk Factors: {', '.join(assessment.risk_factors) if assessment.risk_factors else 'None identified'}

Recommendations:
"""
            for rec in assessment.recommendations:
                report += f"  • {rec}\n"
        
        report += "\n" + "═" * 60 + "\n"
        
        return report
