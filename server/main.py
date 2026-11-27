from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import json

app = FastAPI()
connected_clients = []

@app.get("/")
async def read_root():
    with open("templates/index.html") as f:
        return HTMLResponse(f.read())

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            if msg.get("type") == "status":
                print(f"Phone Status: {msg['message']}")
            elif msg.get("type") == "frame":
                for client in connected_clients:
                    if client != websocket:
                        await client.send_text(json.dumps({"type": "video", "data": msg["data"]}))
    except WebSocketDisconnect:
        connected_clients.remove(websocket)

@app.websocket("/dashboard")
async def dashboard_ws(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            if msg.get("type") == "command":
                cmd = msg.get("cmd")
                for client in connected_clients:
                    try:
                        await client.send_text(json.dumps({"type": "command", "cmd": cmd}))
                    except:
                        pass
    except WebSocketDisconnect:
        connected_clients.remove(websocket)
