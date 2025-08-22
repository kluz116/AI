import logging
import traceback
from datetime import datetime

from flask import Flask, request, render_template, flash, get_flashed_messages, jsonify

from apicalls import getCustomer
from config import Config
from services.account_service import AccountService
from services.intent_detection import IntentDetector
from services.response_formatter import ResponseFormatter
from utils.vector_memory_utils import TextMemoryEnhancer

# Define training data path
TRAINING_FILE_PATH = "musembya_conversation.txt"

# Configure logging
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("app.log")
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config.from_object(Config)

# Initialize TextMemoryEnhancer
try:
    memory = TextMemoryEnhancer(
        training_file_path=TRAINING_FILE_PATH
    )
    stats = memory.get_collection_stats()
    logger.info(f"Initialized TextMemoryEnhancer with stats: {stats}")
except Exception as e:
    logger.error(f"Failed to initialize TextMemoryEnhancer: {e}")
    logger.error(traceback.format_exc())
    # Create a dummy memory object as fallback
    memory = type('DummyMemory', (), {
        'find_best_match': lambda self, query, threshold=0.5, top_k=1: None,
        'get_collection_stats': lambda self: {'count': 0, 'error': 'Using dummy memory enhancer'},
        'enhance_prompt': lambda self, prompt, tokenizer=None, max_length=512: prompt,
        'enhance_generation': lambda self, prompt, generated_text, model_output: generated_text
    })()
    logger.info("Created dummy memory enhancer as fallback")


# Initialize services
try:
    intent_detector = IntentDetector(intent_threshold=0.2)
except Exception as e:
    logger.error(f"Failed to initialize IntentDetector: {e}")
    logger.error(traceback.format_exc())
    # Create a simple intent detector that will always return no intent
    intent_detector = type('DummyIntentDetector', (), {
        'detect_balance_intent': lambda self, query: (False, None)
    })()
    logger.info("Created dummy intent detector as fallback")

account_service = AccountService(customer_api_client=getCustomer)
response_formatter = ResponseFormatter()


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template(
            "index.html",
            generated_text="",
            prompt="",
            flash_messages=get_flashed_messages(with_categories=True),
            now=datetime.now()
        )
        
    if request.method == "POST":
        prompt = request.form.get("prompt", "").strip()
        deep_search = request.form.get("deep_search", "false").lower() == "true"
        think_mode = request.form.get("think_mode", "false").lower() == "true"

        logger.info(f"Received POST request with prompt: '{prompt}'")
        logger.info(f"Deep search: {deep_search}, Think mode: {think_mode}")

        response_data = {
            "generated_text": "",
            "flash_messages": []
        }

        if not prompt:
            flash("Please provide a prompt.", "error")
            logger.warning("Empty prompt received")
            response_data["generated_text"] = "Please provide a prompt."
        else:
            try:
                # Detect intent and extract account number
                balance_intent, account_number = intent_detector.detect_balance_intent(prompt)

                # Handle the intent
                if balance_intent:
                    logger.info(f"Balance intent detected with account number: {account_number}")

                    if account_number and account_number.strip():
                        # Get account balance information
                        account_info = account_service.get_account_balance(account_number)

                        # Format the response
                        response_text = response_formatter.format_balance_response(account_info)
                        response_data["generated_text"] = response_text
                        logger.info(f"Retrieved balance for account {account_number}")
                    else:
                        # User asked about balance but didn't provide an account number
                        response_data["generated_text"] = response_formatter.format_no_account_number_response()
                        logger.info("User asked about balance without providing an account number")
                else:
                    # Proceed with normal text search
                    threshold = 0.4 if deep_search else 0.5
                    memory_answer = memory.find_best_match(prompt, threshold=threshold)

                    if memory_answer:
                        logger.info(f"Found answer in text file for prompt: '{prompt}'")
                        response_data["generated_text"] = memory_answer
                        logger.info(f"Generated text: '{response_data['generated_text']}'")
                    else:
                        logger.info(f"No match found in text file for prompt: '{prompt}'")
                        response_data["generated_text"] = response_formatter.format_no_match_response()

            except Exception as e:
                logger.error(f"Error processing request: {e}")
                logger.error(traceback.format_exc())
                response_data["generated_text"] = response_formatter.format_error_response(str(e))
                flash("An error occurred while processing your request. Please try again.", "error")

        response_data["flash_messages"] = [
            {"category": category, "message": message}
            for category, message in get_flashed_messages(with_categories=True)
        ]

        return jsonify(response_data)



if __name__ == "__main__":
    app.run(debug=Config.DEBUG)