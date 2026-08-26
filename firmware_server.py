#!/usr/bin/env python3
"""
Simple HTTP server for serving ESP32 OTA firmware updates.
Serves firmware binaries and metadata.json

Usage:
    python firmware_server.py [port]
    
Default port: 8000
"""

import http.server
import socketserver
import socket
import os
import json
import sys
from pathlib import Path

# Configuration
DEFAULT_PORT = 8000
BUILDS_DIR = Path(__file__).parent

class FirmwareRequestHandler(http.server.SimpleHTTPRequestHandler):
    """Custom request handler for firmware server"""
    
    def do_GET(self):
        """Handle GET requests"""
        # Log the request
        print(f"[{self.client_address[0]}] GET {self.path}")
        
        # Handle metadata.json specially
        if self.path == '/metadata.json':
            self.serve_metadata()
            return
        
        # Serve files from builds directory
        self.directory = str(BUILDS_DIR)
        super().do_GET()
    
    def serve_metadata(self):
        """Serve firmware metadata from metadata.json file"""
        metadata_file = BUILDS_DIR / "metadata.json"
        
        if metadata_file.exists():
            try:
                with open(metadata_file, 'r') as f:
                    metadata = json.load(f)
                
                # Update URLs to use current server address
                if "versions" in metadata:
                    for device in metadata["versions"]:
                        if "url" in metadata["versions"][device]:
                            # Replace placeholder IP with actual server address
                            url = metadata["versions"][device]["url"]
                            url = url.replace("YOUR_LAPTOP_IP", self.server.server_name)
                            url = url.replace("8000", str(self.server.server_port))
                            metadata["versions"][device]["url"] = url
                        
                        # Update file size with actual binary size
                        file_size = self.get_file_size(f"{device}/r33-{device}.bin")
                        if file_size > 0:
                            metadata["versions"][device]["size"] = file_size
                            print(f"  -> {device}: {file_size} bytes")
                
                # Send response
                response = json.dumps(metadata, indent=2).encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', len(response))
                self.send_header('Cache-Control', 'no-cache')
                self.end_headers()
                self.wfile.write(response)
                print(f"  -> Served metadata.json from file ({len(response)} bytes)")
                print(f"  -> Latest version: {metadata.get('latest_version', 'unknown')}")
                return
            except Exception as e:
                print(f"  -> Error reading metadata.json: {e}")
        
        # Fallback if metadata.json doesn't exist
        print("  -> metadata.json not found, using defaults")
        metadata = {
            "latest_version": "1.0.1",
            "versions": {
                "r33-master": {
                    "latest": "1.0.1",
                    "url": "http://{0}:{1}/master/r33-master.bin".format(
                        self.server.server_name, self.server.server_port
                    ),
                    "size": self.get_file_size("master/r33-master.bin")
                },
                "r33-slave": {
                    "latest": "1.0.1",
                    "url": "http://{0}:{1}/slave/r33-slave.bin".format(
                        self.server.server_name, self.server.server_port
                    ),
                    "size": self.get_file_size("slave/r33-slave.bin")
                }
            }
        }
        
        response = json.dumps(metadata, indent=2).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', len(response))
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        self.wfile.write(response)
    
    def get_file_size(self, relative_path):
        """Get file size or return 0 if not found"""
        file_path = BUILDS_DIR / relative_path
        if file_path.exists():
            return file_path.stat().st_size
        return 0
    
    def log_message(self, format, *args):
        """Override to customize logging"""
        # Suppress default logging - we do our own in do_GET
        pass


def main():
    """Start the firmware server"""
    port = DEFAULT_PORT
    
    # Parse command line arguments
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print(f"Error: Invalid port number '{sys.argv[1]}'")
            sys.exit(1)
    
    # Check if builds directory exists
    if not BUILDS_DIR.exists():
        print(f"Error: Builds directory not found at {BUILDS_DIR}")
        sys.exit(1)

    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    print(f"Starting ESP32 OTA Firmware Server")
    print(f"Serving files from: {BUILDS_DIR}")
    print(f"Listening on IP {local_ip} port {port}...")
    print()
    print("Endpoints:")
    print(f"  GET /metadata.json              - Firmware version metadata")
    print(f"  GET /master/r33-master.bin      - Master firmware binary")
    print(f"  GET /slave/r33-slave.bin        - Slave firmware binary")
    print()
    print("Configuration URL for ESP32:")
    print(f"  http://{local_ip}:{port}")
    print()
    print("Press Ctrl+C to stop the server")
    print()
    
    try:
        with socketserver.TCPServer(("", port), FirmwareRequestHandler) as httpd:
            httpd.server_name = "localhost"  # Will be overridden by client
            httpd.server_port = port
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        sys.exit(0)
    except OSError as e:
        print(f"Error: {e}")
        if e.errno == 48 or e.errno == 98:  # Port already in use
            print(f"Port {port} is already in use. Try a different port:")
            print(f"  python firmware_server.py {port + 1}")
        sys.exit(1)


if __name__ == '__main__':
    main()
