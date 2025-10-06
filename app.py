import os
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import tempfile
import shutil

from dotenv import load_dotenv

from extract import (
    ClassifierSchema, 
    SYSTEM_PROMPT_CLASSIFIER,
    USER_PROMPT_CLASSIFIER,
    SYSTEM_PROMPT_EXTRACTOR
)
from gemeni import GeminiClient
from config import CLASSIFICATION_DATA
from gmail_checker import check_mail, get_gmail_labels
from googleDrive import GoogleDriveManager

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'temp_uploads'
app.config['RESULTS_FOLDER'] = 'results'

# Create necessary directories
Path(app.config['UPLOAD_FOLDER']).mkdir(exist_ok=True)
Path(app.config['RESULTS_FOLDER']).mkdir(exist_ok=True)

# Constants
PDF_EXTENSIONS = ['*.pdf', '*.PDF', '*.Pdf', '*.pDf', '*.pdF', '*.PDf', '*.PdF', '*.pDF']

def load_environment() -> tuple[str, str, str, str]:
    """Load environment variables and return API keys and config."""
    load_dotenv()
    
    api_key = os.getenv("LLMWHISPERER_API_KEY")
    base_url = os.getenv("LLMWHISPERER_BASE_URL_V2")
    logging_level = os.getenv("LLMWHISPERER_LOGGING_LEVEL")
    gemini_api_key = os.getenv("GOOGLE_API_KEY")
    
    return api_key, base_url, logging_level, gemini_api_key

def get_pdf_files(folder_path: str) -> List[str]:
    """Get all PDF files from the specified folder - Windows compatible."""
    folder_path = Path(folder_path)
    
    if not folder_path.exists():
        return []
    
    pdf_files = []
    
    # Search for PDF files with different case variations
    for pattern in PDF_EXTENSIONS:
        pdf_files.extend(folder_path.glob(pattern))
    
    # Convert to relative paths as strings and remove duplicates
    pdf_files = list(set(str(pdf_file) for pdf_file in pdf_files))
    
    return sorted(pdf_files)

def create_result_metadata(pdf_name: str, documents_folder: str, 
                          classification: Optional[Dict] = None, 
                          error: Optional[str] = None,
                          raw_response: Optional[str] = None) -> Dict[str, Any]:
    """Create standardized result metadata."""
    result = {
        "source_file": pdf_name,
        "file_path": f"{documents_folder}/{pdf_name}",
        "processed_at": datetime.now().isoformat(),
    }
    
    if error:
        result["error"] = error
    
    if classification:
        result["classification"] = classification
    
    if raw_response:
        result["raw_response"] = raw_response
        
    return result

def process_single_pdf(client: GeminiClient, pdf_path: str, 
                      user_prompt: str, documents_folder: str) -> Dict[str, Any]:
    """Process a single PDF file and return result metadata."""
    pdf_name = Path(pdf_path).name
    
    try:
        response = client.generate_content_with_document(
            system_instruction=SYSTEM_PROMPT_CLASSIFIER.format(CLASSIFICATION_DATA=CLASSIFICATION_DATA),
            prompt=USER_PROMPT_CLASSIFIER.format(USER_PROMPT=user_prompt),
            pdfPath=pdf_path,
            response_schema=ClassifierSchema,
        )
        
        if response.text:
            try:
                parsed_json = json.loads(response.text)
                return create_result_metadata(pdf_name, documents_folder, classification=parsed_json)
            except json.JSONDecodeError as e:
                return create_result_metadata(
                    pdf_name, documents_folder, 
                    error="JSON parsing failed", 
                    raw_response=response.text
                )
        else:
            return create_result_metadata(pdf_name, documents_folder, error="No response from Gemini")
            
    except Exception as e:
        return create_result_metadata(pdf_name, documents_folder, error=str(e))

def process_all_pdfs(client: GeminiClient, pdf_files: List[str], 
                    user_prompt: str, documents_folder: str) -> List[Dict[str, Any]]:
    """Process all PDF files and return results."""
    all_results = []
    
    for i, pdf_path in enumerate(pdf_files, 1):
        result = process_single_pdf(client, pdf_path, user_prompt, documents_folder)
        all_results.append(result)
    
    return all_results

