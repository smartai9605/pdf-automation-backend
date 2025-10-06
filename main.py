import os
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

from dotenv import load_dotenv

from extract import (
    ClassifierSchema, 
    SYSTEM_PROMPT_CLASSIFIER,
    USER_PROMPT_CLASSIFIER,
    SYSTEM_PROMPT_EXTRACTOR
)
from gemeni import GeminiClient
from config import CLASSIFICATION_DATA

# Constants
DOCUMENTS_FOLDER = "test_documents"
# DOCUMENTS_FOLDER = "test_documents"
RESULTS_FOLDER = "results"
# MODE = "Classifier"
MODE = "Extractor"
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
        print(f"Folder '{folder_path}' does not exist!")
        return []
    
    pdf_files = []
    
    # Search for PDF files with different case variations
    for pattern in PDF_EXTENSIONS:
        pdf_files.extend(folder_path.glob(pattern))
    
    # Convert to relative paths as strings and remove duplicates
    pdf_files = list(set(str(pdf_file) for pdf_file in pdf_files))
    
    return sorted(pdf_files)

def validate_pdf_files(pdf_files: List[str], documents_folder: str) -> None:
    """Validate that PDF files exist and exit if none found."""
    if not pdf_files:
        print(f"No PDF files found in '{documents_folder}' folder")
        print("Please check:")
        print("1. The folder exists")
        print("2. There are PDF files in the folder")
        print("3. File extensions are .pdf or .PDF")
        exit(1)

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
    print(f"Processing: {pdf_name}")
    
    try:
        response = client.generate_content_with_document(
            system_instruction=SYSTEM_PROMPT_CLASSIFIER.format(CLASSIFICATION_DATA=CLASSIFICATION_DATA),
            prompt=USER_PROMPT_CLASSIFIER.format(USER_PROMPT=user_prompt),
            pdfPath=pdf_path,
            response_schema=ClassifierSchema,
        )
        
        if response.text:
            print(f"✅ Successfully processed: {pdf_name}")
            
            try:
                parsed_json = json.loads(response.text)
                return create_result_metadata(pdf_name, documents_folder, classification=parsed_json)
            except json.JSONDecodeError as e:
                print(f"⚠️  Error parsing JSON response for {pdf_name}: {str(e)}")
                return create_result_metadata(
                    pdf_name, documents_folder, 
                    error="JSON parsing failed", 
                    raw_response=response.text
                )
        else:
            print(f"❌ No response from Gemini for: {pdf_name}")
            return create_result_metadata(pdf_name, documents_folder, error="No response from Gemini")
            
    except Exception as e:
        print(f"❌ Error processing {pdf_name}: {str(e)}")
        return create_result_metadata(pdf_name, documents_folder, error=str(e))

def process_all_pdfs(client: GeminiClient, pdf_files: List[str], 
                    user_prompt: str, documents_folder: str) -> List[Dict[str, Any]]:
    """Process all PDF files and return results."""
    all_results = []
    
    for i, pdf_path in enumerate(pdf_files, 1):
        print(f"\n[{i}/{len(pdf_files)}] Processing: {Path(pdf_path).name}")
        result = process_single_pdf(client, pdf_path, user_prompt, documents_folder)
        all_results.append(result)
    
    return all_results

def create_final_output(pdf_files: List[str], all_results: List[Dict[str, Any]], 
                       documents_folder: str) -> Dict[str, Any]:
    """Create the final output structure with processing summary."""
    successful_count = len([r for r in all_results if "error" not in r])
    failed_count = len([r for r in all_results if "error" in r])
    
    return {
        "processing_summary": {
            "total_files": len(pdf_files),
            "successfully_processed": successful_count,
            "failed_processing": failed_count,
            "processed_at": datetime.now().isoformat(),
            "mode": MODE,
            "source_folder": str(Path(documents_folder).resolve())
        },
        "results": all_results
    }

def create_final_output_extractor(pdf_files: List[str], all_results: List[Dict[str, Any]], 
                                 documents_folder: str) -> Dict[str, Any]:
    """Create the final output structure with processing summary."""
    successful_count = len([r for r in all_results if "error" not in r])
    failed_count = len([r for r in all_results if "error" in r])
    
    return {
        "processing_summary": {
            "total_files": len(pdf_files),
            "successfully_processed": successful_count,
            "failed_processing": failed_count,
            "processed_at": datetime.now().isoformat(),
            "mode": "Extractor",
            "source_folder": str(Path(documents_folder).resolve())
        },
        "results": all_results
    }

