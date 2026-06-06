import json
import uuid
import re
from pathlib import Path
from typing import Optional
from datetime import datetime

from backend.models import PullRecord, PoolData, PoolType


class CatalogManager:
    """Manages game item catalog (characters, weapons)"""
    
    _instance = None
    _catalog = None
    _golden_items = set()
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._catalog is None:
            self._load_catalog()
    
    def _load_catalog(self):
        """Load catalog from data files"""
        data_dir = Path(__file__).parent.parent.parent / "data"
        
        # Parse catalog.js
        self._catalog = {
            "characters": {},
            "weapons": {}
        }
        
        catalog_file = data_dir / "catalog.js"
        if catalog_file.exists():
            try:
                content = catalog_file.read_text(encoding='utf-8-sig')
                # Extract JSON from window.NTE_CATALOG = {...}
                json_str = content.split('=', 1)[1].strip().rstrip(';')
                data = json.loads(json_str)
                
                for char in data.get("characters", []):
                    self._catalog["characters"][char["name"]] = char
                
                for weapon in data.get("weapons", []):
                    self._catalog["weapons"][weapon["name"]] = weapon
            except Exception as e:
                print(f"Warning: Failed to parse catalog.js: {e}")
        
        # Load golden characters
        golden_chars_file = data_dir / "golden_chars.txt"
        if golden_chars_file.exists():
            try:
                content = golden_chars_file.read_text(encoding='utf-8')
                for line in content.strip().split('\n'):
                    name = line.strip()
                    if name:
                        self._golden_items.add(name)
            except Exception as e:
                print(f"Warning: Failed to load golden_chars.txt: {e}")
        
        # Load golden weapons
        weapons_file = data_dir / "weapons.txt"
        if weapons_file.exists():
            try:
                content = weapons_file.read_text(encoding='utf-8')
                for line in content.strip().split('\n'):
                    name = line.strip().replace(' [UP]', '')
                    if name:
                        self._golden_items.add(name)
            except Exception as e:
                print(f"Warning: Failed to load weapons.txt: {e}")
    
    def is_golden(self, name: str) -> bool:
        """Check if item is golden rarity"""
        return name in self._golden_items
    
    def get_character(self, name: str) -> Optional[dict]:
        """Get character metadata"""
        return self._catalog["characters"].get(name)
    
    def get_weapon(self, name: str) -> Optional[dict]:
        """Get weapon metadata"""
        return self._catalog["weapons"].get(name)
    
    def get_all_character_names(self) -> list:
        """Get all known character names"""
        return list(self._catalog["characters"].keys())
    
    def get_all_weapon_names(self) -> list:
        """Get all known weapon names"""
        return list(self._catalog["weapons"].keys())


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
