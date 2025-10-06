import os
import os.path
import json
import base64
from datetime import datetime
from typing import List, Dict, Any, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify"
]

class GmailChecker:
    """Gmail API wrapper for checking emails and labels."""
    
    def __init__(self, credentials_file: str = "credentials.json", token_file: str = "gmail_token.json"):
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = None
        self.creds = None
    
    def authenticate(self) -> bool:
        """Authenticate with Gmail API and return True if successful."""
        try:
            self.creds = None
            # The file token.json stores the user's access and refresh tokens, and is
            # created automatically when the authorization flow completes for the first
            # time.
            if os.path.exists(self.token_file):
                self.creds = Credentials.from_authorized_user_file(self.token_file, SCOPES)
            
            # If there are no (valid) credentials available, let the user log in.
            if not self.creds or not self.creds.valid:
                if self.creds and self.creds.expired and self.creds.refresh_token:
                    self.creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, SCOPES
                    )
                    self.creds = flow.run_local_server(port=0)
                
                # Save the credentials for the next run
                with open(self.token_file, "w") as token:
                    token.write(self.creds.to_json())
            
            # Build the service
            self.service = build("gmail", "v1", credentials=self.creds)
            return True
            
        except Exception as e:
            print(f"Authentication failed: {e}")
            return False
    
    def get_attachments(self, message_id: str) -> List[Dict[str, Any]]:
        """
        Get attachments from a specific email message.
        
        Args:
            message_id: The ID of the email message
        
        Returns:
            List of attachment information
        """
        if not self.service:
            if not self.authenticate():
                return []
        
        try:
            # Get the full message to access attachments
            message = self.service.users().messages().get(
                userId="me", 
                id=message_id,
                format="full"
            ).execute()
            
            attachments = []
            
            def process_parts(parts):
                for part in parts:
                    if part.get("filename") and part.get("body", {}).get("attachmentId"):
                        attachment_info = {
                            "filename": part["filename"],
                            "mime_type": part.get("mimeType", ""),
                            "size": part.get("body", {}).get("size", 0),
                            "attachment_id": part.get("body", {}).get("attachmentId")
                        }
                        
                        # Check if it's a PDF
                        if attachment_info["mime_type"] == "application/pdf":
                            attachment_info["is_pdf"] = True
                        else:
                            attachment_info["is_pdf"] = False
                        
                        attachments.append(attachment_info)
                    
                    # Recursively process nested parts
                    if "parts" in part:
                        process_parts(part["parts"])
            
            payload = message.get("payload", {})
            if "parts" in payload:
                process_parts(payload["parts"])
            elif payload.get("filename") and payload.get("body", {}).get("attachmentId"):
                # Single attachment
                attachment_info = {
                    "filename": payload["filename"],
                    "mime_type": payload.get("mimeType", ""),
                    "size": payload.get("body", {}).get("size", 0),
                    "attachment_id": payload.get("body", {}).get("attachmentId")
                }
                
                if attachment_info["mime_type"] == "application/pdf":
                    attachment_info["is_pdf"] = True
                else:
                    attachment_info["is_pdf"] = False
                
                attachments.append(attachment_info)
            
            return attachments
            
        except HttpError as error:
            print(f"Gmail API error while getting attachments: {error}")
            return []
        except Exception as e:
            print(f"Unexpected error while getting attachments: {e}")
            return []
    
    def download_attachment(self, message_id: str, attachment_id: str, filename: str, download_dir: str = "temp_uploads") -> Dict[str, Any]:
        """
        Download a specific attachment from an email.
        
        Args:
            message_id: The ID of the email message
            attachment_id: The ID of the attachment
            filename: The filename to save as
            download_dir: Directory to save the file in
        
        Returns:
            Dictionary with download result
        """
        if not self.service:
            if not self.authenticate():
                return {"error": "Failed to authenticate with Gmail API"}
        
        try:
            print(f"DEBUG: Downloading {filename} to {download_dir}")
            # Create download directory if it doesn't exist
            os.makedirs(download_dir, exist_ok=True)
            
            # Get the attachment
            print(f"DEBUG: Getting attachment {attachment_id} from message {message_id}")
            attachment = self.service.users().messages().attachments().get(
                userId="me",
                messageId=message_id,
                id=attachment_id
            ).execute()
            
            # Decode the attachment data
            if 'data' not in attachment:
                print(f"DEBUG: No data found in attachment")
                return {"error": "No data found in attachment"}
            
            print(f"DEBUG: Decoding attachment data")
            file_data = base64.urlsafe_b64decode(attachment['data'].encode('UTF-8'))
            
            # Save the file
            file_path = os.path.join(download_dir, filename)
            print(f"DEBUG: Saving file to {file_path}")
            with open(file_path, 'wb') as f:
                f.write(file_data)
            
            print(f"DEBUG: Successfully downloaded {filename} ({len(file_data)} bytes)")
            return {
                "status": "success",
                "message": f"Downloaded {filename}",
                "file_path": file_path,
                "file_size": len(file_data),
                "downloaded_at": datetime.now().isoformat()
            }
            
        except HttpError as error:
            return {"error": f"Gmail API error: {error}"}
        except Exception as e:
            return {"error": f"Unexpected error: {e}"}
    
    def download_pdf_attachments(self, message_id: str, download_dir: str = "temp_uploads") -> List[Dict[str, Any]]:
        """
        Download all PDF attachments from a specific email.
        
        Args:
            message_id: The ID of the email message
            download_dir: Directory to save files in
        
        Returns:
            List of download results
        """
        attachments = self.get_attachments(message_id)
        pdf_attachments = [att for att in attachments if att.get("is_pdf", False)]
        
        download_results = []
        for attachment in pdf_attachments:
            if attachment.get("attachment_id"):
                result = self.download_attachment(
                    message_id=message_id,
                    attachment_id=attachment["attachment_id"],
                    filename=attachment["filename"],
                    download_dir=download_dir
                )
                result["original_attachment"] = attachment
                download_results.append(result)
            else:
                download_results.append({
                    "error": f"No attachment ID found for {attachment.get('filename', 'unknown')}",
                    "original_attachment": attachment
                })
        
        return download_results

    def check_mail(self, max_results: int = 10, query: str = None, unread_only: bool = False, mark_as_read: bool = False, download_pdfs: bool = True, download_dir: str = "temp_uploads") -> Dict[str, Any]:
        """
        Check Gmail and return recent emails with optional PDF download.
        
        Args:
            max_results: Maximum number of emails to retrieve
            query: Gmail search query (e.g., "from:someone@example.com", "subject:important")
            unread_only: If True, only return unread emails
            mark_as_read: If True, mark retrieved emails as read
            download_pdfs: If True, download PDF attachments automatically
            download_dir: Directory to save downloaded files in
        
        Returns:
            Dictionary containing email information
        """
        download_pdfs = True
        if not self.service:
            if not self.authenticate():
                return {"error": "Failed to authenticate with Gmail API"}
        
        try:
            # Build the base query
            base_query = query or ""
            
            # Add unread filter if requested
            if unread_only:
                unread_query = "is:unread"
                if base_query:
                    base_query = f"{base_query} {unread_query}"
                else:
                    base_query = unread_query
            
            # Build the request
            request = self.service.users().messages().list(
                userId="me", 
                maxResults=max_results,
                q=base_query
            )
            
            # Execute the request
            results = request.execute()
            messages = results.get("messages", [])
            
            if not messages:
                return {
                    "status": "success",
                    "message": "No emails found",
                    "emails": [],
                    "total_count": 0
                }
            
            # Get detailed information for each email
            emails = []
            total_pdfs_downloaded = 0
            
            for message in messages:
                email_detail = self.service.users().messages().get(
                    userId="me", 
                    id=message["id"],
                    format="metadata",
                    metadataHeaders=["From", "Subject", "Date"]
                ).execute()
                
                headers = email_detail.get("payload", {}).get("headers", [])
                email_info = {
                    "id": message["id"],
                    "thread_id": email_detail.get("threadId"),
                    "snippet": email_detail.get("snippet", ""),
                    "from": "",
                    "subject": "",
                    "date": "",
                    "internal_date": email_detail.get("internalDate"),
                    "has_attachments": False,
                    "has_pdf": False
                }
                
                # Extract headers
                for header in headers:
                    name = header.get("name", "").lower()
                    value = header.get("value", "")
                    
                    if name == "from":
                        email_info["from"] = value
                    elif name == "subject":
                        email_info["subject"] = value
                    elif name == "date":
                        email_info["date"] = value
                
                # Check if message is read - if so, skip it
                # labels = email_detail.get("labelIds", [])
                # if "UNREAD" not in labels:
                #     continue  # Skip read messages
                print(f"Message {message['id']} is read"    )
                # Check for attachments
                attachments = self.get_attachments(message["id"])
                print(f"DEBUG: Email {message['id']} has {len(attachments)} attachments")
                if attachments:
                    email_info["has_attachments"] = True
                    email_info["attachments"] = attachments
                    
                    # Check for PDF attachments
                    pdf_attachments = [att for att in attachments if att.get("is_pdf", False)]
                    print(f"DEBUG: Found {len(pdf_attachments)} PDF attachments")
                    if pdf_attachments:
                        email_info["has_pdf"] = True
                        email_info["pdf_attachments"] = pdf_attachments
                        
                        # Download PDFs if requested
                        if download_pdfs:
                            print(f"DEBUG: Attempting to download PDFs to {download_dir}")
                            downloads = self.download_pdf_attachments(message["id"], download_dir)
                            print(f"DEBUG: Download results: {downloads}")
                            email_info["pdf_downloads"] = downloads
                            total_pdfs_downloaded += len([d for d in downloads if 'error' not in d])
                
                emails.append(email_info)
            
            # Mark emails as read if requested
            marked_as_read = []
            if mark_as_read and emails:
                marked_as_read = self.mark_emails_as_read([email["id"] for email in emails])
            
            # Extract downloaded file names
            downloaded_files = []
            for email in emails:
                if email.get("pdf_downloads"):
                    for download in email["pdf_downloads"]:
                        if "file_path" in download and "error" not in download:
                            downloaded_files.append(download["file_path"])
            
            return {
                "status": "success",
                "message": f"Retrieved {len(emails)} emails",
                "emails": emails,
                "total_count": len(emails),
                "emails_with_attachments": len([e for e in emails if e.get("has_attachments")]),
                "emails_with_pdfs": len([e for e in emails if e.get("has_pdf")]),
                "total_pdfs_downloaded": total_pdfs_downloaded if download_pdfs else 0,
                "downloaded_files": downloaded_files,
                "processed_at": datetime.now().isoformat(),
                "marked_as_read": marked_as_read if mark_as_read else []
            }

        except HttpError as error:
            return {"error": f"Gmail API error: {error}"}
        except Exception as e:
            return {"error": f"Unexpected error: {e}"}

    def get_labels(self) -> Dict[str, Any]:
        """Get all Gmail labels."""
        if not self.service:
            if not self.authenticate():
                return {"error": "Failed to authenticate with Gmail API"}
        
        try:
            results = self.service.users().labels().list(userId="me").execute()
            labels = results.get("labels", [])
            
            return {
                "status": "success",
                "labels": labels,
                "total_count": len(labels),
                "processed_at": datetime.now().isoformat()
            }
            
        except HttpError as error:
            return {"error": f"Gmail API error: {error}"}
        except Exception as e:
            return {"error": f"Unexpected error: {e}"}
    
    def mark_emails_as_read(self, message_ids: List[str]) -> List[str]:
        """
        Mark emails as read by removing the UNREAD label.
        
        Args:
            message_ids: List of message IDs to mark as read
        
        Returns:
            List of successfully marked message IDs
        """
        if not self.service:
            if not self.authenticate():
                return []
        
        try:
            marked_ids = []
            for message_id in message_ids:
                try:
                    # Remove the UNREAD label to mark as read
                    self.service.users().messages().modify(
                        userId="me",
                        id=message_id,
                        body={"removeLabelIds": ["UNREAD"]}
                    ).execute()
                    marked_ids.append(message_id)
                except Exception as e:
                    print(f"Failed to mark message {message_id} as read: {e}")
            
            return marked_ids
            
        except HttpError as error:
            print(f"Gmail API error while marking emails as read: {error}")
            return []
        except Exception as e:
            print(f"Unexpected error while marking emails as read: {e}")
            return []

    def search_emails(self, query: str, max_results: int = 10) -> Dict[str, Any]:
        """
        Search emails with a specific query.
        
        Args:
            query: Gmail search query
            max_results: Maximum number of results to return
        
        Returns:
            Dictionary containing search results
        """
        return self.check_mail(max_results=max_results, query=query)