def save_results(final_output: Dict[str, Any], results_folder: Path) -> None:
    """Save results to JSON file."""
    output_file = results_folder / f"all_documents_{MODE}.json"
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(final_output, f, indent=2, ensure_ascii=False)
    
    print(f"\n🎉 Processing complete!")
    print(f"📁 All results saved to: {output_file.resolve()}")
    print(f"📊 Summary: {final_output['processing_summary']['successfully_processed']}/{final_output['processing_summary']['total_files']} files processed successfully")

def extract_data_single_pdf(client: GeminiClient, pdf_path: str, user_prompt: str, documents_folder: str) -> Dict[str, Any]:
    """Extract data from a single PDF file and return result metadata."""
    pdf_name = Path(pdf_path).name
    print(f"Extracting data from: {pdf_name}")
    
    try:
        response = client.generate_content_with_document(
            system_instruction=SYSTEM_PROMPT_EXTRACTOR.format(CLASSIFICATION_DATA=CLASSIFICATION_DATA),
            prompt=user_prompt,
            pdfPath=pdf_path,
        )
        
        if response.text:
            print(f"✅ Successfully extracted data from: {pdf_name}")
            
            try:
                parsed_json = json.loads(response.text)
                return create_result_metadata(pdf_name, documents_folder, classification=parsed_json, raw_response=response.text)
            except json.JSONDecodeError as e:
                print(f"⚠️  Error parsing JSON response for {pdf_name}: {str(e)}")
                return create_result_metadata(
                    pdf_name, documents_folder, 
                    error="JSON parsing failed", 
                    raw_response=response.text
                )
        else:
            print(f"❌ No response from Gemini for: {pdf_name}")
            return create_result_metadata(pdf_name, documents_folder, error="No response from Gemini")
            
    except Exception as e:
        print(f"❌ Error extracting data from {pdf_name}: {str(e)}")
        return create_result_metadata(pdf_name, documents_folder, error=str(e))

def extract_data_all_pdfs(client: GeminiClient, pdf_files: List[str], user_prompt: str, documents_folder: str) -> List[Dict[str, Any]]:
    """Extract data from all PDF files and return results."""
    all_results = []
    for pdf_path in pdf_files:
        result = extract_data_single_pdf(client, pdf_path, user_prompt, documents_folder)
        all_results.append(result)
    return all_results
    
def main() -> None:
    """Main function to orchestrate PDF processing."""
    # Load environment variables
    _, _, _, gemini_api_key = load_environment()
    
    # Initialize client and user prompt
    client = GeminiClient(api_key=gemini_api_key, model="gemini-2.5-flash-preview-05-20")
    user_prompt_classifier = "Classify the document into a super category and a sub category."
    user_prompt_extractor = "extract the data from the document as json format"
    
    # Get and validate PDF files
    print(f"Looking for PDF files in: {Path(DOCUMENTS_FOLDER).resolve()}")
    pdf_files = get_pdf_files(DOCUMENTS_FOLDER)
    print("pdf_files", pdf_files)
    
    validate_pdf_files(pdf_files, DOCUMENTS_FOLDER)
    
    print(f"Found {len(pdf_files)} PDF files to process:")
    for pdf_file in pdf_files:
        print(f"  - {Path(pdf_file).name}")
    
    # Create results folder
    results_folder = Path(RESULTS_FOLDER)
    results_folder.mkdir(exist_ok=True)
    
    # Process all PDFs
    if MODE == "Classifier":
        all_results = process_all_pdfs(client, pdf_files, user_prompt_classifier, DOCUMENTS_FOLDER)
    elif MODE == "Extractor":
        all_results = extract_data_all_pdfs(client, pdf_files, user_prompt_extractor, DOCUMENTS_FOLDER)
    
    # Create and save final output
    if MODE == "Classifier":
        final_output = create_final_output(pdf_files, all_results, DOCUMENTS_FOLDER)
    elif MODE == "Extractor":
        final_output = create_final_output_extractor(pdf_files, all_results, DOCUMENTS_FOLDER)
    save_results(final_output, results_folder)

if __name__ == "__main__":
    main()