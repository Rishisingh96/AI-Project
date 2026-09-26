# MongoDB database layer

This folder contains MongoDB document schemas and repositories.

## Connection setup

`Database/connection.py` owns the MongoDB client lifecycle. `main.py` opens the
client during FastAPI startup, stores the connection and candidate repository in
`app.state`, creates candidate indexes, and closes the client during shutdown.

Set `MONGODB_URI` and `MONGODB_DATABASE` in `.env` before starting the API.
