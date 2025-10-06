# DICOM WebSocket Server API Documentation

A WebSocket-based server for managing DICOM medical imaging data with real-time communication capabilities.

## Server Endpoints

### HTTP Endpoints

- `GET /` - Health check endpoint
- `GET /health` - Server status and active rooms information
- `GET /docs` - OpenAPI documentation interface
- `WebSocket /ws` - Main WebSocket connection endpoint

## WebSocket Protocol

### Connection

Connect to the WebSocket endpoint:

```
ws://localhost:8000/ws
```

### Message Format

All messages are JSON objects with the following structure:

```json
{
  "action": "ACTION_TYPE",
  "room": "room_identifier",
  "data": "message_data",
  "patient_id": "patient_identifier"
}
```

## Client Actions

### 1. CREATE - Create or Join Room

Creates a new room or joins an existing one.

**Request:**

```json
{
  "action": "CREATE",
  "room": "room_001"
}
```

**Response:**

```json
{
  "status": "CREATE_OK"
}
```

### 2. ENTER - Join Existing Room

Joins an existing room with active connections.

**Request:**

```json
{
  "action": "ENTER",
  "room": "room_001"
}
```

**Responses:**

```json
{
  "status": "ENTER_OK"
}
```

```json
{
  "status": "ENTER_ERROR"
}
```

### 3. MESSAGE - Broadcast Message

Sends a message to all clients in the current room.

**Request:**

```json
{
  "action": "MESSAGE",
  "data": "Hello, room members!"
}
```

**Response (to other room members):**

```json
{
  "status": "MESSAGE",
  "data": "Hello, room members!"
}
```

### 4. SEND_DATA - Upload DICOM Data

Uploads DICOM file data encoded in base64.

**Request:**

```json
{
  "action": "SEND_DATA",
  "data": "base64_encoded_dicom_data"
}
```

The server automatically extracts the patient ID from the DICOM metadata and stores the file in the database.

### 5. GET_DATASET - Retrieve Patient Data

Requests all DICOM files for a specific patient.

**Request:**

```json
{
  "action": "GET_DATASET",
  "patient_id": "PATIENT_001"
}
```

**Response Sequence:**

1. File count notification:

```json
{
  "status": "FILE_COUNT",
  "count": 25
}
```

2. Binary data transmission (one message per file):
The server sends raw DICOM binary data via WebSocket binary frames.

3. Completion notification:

```json
{
  "status": "LOAD",
  "message": "Mensagem para carregar o dataset na pasta ./temp"
}
```

**Error responses:**

```json
{
  "status": "NO_DATA",
  "message": "Nenhum DICOM encontrado."
}
```

```json
{
  "status": "ERROR",
  "file_index": 5,
  "message": "Error description"
}
```

## Status Codes

