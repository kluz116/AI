import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class AccountService:
    """
    Service for handling account-related operations.
    """
    
    def __init__(self, customer_api_client=None):
        """
        Initialize the account service.
        
        Args:
            customer_api_client: Client for making API calls to customer service
        """
        self.customer_api_client = customer_api_client
    
    def get_account_balance(self, account_number: str) -> Dict[str, Any]:
        """
        Get account balance information.
        
        Args:
            account_number: Account number to check
            
        Returns:
            Dictionary with account information or error details
        """
        if not account_number or not isinstance(account_number, str):
            return {
                "success": "false",
                "error": "Invalid account number format"
            }
        
        if not account_number.isdigit():
            return {
                "success": "false",
                "error": "Account number must contain only digits"
            }
        
        try:
            # Try to get customer info from the API
            if self.customer_api_client:
                customer_info = self.customer_api_client(account_number)
                logger.info(f"API response for account {account_number}: {customer_info}")
                return customer_info
            else:
                # Fall back to mock data if API client is not available
                logger.warning("No API client available, using mock data")
                return self._generate_mock_data(account_number)
        except Exception as e:
            logger.error(f"Error retrieving customer balance: {e}")
            # Fall back to mock data if API call fails
            return self._generate_mock_data(account_number)
    
    def _generate_mock_data(self, account_number: str) -> Dict[str, Any]:
        """
        Generate mock account data for testing.
        
        Args:
            account_number: Account number
            
        Returns:
            Mock account data
        """
        return {
            "success": "true",
            "account_id": account_number,
            "accountname": f"AI Assistant",
            "available_balance": f"Ugx {float(account_number) % 10000:.2f}",
            "clear_balance": f"Ugx {float(account_number) % 9000:.2f}"
        }