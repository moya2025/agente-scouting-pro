import hashlib
import json
import time
import secrets
from dataclasses import dataclass

def digest_request(provider,model,purpose,payload):
    return hashlib.sha256(json.dumps([provider,model,purpose,payload],ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

@dataclass(frozen=True)
class Approval:
    token: str
    digest: str
    expires: float

class ProviderPolicy:
    def __init__(self):
        self.enabled=set()
        self.pending={}
    def enable(self,provider):
        if provider not in {"openai","anthropic","gemini"}:raise ValueError("Unknown provider")
        self.enabled.add(provider)
    def disable(self,provider):
        self.enabled.discard(provider)
        self.pending={k:v for k,v in self.pending.items() if v[0]!=provider}
    def preview(self,provider,model,purpose,payload):
        if provider not in self.enabled:raise PermissionError("External provider disabled")
        if not model or not purpose:raise ValueError("Explicit model and purpose required")
        return {"provider":provider,"model":model,"purpose":purpose,"payload":payload,"digest":digest_request(provider,model,purpose,payload)}
    def approve(self,preview,confirmed):
        if confirmed is not True:raise PermissionError("Human confirmation required")
        p=preview["provider"]
        expected=digest_request(p,preview["model"],preview["purpose"],preview["payload"])
        if p not in self.enabled or expected!=preview["digest"]:raise PermissionError("Invalid preview")
        a=Approval(secrets.token_hex(32),expected,time.monotonic()+120)
        self.pending[a.token]=(p,a)
        return a
    def authorize_once(self,provider,model,purpose,payload,approval):
        record=self.pending.pop(approval.token,None)
        if provider not in self.enabled or record!=(provider,approval) or time.monotonic()>approval.expires or approval.digest!=digest_request(provider,model,purpose,payload):
            raise PermissionError("Approval absent, expired, changed or revoked")
        return True

# No HTTP transport in this slice. An in-process caller is not an authenticated human.
