import re, requests
from rapidfuzz import process, fuzz
from unidecode import unidecode

ACCOUNT_ID = "408d3ae0c2d5087d970258bb44e4b6b8"
API_TOKEN  = "ZIDsAufaUGpdcqHo5fkW-JdNE7Qvuh2otoUERghq"

BASE = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/v1/chat/completions"
HEADERS = {"Authorization": f"Bearer {API_TOKEN}", "Content-Type": "application/json"}
MODEL = "@cf/meta/llama-3.1-8b-instruct"

SCHEMA = {
    "type": "object",
    "properties": {
        "icb_id": {"type": "string"},
        "icb_level": {"type": "integer", "enum": [1, 2, 3, 4]},
        "icb_name": {"type": "string"},
        "icb_parent_id": {"type": ["string", "null"]},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1}
    },
    "required": ["icb_id", "icb_level", "icb_name", "confidence"],
    "additionalProperties": False
}


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", unidecode(str(s)).strip().casefold())

def _parse_id(val):
    try: return int(val)
    except: return -1

def _best_record_by_id_then_level(rows):
    max_id = max(_parse_id(r.get("id")) for r in rows if r.get("id") is not None)
    cand = [r for r in rows if _parse_id(r.get("id")) == max_id]

    max_lv = max(int(r.get("level", 0)) for r in cand)
    cand = [r for r in cand if int(r.get("level", 0)) == max_lv]
    return cand[0]

def classify_llm(text, icb_nodes):
    # 0) chuẩn hoá input
    query = str(text).strip()

    # 1) unique name_vi
    names = [n.get("name_vi","").strip() for n in icb_nodes if n.get("name_vi")]
    names_unique = list({x for x in names})

    # 2) shortlist top-K bằng fuzzy
    K = 20
    scored = process.extract(query, names_unique, scorer=fuzz.WRatio, limit=K)
    shortlist = [name for name, score, _ in scored]

    # 3) prompt ngắn gọn
    system = ("Bạn chọn DUY NHẤT 1 ngành trong danh sách bên dưới mà chứa ngành hàng mà tôi cung cấp mà khớp nghĩa sát nhất, thuộc lĩnh vực với chuỗi đầu vào. "
              "Ví dụ: 'Bất động sản nhà ở' sát nghĩa với 'Bất động sản' , 'phân bón' sát nghĩa với 'Sản phẩm hóa dầu, Nông dược & Hóa chất khác' , 'Logistics' sát nghĩa với 'Vận tải' " 
              "CHỈ trả về đúng tên ngành (một dòng), không thêm chữ khác.")
    user = (
        f"Chuỗi: {query}\n"
        "Danh sách ứng viên:\n" +
        "\n".join(f"- {n}" for n in shortlist)
    )

    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user",   "content": user}
        ],
        "temperature": 0
    }

    resp = requests.post(BASE, headers=HEADERS, json=body, timeout=60)
    if resp.status_code >= 400:
        return {"error": f"CF error {resp.status_code}: {resp.text}"}

    # 4) lấy text trả về (Cloudflare: result.response)
    out = resp.json().get("result", {}).get("response", "")
    out = out.replace("```", "").strip()

    # 5) làm sạch: bỏ đầu gạch '-', ngoặc kép, chấm/emoji… giữ lại chữ
    cleaned = out
    cleaned = re.sub(r'^[\-\*\u2022]\s*', '', cleaned)
    cleaned = cleaned.strip(' "\'')
    cleaned_norm = _norm(cleaned)

    # 6) thử khớp exact sau khi normalize trong shortlist
    shortlist_norm = { _norm(x): x for x in shortlist }
    if cleaned_norm in shortlist_norm:
        picked_vi = shortlist_norm[cleaned_norm]
    else:
        if cleaned:
            best, score, _ = process.extractOne(cleaned, shortlist, scorer=fuzz.WRatio)
            picked_vi = best
        else:
            picked_vi = shortlist[0]

    # 7) map lại vào icb_nodes theo name_vi, rồi chọn id lớn nhất > level
    candidates = [n for n in icb_nodes if str(n.get("name_vi","")).strip() == picked_vi]
    if not candidates:
        all_by_norm = {}
        for n in icb_nodes:
            vi = n.get("name_vi","")
            all_by_norm.setdefault(_norm(vi), []).append(n)
        bucket = all_by_norm.get(_norm(picked_vi), [])
        candidates = bucket

    best = _best_record_by_id_then_level(candidates)
    return {
        "icb_id": str(best.get("id")),
        "icb_level": int(best.get("level", 0)),
        "icb_name_vi": best.get("name_vi",""),
        "icb_name_en": best.get("name_en",""),
        "llm_choice": cleaned or picked_vi
    }

