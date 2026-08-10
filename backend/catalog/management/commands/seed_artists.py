import json
from pathlib import Path

from django.core.management.base import BaseCommand

from catalog.models import Artist

SEED_PATH = Path(__file__).resolve().parents[2] / "data" / "artists_seed.json"


class Command(BaseCommand):
    help = "Load curated demo artists from artists_seed.json (idempotent)."

    def handle(self, *args, **options):
        if not SEED_PATH.exists():
            self.stderr.write(self.style.ERROR(f"Seed file not found: {SEED_PATH}"))
            return

        payload = json.loads(SEED_PATH.read_text(encoding="utf-8"))
        if not isinstance(payload, list):
            self.stderr.write(self.style.ERROR("Seed file must be a JSON array."))
            return

        created = 0
        skipped = 0
        for row in payload:
            name = (row.get("name") if isinstance(row, dict) else None) or ""
            name = name.strip()
            if not name:
                skipped += 1
                continue
            _, was_created = Artist.objects.get_or_create(name=name)
            if was_created:
                created += 1
            else:
                skipped += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"seed_artists: created={created}, skipped={skipped}, total_in_file={len(payload)}"
            )
        )
