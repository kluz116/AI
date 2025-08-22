import re
import logging
from typing import Tuple, Optional, Dict, Any, List

logger = logging.getLogger(__name__)

class IntentDetector:

    
    def __init__(self, intent_threshold: float = 0.2):
        self.intent_threshold = intent_threshold
        self.balance_keywords = ['balance', 'amount', 'money', 'funds', 'how much','account','customer']
        self.balance_patterns = [
            # Direct format like "account balance 206209005703"
            r'(?i).*account\s+balance\s+(\d+)',
            r'(?i).*balance\s+(\d+)',
            r'(?i).*account\s+(\d+)',
            # Standard formats
            r'(?i).*balance.*account.*(\d+)',
            r'(?i).*account.*(\d+).*balance',
            r'(?i).*balance.*for.*account.*(\d+)',
            r'(?i).*customer.*balance.*(\d+)',
            r'(?i).*balance.*customer.*(\d+)',
            r'(?i).*what.*balance.*(\d+)',
            r'(?i).*how much.*account.*(\d+)',
            r'(?i).*share.*balance.*(\d+)',
            r'(?i).*get.*balance.*(\d+)',
            r'(?i).*check.*balance.*(\d+)'
        ]
    
    def detect_balance_intent(self, prompt: str) -> Tuple[bool, Optional[str]]:
        # Check for balance intent using keyword matching
        balance_intent = self._check_balance_intent(prompt)
        
        # Extract account number if present
        account_number = self._extract_account_number(prompt, balance_intent)
        
        # Log the results
        if balance_intent:
            logger.info(f"Balance intent detected in prompt: '{prompt}'")
            if account_number:
                logger.info(f"Extracted account number: {account_number}")
            else:
                logger.info("No account number found in the prompt")
        
        return balance_intent, account_number
    
    def _check_balance_intent(self, prompt: str) -> bool:
 
        # Direct keyword check
        return any(keyword.lower() in prompt.lower() for keyword in self.balance_keywords)
    
    def _extract_account_number(self, prompt: str, balance_intent: bool) -> Optional[str]:
   
        account_number = None
        
        # First try to extract using the patterns
        for pattern in self.balance_patterns:
            match = re.search(pattern, prompt)
            if match and match.groups():
                account_number = match.group(1)
                break
        
        # If no account number found but intent is about balance, look for any number in the prompt
        if balance_intent and not account_number:
            # Look for numbers with at least 6 digits (likely account numbers)
            number_match = re.search(r'(\d{6,})', prompt)
            if number_match:
                account_number = number_match.group(1)
            else:
                # If no long number found, try any number
                number_match = re.search(r'(\d+)', prompt)
                if number_match:
                    account_number = number_match.group(1)
        
        return account_number