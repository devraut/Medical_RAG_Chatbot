from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from google.oauth2 import service_account
import io
import os

class GoogleDriveService:
    def __init__(self, credentials_file='service-account-key.json'):
        """
        Initialize the Google Drive API client using a service account key file.
        """
        SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

        if os.path.exists(credentials_file):
            creds = service_account.Credentials.from_service_account_file(
                credentials_file, scopes=SCOPES
            )
            self.service = build('drive', 'v3', credentials=creds)
        else:
            print("⚠️ Warning: Google Drive credentials file not found.")
            self.service = None

    def list_files(self, folder_id: str):
        """
        List all files in a Google Drive folder.
        """
        if not self.service:
            return []

        try:
            results = self.service.files().list(
                q=f"'{folder_id}' in parents and trashed=false",
                fields="files(id, name, mimeType, webViewLink)",
                pageSize=100
            ).execute()
            return results.get('files', [])
        except Exception as e:
            print(f"Error listing Google Drive files: {e}")
            return []

    def download_file(self, file_id: str):
        """
        Download file content from Google Drive.
        Returns binary content of the file.
        """
        if not self.service:
            return None

        try:
            request = self.service.files().get_media(fileId=file_id)
            file_content = io.BytesIO()
            downloader = MediaIoBaseDownload(file_content, request)

            done = False
            while not done:
                status, done = downloader.next_chunk()

            file_content.seek(0)
            return file_content.read()
        except Exception as e:
            print(f"Error downloading file {file_id}: {e}")
            return None
