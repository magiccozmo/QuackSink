# W-PPR 1.5.1 Routing Protocol

The routing protocol is unchanged from W-PPR 1.3. This release adds a provider-specific
SpicyChat response-capture adapter; it does not change message routing or packet grammar.

Each connected node has one canonical runtime node_id and one or more host-editable
handles. Alias matching is case-insensitive and aliases must be unique across nodes.

Grammar: `!>>target1,target2: payload <<!`
The first colon separates recipients from payload; comma-separated handles are
supported. Multiple targeted segments and plain public text may coexist.
Text outside targeted segments is public. Colons and commas inside payloads are text.

Targeted mode is host-controlled and defaults OFF. ON broadcasts the protocol
primer. OFF broadcasts exactly:
`TARGET MODE OFF — ALL MESSAGES ARE NOW PUBLIC.`
Targeted segments while OFF are rejected sender-only. The command
`!>>ppr:nodelist<<!` works in either mode.

PPR parses and resolves every recipient in the complete submission before queueing
any packet. Malformed segments or unknown/offline targets reject the whole turn.
No partial dispatch or public fallback. Multiple aliases for one node deduplicate.

Public messages, targeted packets, mode notices, directory changes, and relay
command replies all use the existing per-node FIFO stacks and sequential relay pass.
The bridge passes raw guest text to PPR only. Private Web guest deliveries are never
included in shared join history.

Transport remains unchanged from W-PPR 1.4.1: remotely-managed named Cloudflare Tunnel on fixed origin
127.0.0.1:8765. The W-PPR 1.3 browser page remains compatible.

## SpicyChat response capture added in 1.5.1

Before each SpicyChat message is submitted, W-PPR installs passive observers for
page `fetch` and `XMLHttpRequest` calls. It watches successful POST requests whose
path contains the `chat` or `story-chat` endpoint segment. It clones/parses the
response without modifying the request or the site's response, and records only
the server response's `message.id` and nonempty `message.content`.

A response is eligible only when its request began after the current submission's
capture cursor and its message ID was not present in the baseline. The SpicyChat
wait/handshake path consumes this verified network payload and does not fall back
to generic visible DOM message text. The existing Enter submission fallback is
unchanged.

The deployed W-PPR browser page, Cloudflare Worker, and `web_ppr_bridge.py` are
not modified by this release.
