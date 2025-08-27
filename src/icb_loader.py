from pprint import pprint
import pandas as pd
import re
from unidecode import unidecode

def normalize_text(text: str) -> str:
    text = text.strip().lower()
    return text

class ICBIndex:
    def __init__(self, path: str):
        df = pd.read_excel(path, sheet_name="Sheet1").fillna("")

        self.df = df
        self.name_map = []

        # Cập nhật dict lv1 vào dict
        for _, r in df.drop_duplicates(subset=["industry_level_1_id"]).iterrows():
            self.name_map.append(
                {
                "id": r["industry_level_1_id"],
                "name_vi": normalize_text(r["industry_level_1_name_vi"]),
                "name_en": normalize_text(r["industry_level_1_name_en"]),
                "id_parent": None,
                "name_parent_vi": "",
                "name_parent_en": "",
                "level": 1,
                }
            )

        for _, r in df.drop_duplicates(subset=["industry_level_2_id"]).iterrows():
            # Cập nhật dict lv2 vào dict
            self.name_map.append(
                {
                    "id": r["industry_level_2_id"],
                    "name_vi": normalize_text(r["industry_level_2_name_vi"]),
                    "name_en": normalize_text(r["industry_level_2_name_en"]),
                    "id_parent": r["industry_level_1_id"],
                    "name_parent_vi": normalize_text(r["industry_level_1_name_vi"]),
                    "name_parent_en": normalize_text(r["industry_level_1_name_en"]),
                    "level": 2,
                }
            )

        for _, r in df.drop_duplicates(subset=["industry_level_3_id"]).iterrows():
            # Cập nhật dict lv3 vào dict
            self.name_map.append(
                {
                    "id": r["industry_level_3_id"],
                    "name_vi": normalize_text(r["industry_level_3_name_vi"]),
                    "name_en": normalize_text(r["industry_level_3_name_en"]),
                    "id_parent": r["industry_level_2_id"],
                    "name_parent_vi": normalize_text(r["industry_level_2_name_vi"]),
                    "name_parent_en": normalize_text(r["industry_level_2_name_en"]),
                    "level": 3,
                }
            )

        for _, r in df.drop_duplicates(subset=["industry_id"]).iterrows():
            # Cập nhật dict lv4 vào dict
            self.name_map.append(
                {
                    "id": r["industry_id"],
                    "name_vi": normalize_text(r["industry_name_vi"]),
                    "name_en": normalize_text(r["industry_name_en"]),
                    "id_parent": r["industry_level_3_id"],
                    "name_parent_vi": normalize_text(r["industry_level_3_name_vi"]),
                    "name_parent_en": normalize_text(r["industry_level_3_name_en"]),
                    "level": 4,
                }
            )