def create_final_output(pdf_files: List[str], all_results: List[Dict[str, Any]], 
                       documents_folder: str, mode: str) -> Dict[str, Any]:
    """Create the final output structure with processing summary."""
    successful_count = len([r for r in all_results if "error" not in r])
    failed_count = len([r for r in all_results if "error" in r])
    
    return {
        "processing_summary": {
            "total_files": len(pdf_files),
            "successfully_processed": successful_count,
            "failed_processing": failed_count,
            "processed_at": datetime.now().isoformat(),
            "mode": mode,
            "source_folder": str(Path(documents_folder).resolve())
        },
        "results": all_results
    }

def extract_data_single_pdf(client: GeminiClient, pdf_path: str, user_prompt: str, documents_folder: str) -> Dict[str, Any]:
    """Extract data from a single PDF file and return result metadata."""
    pdf_name = Path(pdf_path).name
    
    try:
        response = client.generate_content_with_document(
            system_instruction=SYSTEM_PROMPT_EXTRACTOR.format(CLASSIFICATION_DATA=CLASSIFICATION_DATA),
            prompt=user_prompt,
            pdfPath=pdf_path,
        )
        
        if response.text:
            try:
                parsed_json = json.loads(response.text)
                return create_result_metadata(pdf_name, documents_folder, classification=parsed_json, raw_response=response.text)
            except json.JSONDecodeError as e:
                return create_result_metadata(
                    pdf_name, documents_folder, 
                    error="JSON parsing failed", 
                    raw_response=response.text
                )
        else:
            return create_result_metadata(pdf_name, documents_folder, error="No response from Gemini")
            
    except Exception as e:
        return create_result_metadata(pdf_name, documents_folder, error=str(e))

def extract_data_all_pdfs(client: GeminiClient, pdf_files: List[str], user_prompt: str, documents_folder: str) -> List[Dict[str, Any]]:
    """Extract data from all PDF files and return results."""
    all_results = []
    for pdf_path in pdf_files:
        result = extract_data_single_pdf(client, pdf_path, user_prompt, documents_folder)
        all_results.append(result)
    return all_results

def save_results(final_output: Dict[str, Any], results_folder: Path, mode: str) -> str:
    """Save results to JSON file and return the file path."""
    output_file = results_folder / f"all_documents_{mode}.json"
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(final_output, f, indent=2, ensure_ascii=False)
    
    return str(output_file.resolve())

def upload_files_to_drive(file_paths: List[str], folder_name: str = "Processed_PDFs") -> Dict[str, Any]:
    """Upload processed files to Google Drive."""
    try:
        drive_manager = GoogleDriveManager()
        upload_results = []
        
        for file_path in file_paths:
            if os.path.exists(file_path):
                result = drive_manager.save_pdf_to_folder(file_path, folder_name)
                if result:
                    upload_results.append({
                        "file": os.path.basename(file_path),
                        "status": "success",
                        "drive_id": result.get('id'),
                        "drive_link": result.get('webViewLink')
                    })
                else:
                    upload_results.append({
                        "file": os.path.basename(file_path),
                        "status": "failed",
                        "error": "Upload failed"
                    })
            else:
                upload_results.append({
                    "file": os.path.basename(file_path),
                    "status": "failed",
                    "error": "File not found"
                })
        
        return {
            "upload_summary": {
                "total_files": len(file_paths),
                "successful_uploads": len([r for r in upload_results if r["status"] == "success"]),
                "failed_uploads": len([r for r in upload_results if r["status"] == "failed"]),
                "folder_name": folder_name
            },
            "upload_results": upload_results
        }
    except Exception as e:
        return {
            "upload_summary": {
                "total_files": len(file_paths),
                "successful_uploads": 0,
                "failed_uploads": len(file_paths),
                "folder_name": folder_name,
                "error": str(e)
            },
            "upload_results": []
        }
    
