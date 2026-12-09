"""Stop deployment jobs without replacing Gunicorn worker signal handlers."""

import signal
import sys

# keepalive=0 makes gunicorn force every response closed ("Connection: close"),
# so a client never pools a keep-alive connection the server may close later.
# Music Assistant POSTs /ma/push-url over its shared aiohttp pool, and aiohttp
# never retries a POST on a fresh connection: a pooled connection closed by the
# server surfaces as first-attempt playback failures - "Server disconnected" or
# "Connection reset by peer" (issue #55). A keepalive timeout only narrows that
# race (75s was tried in 1.3.6 and did not eliminate it); upstream Music
# Assistant now also retries the push once (music-assistant/server#8697, in
# 2.11). Requests here are short and infrequent, so closing each is cheap.
keepalive = 0


def worker_exit(_server, _worker):
    module = sys.modules.get("app")
    if module is not None:
        module.shutdown_setup_children(signal.SIGTERM)


# OAuth authorization codes must not appear in access logs (omit query strings).
access_log_format = '%(h)s %(l)s %(u)s [%(t)s] "%(m)s %(U)s %(H)s" %(s)s %(b)s %(L)s'
