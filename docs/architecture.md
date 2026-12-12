# Architecture

`streamlit_app.py` is the deployment entrypoint and navigation router. `app/pages.py` contains page functions, `app/data.py` owns governed data access, and `app/ui.py` owns shared presentation.

Production upgrades: PostgreSQL, Microsoft Entra ID, role-based permissions, encrypted document storage, background jobs, structured UTC audit logs, model monitoring, and human approval signatures.