def process_pdfs(data: Dict[str, Any]) -> Dict[str, Any]:
    """Process specific PDF files by their names. Returns a dictionary result."""
    try:
        if not data:
            return {"error": "No data provided"}
        
        documents_folder = data.get('documents_folder', 'temp_uploads')
        mode = data.get('mode', 'Extractor')  # Default to Extractor
        user_prompt = data.get('user_prompt', '')
        file_names = data.get('file_names', [])  # List of PDF file names to process
        
        # Validate mode
        if mode not in ['Classifier', 'Extractor']:
            return {"error": "Mode must be either 'Classifier' or 'Extractor'"}
        
        # Validate file_names
        if not file_names or not isinstance(file_names, list):
            return {"error": "file_names must be a non-empty list"}
        
        # Load environment and initialize client
        _, _, _, gemini_api_key = load_environment()
        if not gemini_api_key:
            return {"error": "GOOGLE_API_KEY not found in environment variables"}
        
        client = GeminiClient(api_key=gemini_api_key, model="gemini-2.5-flash-preview-05-20")
        
        # Set default prompts based on mode
        if mode == "Classifier":
            user_prompt = user_prompt or "Classify the document into a super category and a sub category."
        else:  # Extractor
            user_prompt = user_prompt or "extract the data from the document as json format"
        
        # Build full paths for the specified files
        pdf_files = []
        print("Processing files:", file_names)
        for file_name in file_names:
            file_path = Path(documents_folder) / file_name
            if file_path.exists() and file_path.suffix.lower() == '.pdf':
                pdf_files.append(str(file_path))
            else:
                return {"error": f"File '{file_name}' not found or not a PDF in '{documents_folder}' folder"}
        
        if not pdf_files:
            return {"error": "No valid PDF files found from the provided file names"}
        
        # Process specified PDFs
        if mode == "Classifier":
            all_results = process_all_pdfs(client, pdf_files, user_prompt, documents_folder)
        else:  # Extractor
            all_results = extract_data_all_pdfs(client, pdf_files, user_prompt, documents_folder)
        
        # Create final output
        final_output = create_final_output(pdf_files, all_results, documents_folder, mode)
        
        # Save results
        results_folder = Path(app.config['RESULTS_FOLDER'])
        output_file_path = save_results(final_output, results_folder, mode)
        print("Results saved to:", output_file_path)
        
        # Add output file path to response
        final_output['output_file'] = output_file_path
        
        return final_output
        
    except Exception as e:
        print(f"Error in process_pdfs: {str(e)}")
        return {"error": str(e)}


@app.route('/check-mail', methods=['GET'])
def check_mail_endpoint():
    """Check Gmail emails and process PDF attachments."""
    try:
        # Get query parameters
        max_results = request.args.get('max_results', 10, type=int)
        query = request.args.get('query', None)
        credentials_file = request.args.get('credentials_file', 'credentials.json')
        
        # Validate max_results
        if max_results <= 0 or max_results > 100:
            return jsonify({"error": "max_results must be between 1 and 100"}), 400
        
        # Call the check_mail function
        result = check_mail(max_results=max_results, query=query, credentials_file=credentials_file)
        
        # Check if there was an error in check_mail
        if "error" in result:
            return jsonify(result), 500
        
        # Get downloaded files and remove duplicates
        downloaded_files = result.get("downloaded_files", [])
        unique_files = list(dict.fromkeys(downloaded_files)) if downloaded_files else []
        
        print(f"Downloaded {len(unique_files)} unique file(s)")
        for file_path in unique_files:
            print(f"  - {file_path}")
        
        # Initialize response
        final_response = {
            "status": "success",
            "email_check": result,
            "downloaded_files": unique_files,
            "processing_result": None,
            "upload_results": None
        }
        
        # Only process and upload if we have files
        if unique_files:
            # Process PDFs
            process_data = {
                "documents_folder": "temp_uploads",
                "mode": "Extractor",
                "user_prompt": "Extract key information from the document in JSON format",
                "file_names": [Path(file_path).name for file_path in unique_files]
            }
            final_response["processing_result"] = process_pdfs(process_data)
            
            # Upload to Google Drive
            final_response["upload_results"] = upload_files_to_drive(unique_files)
        else:
            print("No files to process or upload")
        
        return jsonify(final_response)
        
    except Exception as e:
        print(f"Error in check-mail endpoint: {str(e)}")
        return jsonify({"error": str(e)}), 500



@app.route('/upload-to-drive', methods=['POST'])
def upload_to_drive_endpoint():
    """Upload files to Google Drive."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        file_paths = data.get('file_paths', [])
        folder_name = data.get('folder_name', 'Processed_PDFs')
        
        if not file_paths or not isinstance(file_paths, list):
            return jsonify({"error": "file_paths must be a non-empty list"}), 400
        
        upload_results = upload_files_to_drive(file_paths, folder_name)
        return jsonify(upload_results)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5009) 