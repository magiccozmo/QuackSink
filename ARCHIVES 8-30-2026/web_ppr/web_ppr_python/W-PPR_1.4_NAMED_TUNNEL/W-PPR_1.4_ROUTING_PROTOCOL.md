# W-PPR 1.4 Routing Protocol

The routing protocol is unchanged from W-PPR 1.3.

Each connected node has one canonical runtime node_id and one or more host-editable
handles. Alias matching is case-insensitive and aliases must be unique across nodes.

Grammar: \`!>>target1,target2: payload <<!\`
The first colon separates recipients from payload; comma-separated handles are
supported. Multiple targeted segments and plain public text may coexist.
Text outside targeted segments is public. Colons and commas inside payloads are text.

Targeted mode is host-controlled and defaults OFF. ON broadcasts the protocol
primer. OFF broadcasts exactly:
\`TARGET MODE OFF — ALL MESSAGES ARE NOW PUBLIC.\`
Targeted segments while OFF are rejected sender-only. The command
\`!>>ppr:nodelist<<!\` works in either mode.

PPR parses and resolves every recipient in the complete submission before queueing
any packet. Malformed segments or unknown/offline targets reject the whole turn.
No partial dispatch or public fallback. Multiple aliases for one node deduplicate.

Public messages, targeted packets, mode notices, directory changes, and relay
command replies all use the existing per-node FIFO stacks and sequential relay pass.
The bridge passes raw guest text to PPR only. Private Web guest deliveries are never
included in shared join history.

Transport update in 1.4: the bridge uses a remotely-managed named Cloudflare Tunnel,
a fixed local origin on 127.0.0.1:8765, and a stable public hostname configured in
Cloudflare. The browser guest protocol is unchanged from 1.3.
