# Security policy

Aiden Yeung maintains the current development branch of [Rhystic Math](https://github.com/voraiden/rhystic-quant-math). No production release or support window has been designated.

For sensitive findings, use GitHub private vulnerability reporting if available. Otherwise contact the maintainer through a private channel listed on [the maintainer profile](https://github.com/voraiden). If no private channel is available, request one in an issue without including sensitive details. Include the revision, affected interface, impact and a minimal synthetic reproduction. Remove secrets, account identifiers, datasets and private model transcripts.

Keep the local REST service on loopback. Treat external model requests, generated tool arguments and restored session files as untrusted. Review inputs, units and warnings before using a result. Never put brokerage credentials or live order execution behind this library. Report numerical issues separately with a reproducible test case and expected value.
