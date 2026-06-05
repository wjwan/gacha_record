import json
import uuid
from pathlib import Path
from typing import Optional
from datetime import datetime

from backend.models import PullRecord, PoolData, PoolType


class GachaDataManager:
    """Manage gacha pull data storage and merging"""

    @staticmethod
    def create_empty_pools() -> dict[PoolType, PoolData]:
        """Create empty pool data structures"""
        return {
            "limited": PoolData("limited", 0, []),
            "standard": PoolData("standard", 0, []),
            "arc": PoolData("arc", 0, []),
        }

    @staticmethod
    def records_to_dict(pools: dict[PoolType, PoolData]) -> dict:
        """Convert pool data to JSON-serializable dict"""
        return {
            pool_type: pool.to_dict()
            for pool_type, pool in pools.items()
        }

    @staticmethod
    def dict_to_records(data: dict) -> dict[PoolType, PoolData]:
        """Convert dict back to pool data structures"""
        pools = {}
        for pool_type in ["limited", "standard", "arc"]:
            pool_key = pool_type
            if pool_key not in data:
                pools[pool_type] = PoolData(pool_type, 0, [])
                continue

            pool_data = data[pool_key]
            records = [
                PullRecord(
                    timestamp=r["timestamp"],
                    name=r["name"],
                    rarity=r["rarity"],
                    item_type=r["item_type"],
                    pool_type=r["pool_type"]
                )
                for r in pool_data.get("records", [])
            ]
            pools[pool_type] = PoolData(
                pool_type,
                pool_data.get("total_pulls", len(records)),
                records
            )
        return pools

    @staticmethod
    def merge_records(
        existing: list[PullRecord],
        new: list[PullRecord]
    ) -> list[PullRecord]:
        """
        Merge new records with existing records, avoiding duplicates.
        Records are considered duplicates if they have same timestamp and name.
        """
        # Create lookup set for existing records
        existing_set = {(r.timestamp, r.name) for r in existing}

        # Add only new records that don't exist
        merged = existing.copy()
        for record in new:
            if (record.timestamp, record.name) not in existing_set:
                merged.append(record)

        # Sort by timestamp
        merged.sort(key=lambda r: r.timestamp)
        return merged

    @staticmethod
    def export_json(pools: dict[PoolType, PoolData]) -> str:
        """Export pools to JSON string"""
        data = GachaDataManager.records_to_dict(pools)
        return json.dumps(data, ensure_ascii=False, indent=2)

    @staticmethod
    def import_json(json_str: str) -> dict[PoolType, PoolData]:
        """Import pools from JSON string"""
        try:
            data = json.loads(json_str)
            return GachaDataManager.dict_to_records(data)
        except json.JSONDecodeError as e:
            print(f"JSON import error: {e}")
            return GachaDataManager.create_empty_pools()
