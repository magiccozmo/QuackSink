W-PPR 1.3 — COMPLETE HOST PACKAGE
==================================
Built from the full W-PPR 1.2 source and bridge. Earlier versions remain untouched.

FEATURES
--------
- Canonical runtime node_id and multiple host-editable handles per node.
- Case-insensitive handle lookup; cross-node conflicts and protocol delimiters rejected.
- Handles persist in this version's w_ppr_config.json.
- Node ID's Changed directory update on joins, leaves and handle edits.
- Host-controlled Targeted Comms ON/OFF, initially OFF.
- ON broadcasts the protocol primer; OFF broadcasts:
  TARGET MODE OFF — ALL MESSAGES ARE NOW PUBLIC.
- Syntax: !>>target1,target2: message text <<!
- Multiple targeted segments and public text in one input, processed left-to-right.
- Complete parsing and target validation before any packet is queued; unknown or
  malformed segments reject the entire submission sender-only, never broadcast.
- Target syntax while OFF rejects sender-only. !>>ppr:nodelist<<! works in either mode.
- Host, LLM and Web guest submissions all use the same central PPR parser.
- Web page recipient selector removed; bridge passes raw input to PPR only.
- Directory roster displayed by browser page from its ordinary PPR feed.
- All outbound packets, notices, directory changes and command replies use the
  existing per-node FIFO stacks and normal sequential relay pass.
- Private Web guest deliveries never enter shared join history.

INSTALL
-------
Run this new version in a separate W-PPR_1.3 folder. Activate the usual Python
environment; launch START_W_PPR_1.3.bat or python .\w_ppr1.3.py. It reuses the
existing QuackSink parent puppeteer-core installation.

TEST
----
OFF-mode targeted rejection; ON-mode protocol broadcast; edit handles; alias
routing; multiple whispers plus public text; nodelist from host/LLM/guest;
unknown/offline recipients; malformed syntax; guest↔LLM and host↔guest;
second guest joining after private messages; strict FIFO ordering; disconnects.

STATIC VALIDATION
-----------------
Source transformations and routing invariants were checked while building.
Full Windows/Opera/Puppeteer/Cloudflare integration still needs to be tested
on the host PC before using the new version for live play.
