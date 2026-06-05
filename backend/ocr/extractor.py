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


class GachaOCR:
    """OCR extraction for gacha screenshots"""

    def __init__(self):
        self.ocr = RapidOCR()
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

            # Determine rarity
            rarity: RarityType = "gray"
            for rare_type, pattern in self.rarity_patterns.items():
                if re.search(pattern, full_text):
                    rarity = rare_type
                    break

            # Extract item name (longest continuous text block)
            name_candidates = [
                item["text"] for item in extracted_texts
                if len(item["text"]) > 2 and item["confidence"] > 0.7
            ]
            name = name_candidates[0] if name_candidates else "Unknown"

            # Determine item type based on pool
            item_type = "weapon" if pool_type == "arc" else "character"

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
