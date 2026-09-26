"""MongoDB client lifecycle for the FastAPI application."""

from typing import Any

from pymongo import MongoClient

class MongoDBConnection:
    """Owns one MongoDB client and exposes the selected database."""

    def __init__(self, uri: str, database_name: str):
        self.uri = uri
        self.database_name = database_name
        self.client: MongoClient[Any] | None = None

    def connect(self) -> Any:
        """Connect to MongoDB and verify the server is reachable."""
        self.client = MongoClient(self.uri)
        self.client.admin.command("ping")
        return self.database

    @property
    def database(self) -> Any:
        if self.client is None:
            raise RuntimeError("MongoDB connection has not been opened")
        return self.client[self.database_name]

    def collection(self, name: str) -> Any:
        """Return a collection from the configured database."""
        return self.database[name]

    def close(self) -> None:
        """Close the client if it was opened."""
        if self.client is not None:
            self.client.close()
            self.client = None