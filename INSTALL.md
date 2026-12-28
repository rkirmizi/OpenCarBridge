# Installation and development

Clone the repository and check out `develop`. Install Git and Make, then follow the component guides.

- [Backend API](backend/INSTALL.md)
- [Firmware host tools](firmware/INSTALL.md)
- [Mobile](mobile/INSTALL.md)

From the root, `make setup dev` builds and starts the local API; `make test` runs backend and firmware checks. `make health` checks the API; `make down` stops it. No production deployment is supported yet.

See [debug policy](docs/debug-policy.md).

## Initial configuration

From the repository root, copy `.env.example` to `.env` and edit the values. `make setup` also creates the file if missing, without replacing existing configuration. Never commit `.env`.
