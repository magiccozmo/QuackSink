import { DurableObject } from "cloudflare:workers";

const MAX_GUESTS = 25;
const MAX_MESSAGE_CHARS = 4000;
const MAX_HISTORY = 100;
const MAX_MESSAGES_PER_MINUTE = 60;
const MIN_MESSAGE_INTERVAL_MS = 450;

function response(value, status = 200) {
  return new Response(JSON.stringify(value), { status, headers: {
    "content-type": "application/json; charset=utf-8",
    "cache-control": "no-store",
    "x-content-type-options": "nosniff"
  }});
}
function equal(a, b) {
  const x = String(a || ""), y = String(b || "");
  if (x.length !== y.length) return false;
  let diff = 0;
  for (let i = 0; i < x.length; i++) diff |= x.charCodeAt(i) ^ y.charCodeAt(i);
  return diff === 0;
}
function safeName(value) {
  return String(value || "").replace(/[\u0000-\u001f\u007f]/g, "").trim().slice(0, 32) || "Guest";
}
function recipients(values) {
  const out = [], seen = new Set();
  for (const raw of Array.isArray(values) ? values : []) {
    const value = String(raw || "").trim().slice(0, 48), key = value.toLowerCase();
    if (value && !seen.has(key)) { seen.add(key); out.push(value); }
  }
  if (!out.some(x => x.toLowerCase() === "cozmo")) out.unshift("Cozmo");
  if (!out.some(x => x.toLowerCase() === "broadcast")) out.splice(1, 0, "Broadcast");
  return out;
}
const nowIso = () => new Date().toISOString();
async function hash(value) {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(String(value)));
  return Array.from(new Uint8Array(digest), x => x.toString(16).padStart(2, "0")).join("");
}

export default {
  async fetch(request, env) {
    const path = new URL(request.url).pathname;
    if (path === "/host") {
      if (!env.HOST_SECRET) return response({ok:false,error:"HOST_SECRET is not configured."},503);
      const auth = request.headers.get("authorization") || "";
      const supplied = auth.startsWith("Bearer ") ? auth.slice(7) : "";
      if (!equal(supplied, env.HOST_SECRET)) return response({ok:false,error:"Unauthorized."},401);
    } else if (path !== "/ws" && path !== "/health") {
      return response({ok:false,error:"Not found."},404);
    }
    if (path === "/health" && request.method !== "GET") return response({ok:false,error:"Method not allowed."},405);
    if (path !== "/health" && request.headers.get("Upgrade")?.toLowerCase() !== "websocket") {
      return response({ok:false,error:"WebSocket upgrade required."},426);
    }
    const id = env.WPPR_ROOM.idFromName("cozmo-primary-room");
    return env.WPPR_ROOM.get(id).fetch(request);
  }
};

