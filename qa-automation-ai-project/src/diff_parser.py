"""Parse PR diffs and requirements to extract code changes."""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class CodeChange:
    """Represents a code change in a diff."""
    file: str
    old_code: str
    new_code: str
    line_number: int
    change_type: str  # 'add', 'remove', 'modify'
    
    def __repr__(self) -> str:
        return f"CodeChange(file={self.file}, type={self.change_type}, line={self.line_number})"


class DiffParser:
    """Parses GitHub diffs and requirements files."""
    
    @staticmethod
    def parse_unified_diff(diff_content: str) -> List[CodeChange]:
        """
        Parse unified diff format (standard git diff).
        
        Args:
            diff_content: The unified diff content
            
        Returns:
            List of CodeChange objects
        """
        changes = []
        current_file = None
        line_num = 0
        old_code = []
        new_code = []
        
        for line in diff_content.split('\n'):
            # Parse file name
            if line.startswith('+++') or line.startswith('---'):
                if line.startswith('+++'):
                    current_file = line[6:]  # Remove '+++ b/'
                continue
            
            # Track line numbers
            if line.startswith('@@'):
                # Extract line numbers from @@ -old_start,old_count +new_start,new_count @@
                match = re.search(r'\+(\d+)', line)
                if match:
                    line_num = int(match.group(1))
            
            # Parse additions and removals
            elif line.startswith('+') and not line.startswith('+++'):
                new_code.append(line[1:])
                if old_code:
                    changes.append(CodeChange(
                        file=current_file,
                        old_code='\n'.join(old_code),
                        new_code='\n'.join(new_code),
                        line_number=line_num,
                        change_type='modify'
                    ))
                    old_code = []
                    new_code = []
                else:
                    changes.append(CodeChange(
                        file=current_file,
                        old_code='',
                        new_code=line[1:],
                        line_number=line_num,
                        change_type='add'
                    ))
                line_num += 1
                
            elif line.startswith('-') and not line.startswith('---'):
                old_code.append(line[1:])
                
            elif line.startswith(' '):
                line_num += 1
        
        return changes
    
    @staticmethod
    def parse_requirements(requirements_text: str) -> Dict[str, List[str]]:
        """
        Parse requirements document to extract functional requirements.
        
        Args:
            requirements_text: Requirements document content
            
        Returns:
            Dictionary with requirement categories
        """
        requirements = {
            'functional': [],
            'security': [],
            'performance': [],
            'accessibility': [],
            'edge_cases': []
        }
        
        # Extract requirements using keywords
        lines = requirements_text.split('\n')
        current_category = 'functional'
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Category detection
            if 'security' in line.lower():
                current_category = 'security'
            elif 'performance' in line.lower():
                current_category = 'performance'
            elif 'accessibility' in line.lower():
                current_category = 'accessibility'
            elif 'edge case' in line.lower():
                current_category = 'edge_cases'
            elif line.startswith(('-', '*', '•')):
                # Extract requirement
                requirement = line.lstrip('-*• ').strip()
                if requirement:
                    requirements[current_category].append(requirement)
        
        return requirements
    
    @staticmethod
    def extract_functions_from_diff(changes: List[CodeChange]) -> List[str]:
        """
        Extract function names from code changes.
        
        Args:
            changes: List of CodeChange objects
            
        Returns:
            List of function names
        """
        functions = set()
        
        # Python function pattern
        func_pattern = r'def\s+(\w+)\s*\('
        
        for change in changes:
            for code_block in [change.old_code, change.new_code]:
                matches = re.findall(func_pattern, code_block)
                functions.update(matches)
        
        return list(functions)
    
    @staticmethod
    def analyze_change_complexity(changes: List[CodeChange]) -> Dict[str, int]:
        """
        Analyze complexity metrics of changes.
        
        Args:
            changes: List of CodeChange objects
            
        Returns:
            Complexity metrics
        """
        metrics = {
            'total_changes': len(changes),
            'additions': sum(1 for c in changes if c.change_type == 'add'),
            'removals': sum(1 for c in changes if c.change_type == 'remove'),
            'modifications': sum(1 for c in changes if c.change_type == 'modify'),
            'files_affected': len(set(c.file for c in changes)),
            'lines_changed': sum(len(c.new_code.split('\n')) for c in changes)
        }
        
        return metrics
