import os
import json
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError
import mimetypes

# If modifying these scopes, delete the file token.json.
SCOPES = [
    'https://www.googleapis.com/auth/drive'
]

class GoogleDriveManager:
    def __init__(self, token_file='drive_token.json', credentials_file='credentials.json'):
        """
        Initialize Google Drive Manager
        
        Args:
            token_file (str): Path to the token.json file
            credentials_file (str): Path to the credentials.json file (from Google Cloud Console)
        """
        self.token_file = token_file
        self.credentials_file = credentials_file
        self.service = None
        self.authenticate()
    
    def authenticate(self):
        """Authenticate with Google Drive API"""
        creds = None
        
        # The file token.json stores the user's access and refresh tokens
        if os.path.exists(self.token_file):
            try:
                creds = Credentials.from_authorized_user_file(self.token_file, SCOPES)
            except Exception as e:
                print(f"Error loading existing token: {e}")
                print("Deleting invalid token file...")
                os.remove(self.token_file)
                creds = None
        
        # If there are no (valid) credentials available, let the user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    print(f"Error refreshing token: {e}")
                    print("Token refresh failed, will re-authenticate...")
                    creds = None
            
            if not creds:
                if os.path.exists(self.credentials_file):
                    print("Starting OAuth flow...")
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, SCOPES)
                    creds = flow.run_local_server(port=0)
                else:
                    raise FileNotFoundError(
                        f"Credentials file '{self.credentials_file}' not found. "
                        "Please download it from Google Cloud Console."
                    )
            
            # Save the credentials for the next run
            with open(self.token_file, 'w') as token:
                token.write(creds.to_json())
        
        self.service = build('drive', 'v3', credentials=creds)
        print("Successfully authenticated with Google Drive")
    
    def list_folders(self):
        """List all folders in Google Drive"""
        try:
            results = self.service.files().list(
                q="mimeType='application/vnd.google-apps.folder'",
                pageSize=50,
                fields="nextPageToken, files(id, name)"
            ).execute()
            
            folders = results.get('files', [])
            return folders
        except HttpError as error:
            print(f'An error occurred: {error}')
            return []
    
    def find_folder_by_name(self, folder_name):
        """
        Find a folder by name
        
        Args:
            folder_name (str): Name of the folder to find
            
        Returns:
            dict: Folder information or None if not found
        """
        try:
            results = self.service.files().list(
                q=f"mimeType='application/vnd.google-apps.folder' and name='{folder_name}'",
                fields="files(id, name)"
            ).execute()
            
            folders = results.get('files', [])
            return folders[0] if folders else None
        except HttpError as error:
            print(f'An error occurred: {error}')
            return None
    
    def create_folder(self, folder_name, parent_folder_id=None):
        """
        Create a new folder in Google Drive
        
        Args:
            folder_name (str): Name of the folder to create
            parent_folder_id (str, optional): ID of parent folder
            
        Returns:
            dict: Created folder information
        """
        try:
            folder_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            
            if parent_folder_id:
                folder_metadata['parents'] = [parent_folder_id]
            
            folder = self.service.files().create(
                body=folder_metadata,
                fields='id, name'
            ).execute()
            
            print(f"Folder '{folder_name}' created with ID: {folder.get('id')}")
            return folder
        except HttpError as error:
            print(f'An error occurred: {error}')
            return None
    
    def save_pdf_to_folder(self, pdf_file_path, folder_name, file_name=None):
        """
        Save a PDF file to a specific folder in Google Drive
        
        Args:
            pdf_file_path (str): Path to the PDF file
            folder_name (str): Name of the folder to save to
            file_name (str, optional): Custom name for the file. If None, uses original filename
            
        Returns:
            dict: Uploaded file information or None if failed
        """
        try:
            # Check if file exists
            if not os.path.exists(pdf_file_path):
                print(f"File not found: {pdf_file_path}")
                return None
            
            # Find or create the folder
            folder = self.find_folder_by_name(folder_name)
            if not folder:
                print(f"Creating folder '{folder_name}'...")
                folder = self.create_folder(folder_name)
                if not folder:
                    print(f"Failed to create folder '{folder_name}'")
                    return None
            
            # Use original filename if no custom name provided
            if file_name is None:
                file_name = os.path.basename(pdf_file_path)
            
            # Set up file metadata
            file_metadata = {
                'name': file_name,
                'parents': [folder['id']]
            }
            
            # Create media upload
            media = MediaFileUpload(
                pdf_file_path,
                mimetype='application/pdf',
                resumable=True
            )
            
            # Upload the file
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, name, webViewLink'
            ).execute()
            
            print(f"File '{file_name}' uploaded successfully to folder '{folder_name}'")
            print(f"File ID: {file.get('id')}")
            print(f"View link: {file.get('webViewLink')}")
            
            return file
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return None
        except Exception as e:
            print(f"Unexpected error: {e}")
            return None
    
    def list_files_in_folder(self, folder_name):
        """
        List all files in a specific folder
        
        Args:
            folder_name (str): Name of the folder
            
        Returns:
            list: List of files in the folder
        """
        try:
            folder = self.find_folder_by_name(folder_name)
            if not folder:
                print(f"Folder '{folder_name}' not found")
                return []
            
            results = self.service.files().list(
                q=f"'{folder['id']}' in parents",
                fields="files(id, name, mimeType, createdTime)"
            ).execute()
            
            files = results.get('files', [])
            return files
        except HttpError as error:
            print(f'An error occurred: {error}')
            return []
    
    def reset_authentication(self):
        """
        Reset authentication by deleting token file and re-authenticating
        """
        if os.path.exists(self.token_file):
            os.remove(self.token_file)
            print(f"Deleted token file: {self.token_file}")
        
        print("Re-authenticating...")
        self.authenticate()

# Example usage functions
def save_pdf_to_drive(pdf_path, folder_name, file_name=None):
    """
    Simple function to save a PDF to Google Drive
    
    Args:
        pdf_path (str): Path to the PDF file
        folder_name (str): Name of the folder to save to
        file_name (str, optional): Custom name for the file
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        drive_manager = GoogleDriveManager()
        result = drive_manager.save_pdf_to_folder(pdf_path, folder_name, file_name)
        return result is not None
    except Exception as e:
        print(f"Error saving PDF to Drive: {e}")
        return False

def list_drive_folders():
    """List all folders in Google Drive"""
    try:
        drive_manager = GoogleDriveManager()
        folders = drive_manager.list_folders()
        return folders
    except Exception as e:
        print(f"Error listing folders: {e}")
        return []

def reset_drive_authentication():
    """Reset Google Drive authentication"""
    try:
        drive_manager = GoogleDriveManager()
        drive_manager.reset_authentication()
        print("Authentication reset successfully")
        return True
    except Exception as e:
        print(f"Error resetting authentication: {e}")
        return False

if __name__ == "__main__":
    # Example usage
    print("Google Drive PDF Uploader")
    print("=" * 30)
    
    # List available folders
    print("\nAvailable folders:")
    folders = list_drive_folders()
    for folder in folders:
        print(f"- {folder['name']} (ID: {folder['id']})")
    
    # Example: Save a PDF file
    # pdf_path = "path/to/your/file.pdf"
    # folder_name = "My PDFs"
    # success = save_pdf_to_drive(pdf_path, folder_name)
    # print(f"Upload successful: {success}")
