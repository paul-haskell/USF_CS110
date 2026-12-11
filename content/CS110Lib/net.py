# net_helper.py
#
# @author: Google Gemini 12/9/26
#
# This file should be put into "content" directory in student repos.
# Then students' code can just do "from net_helper import SimpleWebSocket"


import asyncio
from js import WebSocket


class SimpleWebSocket:
  """Clean sequential send/recv wrapper for JupyterLite (Pyodide)."""

  def __init__(self, url):
    self.ws = WebSocket.new(url)
    self._inbox = asyncio.Queue()
    self._connected = asyncio.Future()

    self.ws.onopen = self._on_open
    self.ws.onmessage = self._on_message
    self.ws.onerror = self._on_error
    self.ws.onclose = self._on_close

  def _on_open(self, event):
    if not self._connected.done():
      self._connected.set_result(True)

  def _on_message(self, event):
    self._inbox.put_nowait(event.data)

  def _on_error(self, event):
    if not self._connected.done():
      self._connected.set_exception(
          ConnectionError("Could not connect to WebSocket server.")
      )

  def _on_close(self, event):
    self._inbox.put_nowait(None)

  # Public methods.
  async def connect(self, timeout=10.0):
    await asyncio.wait_for(self._connected, timeout=timeout)

  def write(self, text):
    self.ws.send(str(text))

  async def read(self, timeout=10.0):
    msg = await asyncio.wait_for(self._inbox.get(), timeout=timeout)
    if msg is None:
      raise ConnectionError("Server closed the connection.")
    return msg

  def close(self):
    self.ws.close()

