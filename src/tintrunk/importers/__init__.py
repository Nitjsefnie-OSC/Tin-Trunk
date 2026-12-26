"""All importers. Add a new one to the list."""

from tintrunk.importers.base import Importer, Message
from tintrunk.importers.instagram import Instagram
from tintrunk.importers.whatsapp import WhatsApp

IMPORTERS: list[Importer] = [WhatsApp(), Instagram()]

__all__ = ["IMPORTERS", "Importer", "Message"]
