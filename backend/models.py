from dataclasses import dataclass
from typing import Literal


PoolType = Literal["limited", "standard", "arc"]
RarityType = Literal["gray", "purple", "gold"]


@dataclass
class PullRecord:
    """Single gacha pull record"""
    timestamp: str
    name: str
    rarity: RarityType
    item_type: str  # "character" or "weapon"
    pool_type: PoolType


@dataclass
class PoolData:
    """Complete pull data for one pool"""
    pool_type: PoolType
    total_pulls: int
    records: list[PullRecord]

    def to_dict(self):
        return {
            "pool_type": self.pool_type,
            "total_pulls": self.total_pulls,
            "records": [
                {
                    "timestamp": r.timestamp,
                    "name": r.name,
                    "rarity": r.rarity,
                    "item_type": r.item_type,
                    "pool_type": r.pool_type,
                }
                for r in self.records
            ]
        }
