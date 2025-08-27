import pandas as pd
from icb_loader import ICBIndex
from fuzzy import FuzzyClassifier
from llm import classify_llm

ICB_TAXONOMY_PATH = r"C:\Users\Admin\PycharmProjects\icb-classifier\data\phan_nganh_icb.xlsx"
INPUT_XLSX        = r"C:\Users\Admin\PycharmProjects\icb-classifier\data\input.xlsx"
INPUT_SHEET       = "Sheet1"
INPUT_COL_NAME    = "industry_name"
OUTPUT_XLSX       = r"C:\Users\Admin\PycharmProjects\icb-classifier\data\output_with_icb.xlsx"
FUZZY_MINSCORE    = 65


def main():
    print("1) Đọc taxonomy & input...")
    icb = ICBIndex(ICB_TAXONOMY_PATH)
    nodes = icb.name_map

    df_in = pd.read_excel(INPUT_XLSX, sheet_name=INPUT_SHEET)
    industry_list = df_in[INPUT_COL_NAME].fillna("").astype(str).tolist()

    print("2–3) Fuzzy classify...")
    fzr = FuzzyClassifier(nodes, min_score=FUZZY_MINSCORE)

    fuzzy_rows = []

    for text in industry_list:
        r = fzr.classify(text) or {}
        icb_id = r.get("icb_id")
        score = r.get("confidence")
        name_vi = r.get("icb_name_vi")
        name_en = r.get("icb_name_en")
        level = r.get("icb_level")

        fuzzy_rows.append({
            "score_fuzzy": score,
            "id_fuzzy": icb_id,
            "level_fuzzy": level,
            "name_vi_fuzzy": name_vi,
            "name_en_fuzzy": name_en
        })

    print("4–5) LLM classify...")
    llm_rows = []
    for text in industry_list:
        r = classify_llm(text, nodes)

        if r.get("error"):
            llm_rows.append({
                "score_llm": None,
                "icb_id_llm": None,
                "level_llm": None,
                "name_vi_llm": None,
                "name_en_llm": None,
            })
            continue

        llm_rows.append({
            "score_llm": r.get("confidence"),  # có thể None
            "icb_id_llm": r.get("icb_id"),
            "level_llm": r.get("icb_level"),
            # Fallback theo thứ tự: icb_name_vi -> name_vi -> llm_choice -> ""
            "name_vi_llm": r.get("icb_name_vi") or r.get("name_vi") or r.get("llm_choice") or "",
            "name_en_llm": r.get("icb_name_en") or r.get("name_en") or "",
        })

    print("6) Gộp output & ghi file...")

    out = pd.DataFrame({
        "industry_input": industry_list,

        "id_fuzzy": [r.get("id_fuzzy") for r in fuzzy_rows],
        "name_vi_fuzzy": [r.get("name_vi_fuzzy") for r in fuzzy_rows],
        "name_en_fuzzy": [r.get("name_en_fuzzy") for r in fuzzy_rows],

        "id_llm": [r.get("icb_id_llm") for r in llm_rows],
        "name_vi_llm": [r.get("name_vi_llm") for r in llm_rows],
        "name_en_llm": [r.get("name_en_llm") for r in llm_rows],
    }, dtype=object)

    out = out.fillna("")
    out.to_excel(OUTPUT_XLSX, index=False)
    print(f"→ Done. Ghi kết quả vào: {OUTPUT_XLSX}")


if __name__ == "__main__":
    main()
