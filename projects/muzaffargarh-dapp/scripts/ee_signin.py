"""One-time Earth Engine sign-in, asking only for the Earth Engine and Cloud scopes (no Google Drive).

Usage:  python scripts/ee_signin.py
Opens a browser; sign in with the Google account that owns the Earth Engine Cloud project.
"""
import ee

ee.Authenticate(
    auth_mode="localhost",
    force=True,
    scopes=[
        "https://www.googleapis.com/auth/earthengine",
        "https://www.googleapis.com/auth/cloud-platform",
    ],
)
print("Signed in. Credentials saved for the Earth Engine Python API.")
