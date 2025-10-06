import time
from unstract.llmwhisperer import LLMWhispererClientV2
from unstract.llmwhisperer.client_v2 import LLMWhispererClientException

from pydantic import BaseModel

class PDFExtractor:
    def __init__(self, base_url="https://llmwhisperer-api.us-central.unstract.com/api/v2", api_key="your_api_key"):
        self.client = LLMWhispererClientV2(base_url=base_url, api_key=api_key)
        
    def get_usage_info(self):
        """Get usage information from the API"""
        return self.client.get_usage_info()
    
    def process_file_async(self, file_path):
        """Process a document in async mode and return the whisper hash"""
        try:
            result = self.client.whisper(file_path=file_path)
            return result
        except LLMWhispererClientException as e:
            print(f"Error: {e.message}, Status Code: {e.status_code}")
            return None
    
    def process_file_sync(self, file_path, wait_timeout=200):
        """Process a document in sync mode and wait for the result"""
        try:
            result = self.client.whisper(
                file_path=file_path, 
                wait_for_completion=True,
                wait_timeout=wait_timeout
            )
            return result
        except LLMWhispererClientException as e:
            print(f"Error: {e.message}, Status Code: {e.status_code}")
            return None
    
    def get_status(self, whisper_hash):
        """Get the status of a whisper operation"""
        try:
            return self.client.whisper_status(whisper_hash=whisper_hash)
        except LLMWhispererClientException as e:
            print(f"Error: {e.message}, Status Code: {e.status_code}")
            return None
    
    def retrieve_result(self, whisper_hash):
        """Retrieve the result of a whisper operation"""
        try:
            return self.client.whisper_retrieve(whisper_hash=whisper_hash)
        except LLMWhispererClientException as e:
            print(f"Error: {e.message}, Status Code: {e.status_code}")
            return None
    
    def process_and_poll(self, file_path, poll_interval=5):
        """Process a file and poll for the result"""
        result = self.process_file_async(file_path)
        
        if result and result.get("status_code") == 202:
            print("Whisper request accepted.")
            print(f"Whisper hash: {result['whisper_hash']}")
            
            while True:
                print("Polling for whisper status...")
                status = self.get_status(whisper_hash=result["whisper_hash"])
                
                if status["status"] == "processing":
                    print("STATUS: processing...")
                elif status["status"] == "delivered":
                    print("STATUS: Already delivered!")
                    break
                elif status["status"] == "unknown":
                    print("STATUS: unknown...")
                    break
                elif status["status"] == "processed":
                    print("STATUS: processed!")
                    print("Retrieving the result of the extraction...")
                    return self.retrieve_result(whisper_hash=result["whisper_hash"])
                
                # Poll at specified interval
                time.sleep(poll_interval)
        
        return None

class ClassifierSchema(BaseModel):
    SUPER_CATEGORY: str
    SUB_CATEGORY: str
    REASON: str
    SCORE: float

SYSTEM_PROMPT_CLASSIFIER = """
You are a financial analyst. You are given a text of a document.
Your task is to classify the document into a super category and a sub category based pre-defined <classification_data>.
and the reason for the classification.
<classification_data>
    {CLASSIFICATION_DATA}
</classification_data>
"""

SYSTEM_PROMPT_EXTRACTOR = """
You are a financial analyst with expertise in document analysis and data extraction. You are given a text of a financial document.

Your task is to generate a valid JSON object based on the <classification_data> and <guidelines>.

<classification_data>
    {CLASSIFICATION_DATA}
</classification_data>

<guidelines>
    1. Classification
     - Scan the document text, especially the first 25 percents of top section, for trigger phrases unique to each document type as listed above.
     - Use keyword matching and structural cues (e.g., presence of tables, stamps, headers) to assign the document to a specific class.
     - If the document matches multiple categories:
       * Compare the document content against each matching category's characteristics
       * Select the category with the highest number of matching features and strongest relevance
       * Set SCORE to reflect the confidence level (0.0 to 1.0) based on match strength
       * Extract metadata according to the selected category's schema
     - If the document cannot be classified into any predefined category:
       * Set SUPER_CATEGORY to "OTHER"
       * Set SUB_CATEGORY to "OTHER"
       * Generate appropriate metadata fields based on document content
       * Set SCORE to 0.0 to indicate uncertain classification
    2. Metadata Extraction
     - You MUST extract ALL metadata fields defined in the <classification_data> for the identified document type
     - For each document type, the required metadata fields are explicitly listed in the <classification_data>
     - NEVER omit any metadata field listed in the <classification_data> for the document type
     - If a field is not found in the document or is empty/NaN:
       * For required fields: Generate a reasonable value based on document context
       * For optional fields: Use null as its value
     - For tables or lists in the metadata fields, convert them into structured arrays
     - For amounts, always include the currency if specified
     - For dates, use ISO format (YYYY-MM-DD)
     - For names, include full names and titles/roles
    3. Output Requirements:
     - You MUST output a valid JSON object
     - The JSON object must be properly formatted with double quotes for all keys and string values
     - Do not include any markdown formatting or code blocks
     - Do not include any explanatory text before or after the JSON
     - The response must be parseable by json.loads()
     - All string values must be properly escaped
     - Numbers should not be quoted
     - Boolean values should be true/false (not quoted)
     - Null values should be null (not quoted)
     - Arrays should be used for multiple values of the same type
     - Objects should be used for structured data
     - The output MUST include ALL fields defined in the <classification_data> for the document type
</guidelines>

Example of valid output format for classified document:
{{
    "SUPER_CATEGORY": "Properties",
    "SUB_CATEGORY": "Purchase Agreement",
    "AgreementTitle": "Property Purchase Agreement",
    "Addendum or Amendment presence": "...",
    "Effective Date": "2024-03-15",
    "Parties involved (Buyer, Seller)": "...",
    "Terms modified or referenced": "...",
    "Signature Date": "...",
    "SCORE": 0.95,
}}

Example of valid output format for unclassified document:
{{
    "SUPER_CATEGORY": "OTHER",
    "SUB_CATEGORY": "OTHER",
    "DocumentType": "Generated based on content",
    "KeyInformation": "Extracted from document",
    "ImportantDates": ["2024-03-15"],
    "InvolvedParties": ["Party A", "Party B"],
    "SCORE": 0.0
}}
"""

USER_PROMPT_CLASSIFIER = """
{USER_PROMPT}
"""
