import json
import re
from pathlib import Path
from typing import Optional
from datetime import datetime
from PIL import Image
import cv2
import numpy as np
from rapidocr_onnxruntime import RapidOCR

from backend.models import PullRecord, PoolType, RarityType
from backend.utils.data_manager import CatalogManager


class GachaOCR:
    """OCR extraction for gacha screenshots"""

    def __init__(self):
        self.ocr = RapidOCR()
        self.catalog = CatalogManager()
        self.rarity_patterns = {
            "gold": r"[金5星★5]",
            "purple": r"[紫4星★4]",
            "gray": r"[灰3星★3]",
        }

    def extract_text(self, image_path: str) -> list[dict]:
        """Extract all text from image using OCR"""
        try:
            image = cv2.imread(image_path)
            if image is None:
                return []

            results, _ = self.ocr(image)
            if results is None:
                return []

            return [
                {
                    "text": text,
                    "confidence": float(conf),
                    "bbox": bbox
                }
                for bbox, text, conf in results
            ]
        except Exception as e:
            print(f"OCR extraction error: {e}")
            return []

    def determine_rarity(self, name: str, extracted_texts: list[dict]) -> RarityType:
        """Determine item rarity from name and text patterns"""
        # First, check if item is in golden items list
        if self.catalog.is_golden(name):
            return "gold"
        
        # Fall back to pattern matching in extracted text
        full_text = " ".join([item["text"] for item in extracted_texts])
        
        for rare_type, pattern in self.rarity_patterns.items():
            if re.search(pattern, full_text):
                return rare_type
        
        return "gray"

    def parse_pull_record(
        self,
        extracted_texts: list[dict],
        pool_type: PoolType
    ) -> Optional[PullRecord]:
        """Parse OCR results into a pull record"""
        try:
            if not extracted_texts:
                return None

            # Combine all text for parsing
            full_text = " ".join([item["text"] for item in extracted_texts])

            # Extract timestamp (format: YYYY-MM-DD HH:MM:SS or variations)
            timestamp_match = re.search(
                r"(\d{4}[-/]\d{2}[-/]\d{2})\s+(\d{2}:\d{2}(?::\d{2})?)",
                full_text
            )
            if not timestamp_match:
                return None

            timestamp = f"{timestamp_match.group(1)} {timestamp_match.group(2)}"

            # Extract item name (longest high-confidence text block)
            name_candidates = [
                item["text"] for item in extracted_texts
                if len(item["text"]) > 2 and item["confidence"] > 0.7
            ]
            if not name_candidates:
                return None
            
            name = name_candidates[0]

            # Determine rarity using catalog
            rarity = self.determine_rarity(name, extracted_texts)

            # Determine item type based on pool and catalog
            if pool_type == "arc":
                item_type = "weapon"
            else:
                # Check if name matches a known character or weapon
                if self.catalog.get_character(name):
                    item_type = "character"
                elif self.catalog.get_weapon(name):
                    item_type = "weapon"
                else:
                    item_type = "character"  # Default

            return PullRecord(
                timestamp=timestamp,
                name=name,
                rarity=rarity,
                item_type=item_type,
                pool_type=pool_type
            )
        except Exception as e:
            print(f"Pull record parsing error: {e}")
            return None

    def process_image_batch(
        self,
        image_paths: list[str],
        pool_type: PoolType
    ) -> list[PullRecord]:
        """Process multiple images and extract pull records"""
        records = []
        for image_path in image_paths:
            texts = self.extract_text(image_path)
            record = self.parse_pull_record(texts, pool_type)
            if record:
                records.append(record)
        return records
