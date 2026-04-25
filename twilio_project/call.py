from twilio.rest import Client

import os

account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")

client = Client(account_sid, auth_token)

call = client.calls.create(
    to="+916363396719",
    from_="+17407205195",
     url="https://much-childless-mural.ngrok-free.dev/voice"
)

   

print("Calling...")