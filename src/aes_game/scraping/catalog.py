"""Asset catalog - SQLite database for asset metadata."""

import json
import sqlite3
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from aes_game.scraping.itch import AssetMetadata

SCHEMA = """
CREATE TABLE IF NOT EXISTS assets (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT,
    author_url TEXT,
    description TEXT,
    license TEXT,
    tags TEXT,  -- JSON array
    preview_images TEXT,  -- JSON array
    download_url TEXT,
    page_url TEXT,
    file_formats TEXT,  -- JSON array
    file_size TEXT,
    updated TEXT,
    local_path TEXT,  -- Path after download
    downloaded_at TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_assets_license ON assets(license);
CREATE INDEX IF NOT EXISTS idx_assets_tags ON assets(tags);
CREATE INDEX IF NOT EXISTS idx_assets_local ON assets(local_path);

CREATE TABLE IF NOT EXISTS usage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id TEXT NOT NULL,
    game_project TEXT NOT NULL,
    scene TEXT,
    node_type TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (asset_id) REFERENCES assets(id)
);

CREATE TABLE IF NOT EXISTS manifests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_project TEXT NOT NULL,
    manifest_yaml TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""


@dataclass
class CatalogAsset:
    """Asset in the catalog."""

    id: str
    title: str
    author: str
    author_url: str
    description: str
    license: str
    tags: list[str]
    preview_images: list[str]
    download_url: str | None
    page_url: str
    file_formats: list[str]
    file_size: str | None
    updated: str | None
    local_path: str | None
    downloaded_at: str | None


class AssetCatalog:
    """SQLite-based asset catalog."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        """Initialize database schema."""
        with self._conn() as conn:
            conn.executescript(SCHEMA)

    @contextmanager
    def _conn(self) -> Generator[sqlite3.Connection, None, None]:
        """Get database connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def add_asset(self, asset: AssetMetadata) -> bool:
        """Add or update asset in catalog."""
        with self._conn() as conn:
            cursor = conn.execute(
                """
                INSERT OR REPLACE INTO assets
                (id, title, author, author_url, description, license, tags,
                 preview_images, download_url, page_url, file_formats, file_size, updated)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    asset.id,
                    asset.title,
                    asset.author,
                    asset.author_url,
                    asset.description,
                    asset.license,
                    json.dumps(asset.tags),
                    json.dumps([str(u) for u in asset.preview_images]),
                    str(asset.download_url) if asset.download_url else None,
                    str(asset.page_url),
                    json.dumps(asset.file_formats),
                    asset.file_size,
                    asset.updated,
                ),
            )
            return cursor.rowcount > 0

    def get_asset(self, asset_id: str) -> CatalogAsset | None:
        """Get asset by ID."""
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM assets WHERE id = ?", (asset_id,)).fetchone()
            return self._row_to_asset(row) if row else None

    def search_assets(
        self,
        licenses: list[str] | None = None,
        tags: list[str] | None = None,
        author: str | None = None,
        limit: int = 100,
    ) -> list[CatalogAsset]:
        """Search assets with filters."""
        query = "SELECT * FROM assets WHERE 1=1"
        params: list[Any] = []

        if licenses:
            placeholders = ",".join("?" * len(licenses))
            query += f" AND license IN ({placeholders})"
            params.extend(licenses)

        if tags:
            for tag in tags:
                query += " AND tags LIKE ?"
                params.append(f"%{tag}%")

        if author:
            query += " AND author LIKE ?"
            params.append(f"%{author}%")

        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)

        with self._conn() as conn:
            rows = conn.execute(query, params).fetchall()
            return [self._row_to_asset(row) for row in rows]

    def mark_downloaded(self, asset_id: str, local_path: Path) -> None:
        """Mark asset as downloaded with local path."""
        import datetime

        with self._conn() as conn:
            conn.execute(
                """
                UPDATE assets
                SET local_path = ?, downloaded_at = ?
                WHERE id = ?
            """,
                (str(local_path), datetime.datetime.now(tz=datetime.UTC).isoformat(), asset_id),
            )

    def record_usage(
        self,
        asset_id: str,
        game_project: str,
        scene: str | None = None,
        node_type: str | None = None,
    ) -> None:
        """Record asset usage in a game project."""
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO usage (asset_id, game_project, scene, node_type)
                VALUES (?, ?, ?, ?)
            """,
                (asset_id, game_project, scene, node_type),
            )

    def get_usage(self, game_project: str) -> list[dict[str, Any]]:
        """Get all asset usage for a game project."""
        with self._conn() as conn:
            rows = conn.execute(
                """
                SELECT u.*, a.title, a.license, a.author
                FROM usage u
                JOIN assets a ON u.asset_id = a.id
                WHERE u.game_project = ?
            """,
                (game_project,),
            ).fetchall()
            return [dict(row) for row in rows]

    def save_manifest(self, game_project: str, manifest_yaml: str) -> None:
        """Save asset manifest for a game project."""
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO manifests (game_project, manifest_yaml)
                VALUES (?, ?)
            """,
                (game_project, manifest_yaml),
            )

    def get_latest_manifest(self, game_project: str) -> str | None:
        """Get latest manifest for a game project."""
        with self._conn() as conn:
            row = conn.execute(
                """
                SELECT manifest_yaml FROM manifests
                WHERE game_project = ?
                ORDER BY created_at DESC LIMIT 1
            """,
                (game_project,),
            ).fetchone()
            return row[0] if row else None

    def _row_to_asset(self, row: sqlite3.Row) -> CatalogAsset:
        """Convert database row to CatalogAsset."""
        import json

        return CatalogAsset(
            id=row["id"],
            title=row["title"],
            author=row["author"],
            author_url=row["author_url"],
            description=row["description"],
            license=row["license"],
            tags=json.loads(row["tags"]) if row["tags"] else [],
            preview_images=json.loads(row["preview_images"]) if row["preview_images"] else [],
            download_url=row["download_url"],
            page_url=row["page_url"],
            file_formats=json.loads(row["file_formats"]) if row["file_formats"] else [],
            file_size=row["file_size"],
            updated=row["updated"],
            local_path=row["local_path"],
            downloaded_at=row["downloaded_at"],
        )

    def get_stats(self) -> dict[str, Any]:
        """Get catalog statistics."""
        with self._conn() as conn:
            total = conn.execute("SELECT COUNT(*) FROM assets").fetchone()[0]
            downloaded = conn.execute("SELECT COUNT(*) FROM assets WHERE local_path IS NOT NULL").fetchone()[0]
            licenses = conn.execute("SELECT license, COUNT(*) FROM assets GROUP BY license").fetchall()
            return {
                "total": total,
                "downloaded": downloaded,
                "licenses": {row[0]: row[1] for row in licenses},
            }


def open_catalog(db_path: Path) -> AssetCatalog:
    """Open or create asset catalog."""
    return AssetCatalog(db_path)
