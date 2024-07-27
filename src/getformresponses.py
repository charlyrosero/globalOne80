import os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pandas as pd

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']
SAMPLE_RANGE_NAME = 'Form Responses!A:K'


# The ID and range of a sample spreadsheet.
SAMPLE_SPREADSHEET_ID = '1xM5-0NZEmqgIhrJRDgzEYqgwfGxBwdOD-9EzC7STwh8'

def main():
    """Shows basic usage of the Sheets API.
    Prints values from a sample spreadsheet.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('/Users/charly.rosero/Apps/Global80One/keys/client_sheets_globalone80.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    try:
        service = build('sheets', 'v4', credentials=creds)

        # Call the Sheets API
        sheet = service.spreadsheets()
        result = sheet.values().get(spreadsheetId=SAMPLE_SPREADSHEET_ID, range=SAMPLE_RANGE_NAME).execute()
        values = result.get('values', [])

        if not values:
            print('No data found.')
            return
        
        #delete column Timestamp from list
        data = [row[1:] for row in values]

        #convert list to pandas dataframe        
        df = pd.DataFrame(data[1:], columns=data[0])
        #rename specific columns in dataframe
        df = df.rename(columns={'Mailing State Province': 'Mailing State/Province', 
                                'Mailing Zip Postal Code': 'Mailing Zip/Postal Code', 
                                })
        
        #replace None values by ''
        df = df.fillna('')

        #split datrame in leads dataframe and contacts dataframe

        df_leads = df[df['ID'].str.endswith('a2')]
        df_contacts = df[df['ID'].str.endswith('Zx')]

        df_leads = df_leads.drop(columns='ID')
        df_contacts = df_contacts.drop(columns='ID')

        df_contacts.to_csv(
            f"/Users/charly.rosero/Apps/Global80One/data/output/ContactPreferences.csv",
            encoding="utf-8",
            index=False,
            header=True,
        )

        df_leads.to_csv(
            f"/Users/charly.rosero/Apps/Global80One/data/output/LeadPreferences.csv",
            encoding="utf-8",
            index=False,
            header=True,
        )
        
    except HttpError as err:
        print(err)


if __name__ == '__main__':
    main()