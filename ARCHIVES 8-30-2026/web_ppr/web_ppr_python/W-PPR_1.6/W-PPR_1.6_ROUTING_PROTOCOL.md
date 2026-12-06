W-PPR 1.6 ROUTING AND STATE NOTES

Guest sockets connect to /ws and are tagged guest.
The Python host connects to /host and is tagged host.
The Worker verifies the HOST_SECRET Bearer token before proxying /host.
The Durable Object stores the room-active flag, SHA-256 password digest,
host connection ID, recipient directory and bounded public history. Per-socket
attachments preserve role and guest identity across Durable Object hibernation.

Guest join: /ws -> {type:join,name,password} -> joined event; Worker informs
Python with guest_joined. Guest messages become guest_message events delivered
to the Python host. Existing PPR code creates WebGuestNode and handles FIFO,
routing, target validation and relay execution.

PPR delivery: Python sends {type:deliver,client_id,message}; the Durable Object
finds that guest socket and forwards the exact message.

PPR public history uses {type:history,message}. Recipient changes use
{type:recipients,recipients}. Host heartbeat uses host_ping / host_pong.

OPEN COMMS creates a fresh room password and authenticates the host connection.
CLOSE COMMS invalidates the password and closes guest connections. Unexpected
host disconnect also closes the room. The Worker stores only the password hash.
