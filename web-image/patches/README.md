# The chudmax patches on the vendored Strata tree (web-image/Dockerfile applies
# them after `COPY terminal/`, in its builder stage).
#
# 0001-mcp-retry.patch — the MCP hub's background reconnection retry with
# backoff (chudmax issue #38): a server whose initial `initialize` failed was
# left out for the pod's whole life; now one daemon retry loop per server
# re-attempts `_start()` (the same locked state machine) on an exponential
# backoff until the server is ready, the window expires or `close()` stops the
# loop. Settings: the config's "mcp" block gains `retry_initial_s` (5.0),
# `retry_max_s` (60.0) and `retry_window_s` (1800.0; 0 = off). Tests:
# web-image/tests/test_mcp_retry.py (run by .github/workflows/publish.yml).
#
# Base SHA protocol: this patch was derived from kingdonb/Strata at
# de34ebaa521d8f628b4bb1884e5c34101730299a (tag v0.2.21-mbp.rtx.1) — the SHA in
# .github/workflows/publish.yml's STRATA_PIN. A STRATA_PIN bump must re-derive
# this patch against the new tree: the build fails loudly when the hunks no
# longer apply, which is the guard against shipping a stale patch. Re-derive
# with: clone the new pin, apply the old patch (or port the change by hand),
# `git diff` the result, replace this file, and update this note.
