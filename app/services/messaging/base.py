from abc import ABC, abstractmethod


class MessagingProvider(ABC):
    @abstractmethod
    def send_sms(self, to_e164: str, body: str) -> str:
        """Send SMS message. Returns message ID."""
        pass
    
    @abstractmethod
    def send_whatsapp(self, to_e164: str, body: str) -> str:
        """Send WhatsApp message. Returns message ID."""
        pass