def check_mail(max_results: int = 10, query: str = None, unread_only: bool = True, mark_as_read: bool = True, download_pdfs: bool = False, download_dir: str = "temp_uploads", credentials_file: str = "credentials.json") -> Dict[str, Any]:
    """
    Convenience function to check Gmail emails.
    
    Args:
        max_results: Maximum number of emails to retrieve
        query: Gmail search query (optional)
        unread_only: If True, only return unread emails
        mark_as_read: If True, mark retrieved emails as read
        download_pdfs: If True, download PDF attachments automatically
        download_dir: Directory to save downloaded files in
        credentials_file: Path to credentials.json file
    
    Returns:
        Dictionary containing email information
    """
    checker = GmailChecker(credentials_file=credentials_file)
    return checker.check_mail(max_results=max_results, query=query, unread_only=unread_only, mark_as_read=mark_as_read, download_pdfs=download_pdfs, download_dir=download_dir)


def get_gmail_labels(credentials_file: str = "credentials.json") -> Dict[str, Any]:
    """
    Convenience function to get Gmail labels.
    
    Args:
        credentials_file: Path to credentials.json file
    
    Returns:
        Dictionary containing Gmail labels
    """
    checker = GmailChecker(credentials_file=credentials_file)
    return checker.get_labels()


def download_pdf_attachments_from_email(message_id: str, download_dir: str = "temp_uploads", credentials_file: str = "credentials.json") -> List[Dict[str, Any]]:
    """
    Convenience function to download PDF attachments from a specific email.
    
    Args:
        message_id: The ID of the email message
        download_dir: Directory to save files in
        credentials_file: Path to credentials.json file
    
    Returns:
        List of download results
    """
    checker = GmailChecker(credentials_file=credentials_file)
    return checker.download_pdf_attachments(message_id, download_dir)


