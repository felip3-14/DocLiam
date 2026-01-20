from typing import Optional
from app.services.messaging.base import MessagingProvider
from app.config import settings


class TwilioMessagingProvider(MessagingProvider):
    def __init__(self):
        self.account_sid = settings.twilio_account_sid
        self.auth_token = settings.twilio_auth_token
        self.from_sms = settings.twilio_from_sms
        self.from_whatsapp = settings.twilio_from_whatsapp
        self._client = None
        
        if self.account_sid and self.auth_token:
            try:
                from twilio.rest import Client
                self._client = Client(self.account_sid, self.auth_token)
            except ImportError:
                pass
    
    def send_sms(self, to_e164: str, body: str) -> str:
        """Send SMS via Twilio or return no-op ID."""
        if not self._client or not self.from_sms:
            return f"noop-sms-{to_e164}"
        
        try:
            message = self._client.messages.create(
                body=body,
                from_=self.from_sms,
                to=to_e164
            )
            return message.sid
        except Exception:
            return f"noop-sms-{to_e164}"
    
    def send_whatsapp(self, to_e164: str, body: str) -> str:
        """Send WhatsApp via Twilio or return no-op ID."""
        if not self._client or not self.from_whatsapp:
            return f"noop-whatsapp-{to_e164}"
        
        try:
            whatsapp_to = f"whatsapp:{to_e164}"
            message = self._client.messages.create(
                body=body,
                from_=f"whatsapp:{self.from_whatsapp}",
                to=whatsapp_to
            )
            return message.sid
        except Exception:
            return f"noop-whatsapp-{to_e164}"


def get_messaging_provider() -> MessagingProvider:
    """Get configured messaging provider."""
    return TwilioMessagingProvider()
