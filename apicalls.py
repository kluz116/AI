import json
import os
import warnings

import requests
import urllib3
from dotenv import load_dotenv

from constants import *
from utility import get_values
from requests import RequestException, HTTPError, Timeout

load_dotenv()  # Load environment variables from .env file

# Suppress only the InsecureRequestWarning
warnings.filterwarnings("ignore", category=urllib3.exceptions.InsecureRequestWarning)




def closeAllSession():
    try:
        # Prepare the payload
        #payload = json.dumps({
            #"ourBranchID": get_values(os.getenv("BRANCH_ID")),
            #"operatorID": get_values(os.getenv("USER_ID"))
        #})

        payload = json.dumps({
            "ourBranchID": "100",
            "operatorID": "AM1361"
        })
        headers = {
            'Content-Type': 'application/json'
        }
        # Make the POST request
        response = requests.request("POST", CloseAllSessions, headers=headers, data=payload)

        # Raise an error for bad responses (4xx or 5xx)
        response.raise_for_status()

        # Try to parse the response as JSON
        res = response.json()
        return res

    except HTTPError as http_err:
        # Handles HTTP errors such as 404 or 500
        print(f"HTTP error occurred: {http_err}")
    except Timeout as timeout_err:
        # Handle request timeout
        print(f"Request timed out: {timeout_err}")
    except RequestException as req_err:
        # Catch any other request-related errors
        print(f"Request error occurred: {req_err}")
    except ValueError as json_err:
        # Handle errors in JSON decoding
        print(f"Error decoding JSON: {json_err}")
    except Exception as err:
        # Catch any other unexpected errors
        print(f"An error occurred: {err}")

    # Return None or an appropriate response if an exception occurs
    return None


def getAccessToken():
    closeAllSession()

    payloads = json.dumps({
        #"userID": get_values(os.getenv("USER_ID")),
       # "password": get_values(os.getenv("PASSWORD")),
        #"branchID": get_values(os.getenv("BRANCH_ID")),
        #"systemID": os.getenv("SYSTEM_ID")
    })

    payload = json.dumps({
        "userID": "AM1361",
        "password": "New@54321",
        "branchID": "100",
        "systemID": "reiry"
    })

    headers = {
        'Content-Type': 'application/json'
    }

    try:
        response = requests.post(login_url, headers=headers, data=payload)
        response.raise_for_status()  # Raises HTTPError for bad responses (4xx, 5xx)
        res = response.json()
        return res.get("accessToken")
    except requests.exceptions.RequestException as e:
        print(f"Request error: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"JSON decoding error: {e}")
        return None
    except KeyError as e:
        print(f"KeyError: {e}. 'accessToken' not found in the response.")
        return None




def getAccountDetails(receiveraccountnumber):
    payload = json.dumps({"AccountID": receiveraccountnumber})


    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {getAccessToken()}'
    }
    try:
        response = requests.request("POST", GetAccountCustomer, headers=headers, data=payload)
        res = response.json()



        if res.get('Status') == '000' and res.get('Message') == 'Success':
            return True

        else:
            return False

    except RequestException as e:
        error_message = f"An error occurred: {str(e)}"
        print(error_message)
        return "error"


def checkAvailableBal(bank_account):
    payload = json.dumps({
        "AccountID": bank_account
    })
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {getAccessToken()}'
    }

    try:
        response = requests.post(GetAccountCustomer, headers=headers, data=payload)
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx and 5xx)

        # Attempt to parse the JSON response
        res = response.json()
    except requests.exceptions.RequestException as e:
        # Handle network-related errors
        return {
            "success": "false",
            "error": "Network error occurred",
            "details": str(e)
        }
    except json.JSONDecodeError:
        # Handle JSON parsing errors
        return {
            "success": "false",
            "error": "Failed to parse JSON response",
            "details": response.text  # Return the raw response text for debugging
        }

    account_details = res.get("AccountDetails", [])
    # Extract required information
    available_balance = account_details[0]["AvailableBalance"]

    return available_balance


def checkAccountStatus(bank_account):
    payload = json.dumps({
        "AccountID": bank_account
    })
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {getAccessToken()}'
    }

    try:
        response = requests.post(GetAccountCustomer, headers=headers, data=payload)
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx and 5xx)

        # Attempt to parse the JSON response
        res = response.json()


    except requests.exceptions.RequestException as e:
        # Handle network-related errors
        return {
            "success": "false",
            "error": "Network error occurred",
            "details": str(e)
        }
    except json.JSONDecodeError:
        # Handle JSON parsing errors
        return {
            "success": "false",
            "error": "Failed to parse JSON response",
            "details": response.text  # Return the raw response text for debugging
        }

    account_details = res.get("AccountDetails", [])
    # Extract required information
    AccountStatusID = account_details[0]["AccountStatusID"]
    print('AccountStatusID :',AccountStatusID)

    return AccountStatusID


