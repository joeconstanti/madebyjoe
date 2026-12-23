---
name: preview
description: "Open this checkout's local website or app in the coding agent's shared preview pane. Use for /preview; works for static and framework projects."
---

# preview

Read `.agents/jstack/rules.md` first and apply it.

1. **Find the app.** Get the route, source root, start command and URL from
   project.json, docs, package scripts and framework config. Prefer the source
   dev server. Label a production-build preview as one. A static site with no
   documented server can use `python3 -m http.server --bind 127.0.0.1`; it
   does not run Apache redirects, headers or production CSP.
2. **Reuse with care.** Check existing preview tabs and listeners. Reuse a
   server only after you confirm that it runs this checkout's configured
   command. Do not stop another project's server or assume that a busy
   default port is this app.
3. **Start if needed.** Use a free port and a harness-managed terminal or
   session. For this project, pass `--port PORT` if the default port is busy.
   Record the command, working directory, session and actual URL. If
   dependencies are missing, report what setup is needed instead of installing
   them blindly.
4. **Open.** Use the harness's shared preview tool (in T3: `preview_status`,
   then `preview_open` with `open: true`). Open the requested route or the
   homepage. Check the rendered page and console, and confirm the pane is
   visible. If T3 reports it hidden, request it open again and check the state.
   Leave the tab on the route you opened. With no preview pane, use an available
   browser or give the URL, and say so.

Report the URL, source or build mode, and whether the pane opened. Keep a
requested preview running for the user.
