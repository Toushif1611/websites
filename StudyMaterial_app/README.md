# Study Material App

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Set up Google OAuth:
   - Go to [Google Cloud Console](https://console.cloud.google.com/).
   - Create a project or select existing.
   - Enable Google+ API.
   - Create OAuth 2.0 credentials (Client ID and Secret).
   - Add authorized redirect URIs: `http://localhost:5000/authorize/google` (for local dev).
   - Update `app/__init__.py` with your `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`.

3. Configure email (for manual registration):
   - Update SMTP settings in `app/__init__.py` with your email credentials.

4. Run:
   ```
   python run.py
   ```

## Features
- Manual registration/login with email verification.
- Google OAuth login/registration (email automatically verified).
- User dashboard, notes management, etc.