def getCustomer_old(bank_account):
    payload = json.dumps({
        "AccountID": bank_account
    })

    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {getAccessToken()}'
    }

    try:
        response = requests.post(GetAccountCustomer, headers=headers, data=payload)
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx and 5xx)

        # Attempt to parse the JSON response
        res = response.json()

        
      

        # Handle missing keys gracefully
        client_details = res.get("ClientDetails", [])
        account_details = res.get("AccountDetails", [])
        account_address = res.get("ClientAddress", [])

        if not client_details or not account_details or not account_address:
            return {
                "success": "false",
                "error": "Sorry, i could not retrieve the information requested for at the moment"
            }

        # Check if arrays are empty or don't have the first element
        if (len(client_details) == 0 or len(account_details) == 0 or len(account_address) == 0):
            return {
                "success": "false",
                "error": "Sorry, i could not retrieve the information requested for at the moment"
            }

        # Extract required information
        try:
            account_id = client_details[0]["AccountID"]
            available_balance = account_details[0]["AvailableBalance"]
            clear_balance = account_details[0]["ClearBalance"]
            accountname = client_details[0]["ClientName"]
            product_name = account_details[0]["ProductName"]
            status = account_details[0]["AccountStatusID"]
            OpenedDate = account_details[0]["OpenedDate"]
            address = account_address[0]["Address1"]
            Mobile = account_address[0]["Mobile"]

            obj = {
                "account_id": account_id,
                "accountname": accountname,
                "available_balance": available_balance,
                "clear_balance": clear_balance,
                "product_name": product_name,
                "status": status,
                "OpenedDate": OpenedDate,
                "address": address,
                "Mobile": Mobile
            }

        

            return {
                "success": "true",
                "account_id": account_id,
                "accountname": accountname,
                "available_balance": available_balance,
                "clear_balance": clear_balance,
                "product_name": product_name,
                "status": status,
                "OpenedDate": OpenedDate,
                "address": address,
                "Mobile": Mobile
            }
        except (KeyError, IndexError) as e:
            # Handle missing keys in the response data
            print(f"Error extracting data: {e}")
            return {
                "success": "false",
                "error": "Sorry, i could not retrieve the information requested for at the moment",
                "details": f"Missing data: {str(e)}"
            }

    except requests.exceptions.RequestException as e:
        # Handle network-related errors
        print(f"Network error: {e}")
        return {
            "success": "false",
            "error": "Network error occurred",
            "details": str(e)
        }
    except json.JSONDecodeError as e:
        # Handle JSON parsing errors
        print(f"JSON decode error: {e}")
        return {
            "success": "false",
            "error": "Failed to parse JSON response",
            "details": response.text  # Return the raw response text for debugging
        }
    except Exception as e:
        # Catch any other unexpected errors
        print(f"Unexpected error in getCustomer: {e}")
        return {
            "success": "false",
            "error": "An unexpected error occurred",
            "details": str(e)
        }



def getCustomer(bank_account):
    payload = json.dumps({
        "AccountID": bank_account
    })

    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {getAccessToken()}'
    }

    try:
        response = requests.post(GetAccountCustomer, headers=headers, data=payload)
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx and 5xx)

        # Attempt to parse the JSON response
        res = response.json()

        # Handle missing keys gracefully
        client_details = res.get("ClientDetails", [])
        account_details = res.get("AccountDetails", [])

        # Check if ClientDetails or AccountDetails are empty
        if not client_details or not account_details:
            return {
                "success": "false",
                "error": "Sorry, i could not retrieve the information requested for at the moment"
            }

        # Access ClientAddress from within ClientDetails
        account_address = client_details[0].get("ClientAddress", [])

        # Check if arrays are empty or don't have the first element
        if len(client_details) == 0 or len(account_details) == 0 or len(account_address) == 0:
            return {
                "success": "false",
                "error": "Sorry, i could not retrieve the information requested for at the moment"
            }

        # Extract required information
        try:
            account_id = client_details[0]["AccountID"]
            available_balance = account_details[0]["AvailableBalance"]
            clear_balance = account_details[0]["ClearBalance"]
            accountname = client_details[0]["ClientName"]
            product_name = account_details[0]["ProductName"]
            status = account_details[0]["AccountStatusID"]
            opened_date = account_details[0]["OpenedDate"]
            address = account_address[0]["Address1"]
            mobile = account_address[0]["Mobile"]

            return {
                "success": "true",
                "account_id": account_id,
                "accountname": accountname,
                "available_balance": available_balance,
                "clear_balance": clear_balance,
                "product_name": product_name,
                "status": status,
                "OpenedDate": opened_date,
                "address": address,
                "Mobile": mobile
            }
        except (KeyError, IndexError) as e:
            # Handle missing keys in the response data
            print(f"Error extracting data: {e}")
            return {
                "success": "false",
                "error": "Sorry, i could not retrieve the information requested for at the moment",
                "details": f"Missing data: {str(e)}"
            }

    except requests.exceptions.RequestException as e:
        # Handle network-related errors
        print(f"Network error: {e}")
        return {
            "success": "false",
            "error": "Network error occurred",
            "details": str(e)
        }
    except json.JSONDecodeError as e:
        # Handle JSON parsing errors
        print(f"JSON decode error: {e}")
        return {
            "success": "false",
            "error": "Failed to parse JSON response",
            "details": response.text  # Return the raw response text for debugging
        }
    except Exception as e:
        # Catch any other unexpected errors
        print(f"Unexpected error in getCustomer: {e}")
        return {
            "success": "false",
            "error": "An unexpected error occurred",
            "details": str(e)
        }