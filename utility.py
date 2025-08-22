import json
from base64 import b64decode

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


def custom_exception_handler(exc, context):
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)

    # Modify the AuthenticationFailed response to include a status code
    if isinstance(exc, AuthenticationFailed) and response is not None:
        response.data = {
            "success": False,
            "status_code": response.status_code,
            "description": "Invalid username or password."
        }

    return response


def getProductID(number):
    number_str = str(number)
    extracted_digits = number_str[3:6]
    extracted_number = int(extracted_digits)

    return extracted_number


def getOurBranchID(number):
    number_str = str(number)
    extracted_digits = number_str[0:3]
    extracted_number = int(extracted_digits)

    return extracted_number


def getMessage(res):
    results_json_str = res['responseValue'][0]['results']
    results_dict = json.loads(results_json_str)
    message = results_dict['Message']
    return message


def getbatchID(res):
    results_json_str = res['responseValue'][0]['results']
    results_dict = json.loads(results_json_str)
    trx_status_json_str = results_dict['TrxStatus']
    trx_status_dict = json.loads(trx_status_json_str)
    trx_batch_id = trx_status_dict['TrxBatchID']
    return trx_batch_id


SECRET_KEY = '1b1d3e2b494c10e5ae908552b64435ae'
key = SECRET_KEY.encode('utf-8')


def get_values(encrypted_value):
    # Decode the base64 encoded string
    encrypted_value = b64decode(encrypted_value)
    iv = encrypted_value[:16]  # Extract the IV
    encrypted_data = encrypted_value[16:]

    # Initialize the cipher for decryption
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()

    # Decrypt the data
    decrypted_padded = decryptor.update(encrypted_data) + decryptor.finalize()

    # Remove padding
    unpadder = padding.PKCS7(128).unpadder()
    decry_data = unpadder.update(decrypted_padded) + unpadder.finalize()

    return decry_data.decode('utf-8')


def getMessage(res):
    #results_json_str = res['responseValue'][0]['results']
    results_json_str = res.get('responseValue', [{}])[0].get('results', None)

    results_dict = json.loads(results_json_str)
    message = results_dict['Message']
    return message


def getMessage2(response):
    message = response['table1'][0]['results']
    parsed_message = json.loads(message)
    message_value = parsed_message['Message']
    return message_value


def getMessageDB2(response):
    message = response['table1'][0]['results']
    parsed_message = json.loads(message)
    message_value = parsed_message['MessageID']
    return message_value


def getSystemMessage(res):
    results_json_str = res['responseValue'][0]['results']
    results_dict = json.loads(results_json_str)
    message = results_dict['SystemMessage']
    return message


def getSystemMessage2(res):
    results_json_str = res['table1'][0]['results']
    results_dict = json.loads(results_json_str)
    message = results_dict['SystemMessage']
    return message


def getMessageDB(res):
    results_json_str = res['responseValue'][0]['results']
    results_dict = json.loads(results_json_str)
    message = results_dict['SystemMessage']
    return message


def getMessageDB3(res):
    results_json_str = res['responseValue'][0]['results']
    results_dict = json.loads(results_json_str)
    message = results_dict['DBErrorMessage']
    return message


def getbatchID(res):
    results_json_str = res['responseValue'][0]['results']
    results_dict = json.loads(results_json_str)
    trx_status_json_str = results_dict['TrxStatus']
    trx_status_dict = json.loads(trx_status_json_str)
    trx_batch_id = trx_status_dict['TrxBatchID']
    return trx_batch_id


def getbatchID2(response):
    message = response['table1'][0]['results']
    parsed_message = json.loads(message)
    message_value = parsed_message['Message']
    trx_status = parsed_message['TrxStatus']
    parsed_trx_status = json.loads(trx_status)
    trxBatchID = parsed_trx_status['TrxBatchID']
    return trxBatchID


def getSerialID(res):
    results_json_str = res['responseValue'][0]['results']
    results_dict = json.loads(results_json_str)
    trx_status_json_str = results_dict['TrxStatus']
    trx_status_dict = json.loads(trx_status_json_str)
    trx_Serial_id = trx_status_dict['SerialID']
    return trx_Serial_id


def getSerialID2(response):
    message = response['table1'][0]['results']
    parsed_message = json.loads(message)
    message_value = parsed_message['Message']
    trx_status = parsed_message['TrxStatus']
    parsed_trx_status = json.loads(trx_status)
    serialID = parsed_trx_status['SerialID']
    return serialID