- `CREATE_OK` - Room created/joined successfully
- `ENTER_OK` - Successfully entered existing room
- `ENTER_ERROR` - Failed to enter room (room doesn't exist)
- `MESSAGE` - Broadcast message from another client
- `FILE_COUNT` - Number of files to be transmitted
- `NO_DATA` - No data found for requested patient
- `ERROR` - General error with description
- `LOAD` - Dataset transmission completed

## Implementation Examples

### JavaScript WebSocket Client

```csharp
using System;
using System.Net.WebSockets;
using System.Text;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;

class Program
{
    private static async Task Main()
    {
        using var ws = new ClientWebSocket();
        var uri = new Uri("ws://localhost:8000/ws");

        Console.WriteLine("Connecting to WebSocket server...");
        await ws.ConnectAsync(uri, CancellationToken.None);
        Console.WriteLine("Connected!");

        // Helper method for sending JSON messages
        async Task SendJsonAsync(object message)
        {
            string json = JsonSerializer.Serialize(message);
            var buffer = Encoding.UTF8.GetBytes(json);
            await ws.SendAsync(buffer, WebSocketMessageType.Text, true, CancellationToken.None);
        }

        // CREATE or JOIN room
        await SendJsonAsync(new
        {
            action = "CREATE",
            room = "room_001"
        });

        // Send DICOM data
        string dicomBase64 = "base64_encoded_dicom_data";
        await SendJsonAsync(new
        {
            action = "SEND_DATA",
            data = dicomBase64
        });

        // Request patient dataset
        await SendJsonAsync(new
        {
            action = "GET_DATASET",
            patient_id = "PATIENT_001"
        });

        // Listen for messages
        var bufferReceive = new byte[4096];
        while (ws.State == WebSocketState.Open)
        {
            var result = await ws.ReceiveAsync(bufferReceive, CancellationToken.None);
            if (result.MessageType == WebSocketMessageType.Close)
            {
                Console.WriteLine("Connection closed by the server.");
                break;
            }

            string message = Encoding.UTF8.GetString(bufferReceive, 0, result.Count);

            // Try to parse as JSON
            try
            {
                var json = JsonSerializer.Deserialize<JsonElement>(message);
                if (json.TryGetProperty("status", out var status))
                {
                    Console.WriteLine($"Status: {status.GetString()}");
                }
                else
                {
                    Console.WriteLine("Received JSON: " + message);
                }
            }
            catch (JsonException)
            {
                // Not JSON, possibly binary or other type
                Console.WriteLine("Received raw message: " + message);
            }
        }

        await ws.CloseAsync(WebSocketCloseStatus.NormalClosure, "Done", CancellationToken.None);
        Console.WriteLine("WebSocket closed.");
    }
}
```

### Python WebSocket Client

```python
import websocket
import json
import base64

def on_message(ws, message):
    try:
        data = json.loads(message)
        print(f"Status: {data['status']}")
    except json.JSONDecodeError:
        print(f"Binary data received: {len(message)} bytes")

def on_open(ws):
    # Join room
    ws.send(json.dumps({
        "action": "CREATE",
        "room": "room_001"
    }))

ws = websocket.WebSocketApp("ws://localhost:8000/ws",
                          on_open=on_open,
                          on_message=on_message)
ws.run_forever()
```

## Data Flow

1. **Client connects** to WebSocket endpoint
2. **Client creates/joins room** using CREATE or ENTER action
3. **Client can:**
   - Upload DICOM data using SEND_DATA
   - Request patient datasets using GET_DATASET
   - Send messages to room members using MESSAGE
4. **Server responds** with appropriate status codes
5. **For dataset requests:** Server sends file count, then binary data, then completion message

## Error Handling

The server provides comprehensive error handling:

- Invalid JSON messages result in error responses
- Unknown actions are rejected with error status
- Database errors are caught and reported
- WebSocket disconnections are handled gracefully

## Technical Requirements

### Client Requirements

- WebSocket support (RFC 6455)
- JSON parsing capabilities
- Base64 encoding/decoding for DICOM data
- Binary data handling for received DICOM files

### Data Formats

- **Text messages:** UTF-8 encoded JSON
- **DICOM data upload:** Base64 encoded in JSON
- **DICOM data download:** Raw binary data via WebSocket binary frames
- **Patient ID:** String extracted from DICOM metadata (PatientID field)

## Server Installation and Deployment

### Using Makefile (Recommended)

The project includes a Makefile for simplified development workflow:

```bash
# Check Python version and environment
make check

# Install dependencies
make install

# Run the development server
make run

# Install a new package and add to requirements.txt
make install-package package=package_name
```

### Manual Installation

#### Local Development

```bash
pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

#### Production Deployment

```bash
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 1
```

### Requirements

- Python 3.11 or higher
- Dependencies listed in requirements.txt

Note: Use single worker due to in-memory room management.

## Database Schema

The server uses SQLite with the following tables:

- **ctscan:** Stores DICOM files with patient_id and binary data
- **rooms:** Stores room information
- **object_variables:** Stores 3D object positioning data
