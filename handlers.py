from cryptography.fernet import Fernet
import threading
import time

class SensitiveHandler:
    def __init__(self):
        self.ephemeral_data = {}
        self.lock = threading.Lock()
        self.key = Fernet.generate_key()
        self.cipher = Fernet(self.key)

    def store_session(self, session_id, data):
        encrypted_data = self.cipher.encrypt(data.encode())
        with self.lock:
            self.ephemeral_data[session_id] = encrypted_data
        threading.Thread(target=self.auto_delete, args=(session_id,), daemon=True).start()

    def auto_delete(self, session_id):
        time.sleep(300)  # 5 minutes
        with self.lock:
            if session_id in self.ephemeral_data:
                del self.ephemeral_data[session_id]

    def get_session(self, session_id):
        with self.lock:
            data = self.ephemeral_data.get(session_id, None)
        if data:
            return self.cipher.decrypt(data).decode()
        return None

class StandardHandler:
    def __init__(self):
        self.conversation_history = []
        self.analytics = {}
        self.finetune_data = []

    def store_conversation(self, data):
        self.conversation_history.append(data)
        self.finetune_data.append(data)
        self.analytics['total'] = self.analytics.get('total', 0) + 1

    def get_stats(self):
        return {
            "total_conversations": len(self.conversation_history),
            "finetune_data": len(self.finetune_data),
            "analytics": self.analytics,
        }