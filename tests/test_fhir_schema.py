"""
tests/test_fhir_schema.py
Verifies HL7 FHIR R4 Questionnaire & QuestionnaireResponse artifacts and official LOINC codes
against primary verified LOINC registry (44249-1, 44250-9..44260-8, 69722-7, 44261-6, 69737-5,
69725-0..69736-7, 69689-8, 70274-6, 69724-3).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FHIR_DIR = ROOT / "fhir"

EXPECTED_PHQ9_LOINC = {
    "panel": "44249-1",
    "items": ["44250-9", "44255-8", "44259-0", "44254-1", "44251-7", "44258-2", "44252-5", "44253-3", "44260-8"],
    "func": "69722-7",
    "total": "44261-6",
}
EXPECTED_GAD7_LOINC = {
    "panel": "69737-5",
    "items": ["69725-0", "68509-9", "69733-4", "69734-2", "69735-9", "69689-8", "69736-7"],
    "total": "70274-6",
}

EXPECTED_FREQ_LA = ["LA6568-5", "LA6569-3", "LA6570-1", "LA6571-9"]
EXPECTED_DIFF_LA = ["LA6572-7", "LA6573-5", "LA6575-0", "LA6574-3"]

def main():
    loinc = json.loads((FHIR_DIR / "loinc_mapping.json").read_text(encoding="utf-8"))
    phq_q = json.loads((FHIR_DIR / "phq9_fhir_r4_questionnaire.json").read_text(encoding="utf-8"))
    gad_q = json.loads((FHIR_DIR / "gad7_fhir_r4_questionnaire.json").read_text(encoding="utf-8"))
    resp  = json.loads((FHIR_DIR / "example_questionnaire_response.json").read_text(encoding="utf-8"))

    # Resource types & FHIR R4 required fields
    for q, exp in [(phq_q, EXPECTED_PHQ9_LOINC), (gad_q, EXPECTED_GAD7_LOINC)]:
        assert q["resourceType"] == "Questionnaire"
        assert q["status"] == "active"
        assert q["code"][0]["system"] == "http://loinc.org"
        assert q["code"][0]["code"] == exp["panel"], f"Panel mismatch: {q['code'][0]['code']} != {exp['panel']}"
        codes = [it["code"][0]["code"] for it in q["item"] if "code" in it]
        req_list = exp["items"] + ([exp["func"]] if "func" in exp else []) + [exp["total"]]
        for req_c in req_list:
            assert req_c in codes, f"Missing required LOINC code {req_c} in {q['id']}"

    # Verify official LOINC Answer codes on PHQ_DIFF (69722-7) in FHIR R4 Questionnaire
    diff_item = next(it for it in phq_q["item"] if it.get("linkId") == "PHQ_DIFF")
    diff_ans_codes = [opt["valueCoding"]["code"] for opt in diff_item["answerOption"]]
    assert diff_ans_codes == EXPECTED_DIFF_LA, f"PHQ_DIFF LOINC LA codes mismatch: {diff_ans_codes}"
    assert all(opt["valueCoding"]["system"] == "http://loinc.org" for opt in diff_item["answerOption"])

    assert resp["resourceType"] == "QuestionnaireResponse"
    assert resp["status"] == "completed"
    assert len(resp["item"]) >= 9

    # Check LOINC mapping integrity (22 panel/item/total + 8 LA answer codes = 30 verified codes)
    phq_map_codes = [x["loinc"] for x in loinc["panels"]["phq9_panel"]["items"]]
    gad_map_codes = [x["loinc"] for x in loinc["panels"]["gad7_panel"]["items"]]
    assert phq_map_codes == EXPECTED_PHQ9_LOINC["items"], f"PHQ9 LOINC map mismatch: {phq_map_codes}"
    assert gad_map_codes == EXPECTED_GAD7_LOINC["items"], f"GAD7 LOINC map mismatch: {gad_map_codes}"
    assert loinc["panels"]["phq9_panel"]["loinc"] == "44249-1"
    assert loinc["panels"]["phq9_panel"]["functional_difficulty_loinc"] == "69722-7"
    assert loinc["panels"]["phq9_panel"]["total_score_loinc"] == "44261-6"
    assert loinc["panels"]["gad7_panel"]["loinc"] == "69737-5"
    assert loinc["panels"]["gad7_panel"]["total_score_loinc"] == "70274-6"
    assert loinc["panels"]["phq4_reference_panel"]["loinc"] == "69724-3"
    assert [x["loinc_answer_phq"] for x in loinc["response_options_ordinal"]] == EXPECTED_FREQ_LA
    assert [x["loinc_answer_diff"] for x in loinc["functional_difficulty_options_ordinal"]] == EXPECTED_DIFF_LA
    print("PASS test_fhir_schema.py: All HL7 FHIR R4 resources and 30 official LOINC codes (22 panel/item/total + 8 LA answers) verified!")

if __name__ == "__main__":
    main()
