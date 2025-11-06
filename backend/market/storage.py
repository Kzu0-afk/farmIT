from __future__ import annotations

import uuid
from typing import Optional

from django.conf import settings

try:
    from supabase import create_client  # type: ignore
except Exception:  # pragma: no cover - supabase optional
    create_client = None  # type: ignore


class SupabaseStorageClient:
    def __init__(self) -> None:
        self.url = settings.SUPABASE_URL
        self.key = settings.SUPABASE_SERVICE_KEY
        self.bucket = settings.SUPABASE_BUCKET
        self._client = None
        if self.url and self.key and create_client is not None:
            self._client = create_client(self.url, self.key)

    @property
    def is_configured(self) -> bool:
        return self._client is not None

    def upload_image(self, file_bytes: bytes, content_type: str) -> Optional[str]:
        if not self.is_configured:
            return None
        storage = self._client.storage.from_(self.bucket)
        path = f"products/{uuid.uuid4().hex}.jpg"
        storage.upload(path, file_bytes, {'content-type': content_type})
        public_url = storage.get_public_url(path)
        return public_url