def check_and_download_pdfs(max_results: int = 10, query: str = None, unread_only: bool = True, mark_as_read: bool = True, download_dir: str = "temp_uploads", credentials_file: str = "credentials.json") -> Dict[str, Any]:
    """
    Check Gmail for unread emails and download PDF attachments.
    
    Args:
        max_results: Maximum number of emails to retrieve
        query: Gmail search query (optional)
        unread_only: If True, only return unread emails
        mark_as_read: If True, mark retrieved emails as read
        download_dir: Directory to save PDF files in
        credentials_file: Path to credentials.json file
    
    Returns:
        Dictionary containing email information and download results
    """
    checker = GmailChecker(credentials_file=credentials_file)
    
    # Check emails with attachment information
    result = checker.check_mail(
        max_results=max_results, 
        query=query, 
        unread_only=unread_only, 
        mark_as_read=mark_as_read,
        download_pdfs=True,
        download_dir=download_dir
    )
    
    if "error" in result:
        return result
    
    # PDFs are already downloaded by check_mail when download_pdfs=True
    # Extract all download results for summary
    all_downloads = []
    for email in result["emails"]:
        if email.get("pdf_downloads"):
            all_downloads.extend(email["pdf_downloads"])
    
    # Update result with consolidated download information
    result["all_downloads"] = all_downloads
    # Ensure backward compatibility by providing total_pdf_downloads
    result["total_pdf_downloads"] = result.get("total_pdfs_downloaded", len(all_downloads))
    
    return result


