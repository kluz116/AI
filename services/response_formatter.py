import locale
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')

class ResponseFormatter:
    
    @staticmethod
    def format_balance_response(account_info: Dict[str, Any]) -> str:
        print('account_info',account_info)
        if not account_info:
            return "I couldn't retrieve the account information. Please try again later."
        
        if account_info.get("success") != "true":
            error_msg = account_info.get("error", "Unknown error")
            return f"I couldn't retrieve the balance for this account. Error: {error_msg}"
        
        account_number = account_info.get("account_id", "Unknown")
        account_name = account_info.get("accountname", "Unknown")
        product_name = account_info.get("product_name", "Unknown")
        status = account_info.get("status", "Unknown")
        OpenedDate = account_info.get("OpenedDate", "Unknown")
        address = account_info.get("address", "Unknown")
        Mobile = account_info.get("Mobile", "Unknown")
        available_balance = float(account_info.get("available_balance", "Unknown"))
        clear_balance = float(account_info.get("clear_balance", "Unknown"))



        # Format balances as UGX currency (removing the default $ symbol and adding UGX)
        formatted_available_balance = locale.currency(available_balance, grouping=True).replace('$', 'UGX ')
        formatted_clear_balance = locale.currency(clear_balance, grouping=True).replace('$', 'UGX ')
        
        response_text = (
            f"Account Information for <b>{account_name}</b> (<b>{account_number}</b>):\n"
            f"Product Name: <b>{product_name}</b>\n"
            f"Status: <b>{status}</b>\n"
            f"OpenedDate: <b>{OpenedDate}</b>\n"
            f"address: <b>{address}</b>\n"
            f"Mobile: <b>{Mobile}</b>\n"
            f"Available Balance: <b>{formatted_available_balance}</b>\n"
            f"Clear Balance: <b>{formatted_clear_balance}</b>"
        )
        
        return response_text
    
    @staticmethod
    def format_no_account_number_response() -> str:
        return "I can help you check an account balance. Please provide the account number you'd like to check."
    
    @staticmethod
    def format_error_response(error_message: str) -> str:
        return f"I apologize, but I encountered an error: {error_message}. Please try again."
    
    @staticmethod
    def format_no_match_response() -> str:
        return "I'm sorry, I couldn't find a specific answer to your question in my knowledge base."