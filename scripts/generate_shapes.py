from __future__ import annotations

import csv
import hashlib
import math
import re
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GTFS_DIR = ROOT / "gtfs_txt"
ZIP_PATH = ROOT / "gtfs_natal.zip"


def clean_id(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9_]+", "_", value)
    return value.strip("_")[:80]


def haversine_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1 = a
    lat2, lon2 = b
    radius = 6_371_000.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    x = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * radius * math.atan2(math.sqrt(x), math.sqrt(1 - x))


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    stops = {
        row["stop_id"]: (float(row["stop_lat"]), float(row["stop_lon"]))
        for row in read_csv(GTFS_DIR / "stops.txt")
    }
    trips = read_csv(GTFS_DIR / "trips.txt")

    stop_sequences: dict[str, list[tuple[int, str]]] = {}
    with (GTFS_DIR / "stop_times.txt").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            stop_sequences.setdefault(row["trip_id"], []).append(
                (int(row["stop_sequence"]), row["stop_id"])
            )

    shape_by_signature: dict[tuple[str, str, tuple[str, ...]], str] = {}
    shape_points: dict[str, list[str]] = {}

    for trip in trips:
        ordered = [
            stop_id
            for _, stop_id in sorted(stop_sequences.get(trip["trip_id"], []), key=lambda x: x[0])
            if stop_id in stops
        ]

        deduped: list[str] = []
        for stop_id in ordered:
            if not deduped or deduped[-1] != stop_id:
                deduped.append(stop_id)

        if len(deduped) < 2:
            trip["shape_id"] = ""
            continue

        signature = (trip["route_id"], trip.get("direction_id", ""), tuple(deduped))
        shape_id = shape_by_signature.get(signature)
        if shape_id is None:
            digest = hashlib.sha1("|".join(signature[2]).encode("utf-8")).hexdigest()[:10]
            base = clean_id(f"{trip['route_id']}_{trip.get('direction_id', '')}_{digest}")
            shape_id = f"SH_{base}"
            shape_by_signature[signature] = shape_id
            shape_points[shape_id] = deduped

        trip["shape_id"] = shape_id

    write_csv(GTFS_DIR / "trips.txt", list(trips[0].keys()), trips)

    shape_rows: list[dict[str, object]] = []
    for shape_id, stop_ids in sorted(shape_points.items()):
        distance = 0.0
        previous: tuple[float, float] | None = None
        for sequence, stop_id in enumerate(stop_ids, start=1):
            lat, lon = stops[stop_id]
            current = (lat, lon)
            if previous is not None:
                distance += haversine_m(previous, current)
            previous = current
            shape_rows.append(
                {
                    "shape_id": shape_id,
                    "shape_pt_lat": f"{lat:.6f}",
                    "shape_pt_lon": f"{lon:.6f}",
                    "shape_pt_sequence": sequence,
                    "shape_dist_traveled": f"{distance:.1f}",
                }
            )

    write_csv(
        GTFS_DIR / "shapes.txt",
        ["shape_id", "shape_pt_lat", "shape_pt_lon", "shape_pt_sequence", "shape_dist_traveled"],
        shape_rows,
    )

    members = [
        "agency.txt",
        "calendar.txt",
        "feed_info.txt",
        "routes.txt",
        "stops.txt",
        "trips.txt",
        "stop_times.txt",
        "shapes.txt",
    ]
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name in members:
            zf.write(GTFS_DIR / name, arcname=name)

    print(f"Trips atualizadas: {len(trips)}")
    print(f"Shapes geradas: {len(shape_points)}")
    print(f"Pontos em shapes.txt: {len(shape_rows)}")
    print(f"ZIP regravado: {ZIP_PATH}")


if __name__ == "__main__":
    main()