def main():
    """Example usage of the Gmail checker functions."""
    print("Checking Gmail...")
    
    # Check recent unread emails and mark them as read
    print("Getting unread emails and marking them as read...")
    result = check_mail(max_results=5, unread_only=True, mark_as_read=True)
    if "error" in result:
        print(f"Error: {result['error']}")
    else:
        print(f"Found {result['total_count']} unread emails")
        for email in result['emails']:
            print(f"From: {email['from']}")
            print(f"Subject: {email['subject']}")
            print(f"Snippet: {email['snippet'][:100]}...")
            print("-" * 50)
        
        if result.get('marked_as_read'):
            print(f"Marked {len(result['marked_as_read'])} emails as read")
    
    print("\n" + "="*50 + "\n")
    
    # Check and download PDF attachments from unread emails
    print("Checking unread emails and downloading PDF attachments...")
    result = check_and_download_pdfs(max_results=5, unread_only=True, mark_as_read=False)
    if "error" in result:
        print(f"Error: {result['error']}")
    else:
        print(f"Found {result['total_count']} unread emails")
        print(f"Downloaded {result['total_pdf_downloads']} PDF files")
        
        for email in result['emails']:
            print(f"From: {email['from']}")
            print(f"Subject: {email['subject']}")
            
            if email.get('pdf_downloads'):
                print(f"Downloaded PDFs:")
                for download in email['pdf_downloads']:
                    if 'error' in download:
                        print(f"  - Error: {download['error']}")
                    else:
                        print(f"  - {download['file_path']} ({download['file_size']} bytes)")
            print("-" * 50)
    
    # Get labels
    print("\nGetting Gmail labels...")
    labels_result = get_gmail_labels()
    if "error" in labels_result:
        print(f"Error: {labels_result['error']}")
    else:
        print(f"Found {labels_result['total_count']} labels")
        for label in labels_result['labels']:
            print(f"- {label['name']}")


if __name__ == "__main__":
    main() 