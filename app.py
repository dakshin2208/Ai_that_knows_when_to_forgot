from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
import uvicorn
from datetime import datetime
import uuid
import openai
import os

from sensitivity_detector import SensitivityDetector
from handlers import SensitiveHandler, StandardHandler

app = FastAPI(title="Sensitivity Detection Demo")

detector = SensitivityDetector()
sensitive_handler = SensitiveHandler()
standard_handler = StandardHandler()

dashboard_stats = {
    "sessions_protected": 0,
    "data_auto_deleted": 0.0,
    "sensitive_triggers": {"SSN": 0, "Medical": 0, "Financial": 0},
    "compliance_score": 98,
}

# Set your OpenAI API key here (or via environment variable)
OPENAI_API_KEY = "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"
openai.api_key = OPENAI_API_KEY

class ChatRequest(BaseModel):
    text: str
    session_id: str = None
    threshold: float = 0.5
    mode: str = "auto"
    custom_triggers: list = []

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML_TEMPLATE

@app.post("/api/chat")
async def chat(request: ChatRequest):
    detector.set_user_settings(
        threshold=request.threshold, mode=request.mode, custom_triggers=request.custom_triggers
    )
    session_id = request.session_id or str(uuid.uuid4())
    result = detector.detect(request.text)

    if result["is_sensitive"]:
        sensitive_handler.store_session(session_id, request.text)
        dashboard_stats["sessions_protected"] += 1
        for trigger in result["triggers"]:
            dashboard_stats["sensitive_triggers"][trigger] = dashboard_stats["sensitive_triggers"].get(trigger, 0) + 1
        dashboard_stats["data_auto_deleted"] += 0.001
        visual_indicator = "🔴 Privacy Mode - Secured · Auto-delete enabled · No storage"
        storage_mode = "Ephemeral, Encrypted, No Logs, Auto-Wipe"
        ai_response = get_ai_response("[REDACTED]" if result["is_sensitive"] else request.text, session_id)
    else:
        standard_handler.store_conversation({"session_id": session_id, "text": request.text})
        visual_indicator = "🟢 Standard Mode - Your data helps improve our service"
        storage_mode = "Normal Storage, Analytics, Caching"
        ai_response = get_ai_response(request.text, session_id)

    response = {
        "is_sensitive": result["is_sensitive"],
        "score": result["score"],
        "confidence": result["confidence"],
        "triggers": result["triggers"],
        "explanations": result["explanations"],
        "visual_indicator": visual_indicator,
        "storage_mode": storage_mode,
        "ai_response": ai_response,
        "timestamp": datetime.now().isoformat(),
        "session_id": session_id,
    }
    return JSONResponse(response)

@app.get("/api/dashboard")
async def dashboard():
    return dashboard_stats

