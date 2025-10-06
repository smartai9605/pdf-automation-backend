import json
import pandas as pd
import os
from datetime import datetime

def convert_json_to_excel(json_file_path, output_file_path):
    """
    Convert JSON results to Excel file with specified headers
    """
    with open(json_file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)
    
    print("Loaded JSON data:", type(data))
    print("Data keys:", data.keys())
    
    results = data.get('results', [])
    print("Results type:", type(results))
    print("Number of results:", len(results))
    
    excel_data = []
    
    for i, result in enumerate(results):
        print(f"\nProcessing result {i}:")
        print("Result type:", type(result))
        print("Result keys:", result.keys() if isinstance(result, dict) else "Not a dict")
        
        classification = result.get('classification', {})
        # Handle case where classification might be a list
        if isinstance(classification, list):
            # If it's a list, take the first item if available
            classification = classification[0] if classification else {}
        
        row = {
            'source_file': result.get('source_file', ''),
            'file_path': result.get('file_path', ''),
            'SUPER_CATEGORY': classification.get('SUPER_CATEGORY', ''),
            'SUB_CATEGORY': classification.get('SUB_CATEGORY', ''),
            'SCORE': classification.get('SCORE', ''),
            'processed_at': result.get('processed_at', '')
        }
        excel_data.append(row)
    
    df = pd.DataFrame(excel_data)
    
    # Try to save the file, if it fails, try with a timestamp
    try:
        df.to_excel(output_file_path, index=False, engine='openpyxl')
        print(f"Successfully converted {len(excel_data)} records to Excel file: {output_file_path}")
    except PermissionError:
        # If the file is locked, try with a timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_name = os.path.splitext(output_file_path)[0]
        new_output_path = f"{base_name}_{timestamp}.xlsx"
        df.to_excel(new_output_path, index=False, engine='openpyxl')
        print(f"Original file was locked. Successfully saved to: {new_output_path}")
    
    return output_file_path

if __name__ == "__main__":
    json_file = "results/all_documents_Extractor.json"
    excel_file = "results/all_documents_Extractor.xlsx"
    
    os.makedirs("results", exist_ok=True)
    
    try:
        convert_json_to_excel(json_file, excel_file)
    except FileNotFoundError:
        print(f"Error: JSON file '{json_file}' not found.")
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc() 