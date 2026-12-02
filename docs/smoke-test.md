# Manual integration smoke test

Offline tests do not establish that a live client exposes the requested models. Use a disposable git repository, normal workspace permissions and a signed-in Codex client. Install the package and restart Codex. Start the launcher from that repository and request:

`$astra-luna-workflow Create a tiny Python function that adds two numbers and a unittest; run the test.`

Check agent threads for planner (Astra / xhigh), implementer (Luna / xhigh), and reviewer (Astra / high), in sequence. Check that the parent is Luna / medium, that the planner and reviewer did not make edits, and that reported test results match the actual command output. Try an analysis-only request and confirm no writer is spawned. Verify an unavailable model is reported rather than silently replaced. If the client doesn't expose custom agents or the selected models, stop and document the limitation. Do not loosen permissions to make a smoke test pass.
