"""Container liveness check for the local MCP HTTP listener."""
import socket

with socket.create_connection(("127.0.0.1", 8200), timeout=2):
    pass
