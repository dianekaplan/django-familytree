import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mysite.settings")

from asgiref.sync import async_to_sync
from channels.testing import WebsocketCommunicator
from django.test import SimpleTestCase, override_settings

from mysite.asgi import application


class TestTurboWebsocketRoute(SimpleTestCase):
    @override_settings(CHANNEL_LAYERS={"default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}})
    def test_websocket_endpoint_accepts_connection(self):
        async def connect():
            communicator = WebsocketCommunicator(application, "/ws/")
            connected, _ = await communicator.connect()
            await communicator.disconnect()
            return connected

        self.assertTrue(async_to_sync(connect)())
