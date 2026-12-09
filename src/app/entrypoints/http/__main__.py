"""Запуск HTTP-сервера в контейнере."""

import subprocess

import uvicorn

from app.core.settings import get_settings


def main() -> None:
    """Применяет миграции по настройке и запускает Uvicorn."""
    settings = get_settings()
    if settings.postgres.RUN_MIGRATIONS:
        subprocess.run(["alembic", "upgrade", "head"], check=True)

    uvicorn.run(
        "app.entrypoints.http.main:create_app",
        factory=True,
        host=settings.app.HOST,
        port=settings.app.PORT,
    )


if __name__ == "__main__":
    main()