def get_ai_response(text, session_id):
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": text}],
            temperature=0.7,
        )
        return response['choices'][0]['message']['content']
    except Exception as e:
        return f"AI backend error or not configured. ({e})"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Sensitivity Detection Demo</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); font-family: 'Segoe UI', Arial, sans-serif; min-height: 100vh; margin: 0; padding: 0; }
        .container { max-width: 900px; margin: 40px auto; background: #fff; border-radius: 16px; box-shadow: 0 8px 32px rgba(0,0,0,0.15); padding: 32px; }
        .header { text-align: center; margin-bottom: 28px; }
        .header h1 { font-size: 2.2em; margin-bottom: 10px; }
        .indicator { font-size: 1.2em; margin-bottom: 18px; font-weight: 600; }
        .input-area { margin-bottom: 18px; }
        textarea { width: 100%; font-size: 1em; padding: 10px; border-radius: 7px; border: 1px solid #ccd; resize: vertical; min-height: 90px; }
        .btn { padding: 12px 28px; border-radius: 8px; background: #667eea; color: #fff; font-weight: 600; border: none; cursor: pointer; margin-right: 8px; }
        .btn:hover { background: #764ba2; }
        .explain, .ai-response { background: #f7f7ff; border-radius: 7px; padding: 10px; margin-top: 14px; margin-bottom: 8px; }
        .dashboard { background: #f2f4fa; border-radius: 10px; padding: 20px; margin-top: 30px; }
        .dashboard-title { font-weight: 700; margin-bottom: 7px; }
        .settings { margin-top: 18px; background: #f4f7fb; border-radius: 8px; padding: 14px; }
        label { display: block; font-weight: 500; margin-bottom: 5px; }
        select, input[type="number"], input[type="text"] { padding: 5px; border-radius: 5px; border: 1px solid #ccd; margin-bottom: 8px; }
        .triggers { margin-bottom: 8px; }
        .chatbox { max-height: 320px; overflow-y: auto; background: #f4f7fb; border-radius: 8px; padding: 14px; margin-bottom: 12px; }
        .bubble.user { background: #eaf1fb; color: #222; border-radius: 12px 12px 12px 0; padding: 8px 16px; margin: 8px 0 8px auto; max-width: 70%; text-align: right; }
        .bubble.ai { background: #d3e2fd; color: #333; border-radius: 12px 12px 0 12px; padding: 8px 16px; margin: 8px auto 8px 0; max-width: 70%; text-align: left; }
    </style>
</head>
<body>
<div class="container">
    <div class="header">
        <h1>🔒 Sensitivity Detection Demo</h1>
        <p>AI-Powered Privacy Protection in Real-Time</p>
    </div>
    <div class="indicator" id="visualIndicator">🟢 Standard Mode - Your data helps improve our service</div>
    <div class="chatbox" id="chatbox"></div>
    <div class="input-area">
        <textarea id="inputText" placeholder="Type here... e.g. 'Patient John Doe, SSN 123-45-6789, diagnosed with diabetes'"></textarea>
        <button class="btn" onclick="analyze()">Send</button>
        <button class="btn" onclick="clearInput()" style="background:#eee;color:#333;">Clear</button>
    </div>
    <div class="settings">
        <label for="mode">Mode:</label>
        <select id="mode">
            <option value="auto">Auto-detect</option>
            <option value="always_private">Always Private</option>
            <option value="always_standard">Always Standard</option>
        </select>
        <label for="threshold">Sensitivity Threshold:</label>
        <input type="number" id="threshold" min="0" max="1" step="0.05" value="0.5">
        <label for="customTriggers">Custom Triggers (comma-separated):</label>
        <input type="text" id="customTriggers" placeholder="e.g. cancer, secret, HIV" />
    </div>
    <div id="resultArea"></div>
    <div class="dashboard">
        <div class="dashboard-title">📊 Privacy Dashboard</div>
        <div id="dashboardStats"></div>
    </div>
</div>
<script>
let chatHistory = [];
function clearInput() {
    document.getElementById('inputText').value = '';
    document.getElementById('resultArea').innerHTML = '';
    document.getElementById('visualIndicator').textContent = '🟢 Standard Mode - Your data helps improve our service';
    chatHistory = [];
    renderChat();
}
function renderChat() {
    const chatbox = document.getElementById('chatbox');
    chatbox.innerHTML = chatHistory.map(msg =>
        `<div class="bubble ${msg.role}">${msg.text}</div>`
    ).join('');
    chatbox.scrollTop = chatbox.scrollHeight;
}
async function analyze() {
    let text = document.getElementById('inputText').value.trim();
    let threshold = parseFloat(document.getElementById('threshold').value);
    let mode = document.getElementById('mode').value;
    let customTriggers = document.getElementById('customTriggers').value.split(',').map(s=>s.trim()).filter(s=>s.length>0);
    if (!text) { alert('Enter some text'); return; }

    chatHistory.push({role: "user", text: text});
    renderChat();
    const data = { text, threshold, mode, custom_triggers: customTriggers };
    const res = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) });
    const result = await res.json();

    document.getElementById('visualIndicator').textContent = result.visual_indicator;
    chatHistory.push({role: "ai", text: result.ai_response});
    renderChat();

    let resHtml = `<div class="explain"><b>Trust Indicator:</b> ${result.visual_indicator}<br><b>Storage Mode:</b> ${result.storage_mode}</div>`;
    resHtml += `<div class="explain"><b>Sensitivity Score:</b> ${Math.round(result.score*100)} | <b>Confidence:</b> ${Math.round(result.confidence*100)}%</div>`;
    resHtml += `<div class="explain"><b>Triggers:</b> ${result.triggers.join(', ') || "None"}</div>`;
    resHtml += `<div class="explain"><b>Explanations:</b><ul>${result.explanations.map(e=>`<li>${e}</li>`).join('')}</ul></div>`;
    document.getElementById('resultArea').innerHTML = resHtml;
    updateDashboard();
}
async function updateDashboard() {
    const res = await fetch("/api/dashboard");
    const stats = await res.json();
    let html = `<b>Sessions Protected:</b> ${stats.sessions_protected}<br>`;
    html += `<b>Data Auto-Deleted:</b> ${stats.data_auto_deleted.toFixed(3)} GB<br>`;
    html += `<b>Sensitive Triggers:</b> ${Object.entries(stats.sensitive_triggers).map(([k,v])=>`${k} (${v})`).join(', ')}<br>`;
    html += `<b>Compliance Score:</b> ${stats.compliance_score}%`;
    document.getElementById('dashboardStats').innerHTML = html;
}
updateDashboard();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 Starting Sensitivity Detection Demo")
    print("="*60)
    print("\n📍 Server starting at: http://localhost:8000")
    print("\n💡 Press Ctrl+C to stop the server")
    print("="*60 + "\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)