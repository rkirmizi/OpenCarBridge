# Debug policy

Debug must default off, be explicitly enabled only in isolated development, and be rejected in production. Diagnostics must be sanitized and authorized. Never expose credentials, tokens, keys, personal data or bypass vehicle safety or authorization. Release mobile and firmware builds exclude developer interfaces. Runtime implementation and tests are pending.

Backend configuration now validates OCB_ENV and OCB_DEBUG at API startup. FastAPI traceback debug mode remains disabled. Diagnostic endpoints and mobile/firmware runtime implementation remain pending.