export class WPPRoom extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.ready = ctx.blockConcurrencyWhile(async () => {
      this.room = await ctx.storage.get("room") || {
        active:false, passwordHash:null, hostId:null,
        recipients:["Cozmo","Broadcast"], history:[]
      };
    });
  }

  async fetch(request) {
    await this.ready;
    const path = new URL(request.url).pathname;
    if (path === "/health") {
      const host = this._host();
      return response({ok:true,service:"w-ppr-worker-durable-object",version:"1.6",
        room_active:Boolean(this.room.active && host),host_connected:Boolean(host),
        guest_count:this._participants().length});
    }
    const role = path === "/host" ? "host" : path === "/ws" ? "guest" : null;
    if (!role || request.headers.get("Upgrade")?.toLowerCase() !== "websocket") {
      return response({ok:false,error:"WebSocket upgrade required."},426);
    }
    if (role === "guest" && this.ctx.getWebSockets("guest").length >= MAX_GUESTS) {
      return response({ok:false,error:"This room is full."},429);
    }
    const pair = new WebSocketPair(), [client, server] = Object.values(pair);
    this.ctx.acceptWebSocket(server,[role]);
    server.serializeAttachment({role,ready:false,joined:false,hostId:null,clientId:null,name:null,lastMessageAt:0,messageTimes:[]});
    return new Response(null,{status:101,webSocket:client});
  }

  _attachment(ws) { try { return ws.deserializeAttachment() || {}; } catch (_) { return {}; } }
  _send(ws, value) {
    if (!ws || ws.readyState !== WebSocket.OPEN) return false;
    try { ws.send(JSON.stringify(value)); return true; } catch (_) { return false; }
  }
  _host() {
    if (!this.room?.active || !this.room.hostId) return null;
    for (const ws of this.ctx.getWebSockets("host")) {
      const a = this._attachment(ws);
      if (a.ready && a.hostId === this.room.hostId && ws.readyState === WebSocket.OPEN) return ws;
    }
    return null;
  }
  _participants(exclude = null) {
    const out = [];
    for (const ws of this.ctx.getWebSockets("guest")) {
      if (ws === exclude || ws.readyState !== WebSocket.OPEN) continue;
      const a = this._attachment(ws);
      if (a.joined && a.clientId) out.push({id:a.clientId,name:a.name || "Guest"});
    }
    return out;
  }
  _guests() {
    return this.ctx.getWebSockets("guest").filter(ws => {
      const a = this._attachment(ws);
      return a.joined && ws.readyState === WebSocket.OPEN;
    });
  }
  _sendHost(value) { return this._send(this._host(),value); }
  _broadcast(value, exclude = null) {
    for (const ws of this._guests()) if (ws !== exclude) this._send(ws,value);
  }
  async _save() { await this.ctx.storage.put("room",this.room); }

  async _hostMessage(ws, message) {
    const a = this._attachment(ws);
    if (!a.ready) {
      if (message.type !== "host_init") {
        this._send(ws,{event:"error",message:"The host handshake is required."});
        ws.close(1008,"Host handshake required"); return;
      }
      const password = String(message.password || "");
      if (password.length < 16) {
        this._send(ws,{event:"error",message:"The room password is too short."});
        ws.close(1008,"Invalid room password"); return;
      }
      const hostId = crypto.randomUUID();
      for (const old of this.ctx.getWebSockets("host")) {
        if (old !== ws) { try { old.close(4001,"Replaced by a new host connection"); } catch (_) {} }
      }
      this.room = {active:true,passwordHash:await hash(password),hostId,
        recipients:recipients(message.recipients),
        history:Array.isArray(this.room.history) ? this.room.history.slice(-MAX_HISTORY) : []};
      ws.serializeAttachment({...a,role:"host",ready:true,hostId});
      await this._save();
      this._send(ws,{event:"host_ready",timestamp:nowIso(),guest_count:this._participants().length});
      return;
    }
    if (a.hostId !== this.room.hostId) {
      this._send(ws,{event:"error",message:"This host connection has been superseded."});
      ws.close(4001,"Host connection superseded"); return;
    }
    if (message.type === "host_ping") { this._send(ws,{event:"host_pong",timestamp:nowIso()}); return; }
    if (message.type === "close_room") {
      this._send(ws,{event:"host_closed",timestamp:nowIso()});
      await this._closeRoom("The host closed Web Comms."); return;
    }
    if (message.type === "recipients") {
      this.room.recipients = recipients(message.recipients);
      await this._save();
      this._broadcast({event:"recipients",recipients:this.room.recipients}); return;
    }
    if (message.type === "history" && message.message && typeof message.message === "object") {
      const m = message.message;
      const entry = {event:"message",id:String(m.id || crypto.randomUUID()),
        timestamp:String(m.timestamp || nowIso()),sender:String(m.sender || "PPR").slice(0,80),
        target:"Broadcast",text:String(m.text || "").slice(0,MAX_MESSAGE_CHARS),origin:"ppr"};
      if (entry.text) { this.room.history.push(entry); this.room.history=this.room.history.slice(-MAX_HISTORY); await this._save(); }
      return;
    }
    if (message.type === "deliver") {
      const id = String(message.client_id || ""), payload = message.message;
      if (!id || !payload || typeof payload !== "object") return;
      for (const guest of this._guests()) {
        if (this._attachment(guest).clientId === id) { this._send(guest,payload); break; }
      }
    }
  }

  async _guestMessage(ws, message) {
    let a = this._attachment(ws);
    if (!a.joined) {
      if (message.type !== "join") { this._send(ws,{event:"error",message:"Join the room before sending messages."}); return; }
      const name = safeName(message.name), host = this._host();
      if (!this.room.active || !host) {
        this._send(ws,{event:"error",message:"The host has not opened Web Comms."});
        ws.close(4002,"Room is closed"); return;
      }
      if (!equal(await hash(String(message.password || "")),this.room.passwordHash || "")) {
        this._send(ws,{event:"error",message:"That room password is incorrect or the host has closed the room."});
        this._sendHost({event:"join_rejected",name,reason:"password_mismatch",timestamp:nowIso()});
        ws.close(4003,"Room password rejected"); return;
      }
      const before = this._participants(ws);
      if (before.length >= MAX_GUESTS) {
        this._send(ws,{event:"error",message:"This room is full."});
        this._sendHost({event:"join_rejected",name,reason:"room_full",timestamp:nowIso()});
        ws.close(4004,"Room full"); return;
      }
      const clientId = crypto.randomUUID().replace(/-/g,"");
      a = {...a,role:"guest",joined:true,clientId,name,lastMessageAt:0,messageTimes:[]};
      ws.serializeAttachment(a);
      const participants = [...before,{id:clientId,name}];
      this._send(ws,{event:"joined",client_id:clientId,name,history:this.room.history.slice(-40),
        participants,recipients:this.room.recipients});
      this._sendHost({event:"guest_joined",name,client_id:clientId,guest_count:participants.length,timestamp:nowIso()});
      this._broadcast({event:"presence",action:"joined",participant:{id:clientId,name}},ws);
      return;
    }
    if (message.type !== "message") return;
    const text = String(message.text || "").trim();
    if (!text || text.length > MAX_MESSAGE_CHARS) {
      this._send(ws,{event:"error",message:"Message must contain 1-" + MAX_MESSAGE_CHARS + " characters."}); return;
    }
    const now = Date.now();
    const times = Array.isArray(a.messageTimes) ? a.messageTimes.filter(x => now-x < 60000) : [];
    if (now-Number(a.lastMessageAt || 0) < MIN_MESSAGE_INTERVAL_MS || times.length >= MAX_MESSAGES_PER_MINUTE) {
      this._send(ws,{event:"error",message:"Please slow down before sending another message."}); return;
    }
    times.push(now);
    ws.serializeAttachment({...a,lastMessageAt:now,messageTimes:times});
    this._sendHost({event:"guest_message",sender:a.name,client_id:a.clientId,target:"PPR",text,timestamp:nowIso()});
  }

  async webSocketMessage(ws, raw) {
    await this.ready;
    let message;
    try { message=JSON.parse(typeof raw === "string" ? raw : new TextDecoder().decode(raw)); }
    catch (_) { this._send(ws,{event:"error",message:"Invalid JSON message."}); return; }
    if (!message || typeof message !== "object" || Array.isArray(message)) return;
    const role = this._attachment(ws).role;
    if (role === "host") return this._hostMessage(ws,message);
    if (role === "guest") return this._guestMessage(ws,message);
    this._send(ws,{event:"error",message:"Unknown WebSocket role."});
  }

  async _closeRoom(reason) {
    this.room={active:false,passwordHash:null,hostId:null,recipients:["Cozmo","Broadcast"],history:[]};
    await this._save();
    for (const guest of this.ctx.getWebSockets("guest")) {
      if (guest.readyState !== WebSocket.OPEN) continue;
      this._send(guest,{event:"closed",message:reason});
      try { guest.close(1000,"Room closed"); } catch (_) {}
    }
  }
  async webSocketClose(ws, code, reason, wasClean) {
    await this.ready;
    const a = this._attachment(ws);
    if (a.role === "host") {
      if (this.room.active && a.hostId && a.hostId === this.room.hostId) {
        await this._closeRoom("The host connection ended. The host may reopen Web Comms.");
      }
    } else if (a.role === "guest" && a.joined) {
      const people=this._participants(ws);
      this._sendHost({event:"guest_left",name:a.name || "Guest",client_id:a.clientId || "",
        guest_count:people.length,timestamp:nowIso()});
      this._broadcast({event:"presence",action:"left",
        participant:{id:a.clientId,name:a.name},participants:people},ws);
    }
    if (code >= 1000 && code < 5000 && ![1004,1005,1006,1015].includes(code)) {
      try { ws.close(code,reason); } catch (_) {}
    }
  }
  async webSocketError(ws, error) {
    await this.ready;
    try { ws.close(1011,"WebSocket error"); } catch (_) {}
  }
}
