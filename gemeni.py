from google import genai
from google.genai import types
from typing import TypeVar, Type
import pathlib

T = TypeVar('T')

class GeminiClient:
    def __init__(self, api_key: str, model: str = "gemini-2.0-flash", mode: str = "application/json"):
        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.mode = mode

    def generate_content(self, system_instruction: str, contents: str, response_schema: Type[T]) -> T:
        response = self.client.models.generate_content(
            model=self.model,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type=self.mode,
                response_schema=response_schema,
            ),
            contents=contents,
        )
        return response
    
    def generate_content_with_document(self, system_instruction: str, prompt: str, pdfPath: str, response_schema: Type[T] = None) -> T:
        filepath = pathlib.Path(pdfPath)
        
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type=self.mode,  # Always set response_mime_type to JSON
        )
        
        if response_schema:
            config.response_schema = response_schema
            
        response = self.client.models.generate_content(
            model=self.model,
            config=config,
            contents=[
                types.Part.from_bytes(
                    data=filepath.read_bytes(),
                    mime_type='application/pdf',
                ),
                prompt
            ]
        )
        
        return response


if __name__ == "__main__":
    client = GeminiClient(api_key="AIzaSyDyT7Q_0JUbeiygsVBcXjT6Sj6ReJibekw")
    response = client.generate_content_with_document(
        system_instruction="You are a helpful assistant that can extract data from a document",
        prompt="extract the data from the document as json format",
        pdfPath="./test_documents/4 Asset Bill.pdf",
    )
    print(response)

