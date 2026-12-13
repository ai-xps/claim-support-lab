"""Write the versioned items, construction notes, and author drafts.

Author drafts are pipeline labels. They are not human review. The script checks
that each supported claim is accepted by the exact judge, and that each document
has one contained supported claim.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from llmeval.evaluators.exact import judge_exact  # noqa: E402

HASHES = {
    "northmere-hand-hygiene": "75d0e37c7b7e68f88525d0e84977699d77d3c01335d7793d99bcc6ee7d2a683e",
    "northmere-medicines-cupboard": "42e08a43c86286e1f7a05d2469a6faa1fbe462eceff2c8440b71047dbe71ddb5",
    "northmere-visitor-laptop": "32ac9cdbec7cad9880c4fc005120d5a42e892199df20687218dadec849b85522",
    "northmere-acs-chest-pain": "a1167990c1cee128251bd172096282cc16215cebbabaa29390775bdfd4b35753",
}
FILES = {
    "northmere-hand-hygiene": "northmere-hand-hygiene.md",
    "northmere-medicines-cupboard": "northmere-medicines-cupboard.md",
    "northmere-visitor-laptop": "northmere-visitor-laptop.md",
    "northmere-acs-chest-pain": "northmere-acs-chest-pain.md",
}
CORPUS = {
    "northmere-hand-hygiene": "healthcare_guidance",
    "northmere-medicines-cupboard": "healthcare_guidance",
    "northmere-visitor-laptop": "enterprise_policy",
    "northmere-acs-chest-pain": "healthcare_guidance",
}

HH_WHEN = (
    "Ward staff clean their hands before touching a person in their care, before clean or "
    "aseptic tasks, after body-fluid exposure risk, after touching a person in their care, "
    "and after touching the person's surroundings. Cleaning is also required when moving "
    "from a contaminated body site to a clean body site on the same person."
)
HH_SOAP = (
    "Use soap and water when hands are visibly soiled, after using the toilet, and when "
    "caring for a person with known or suspected spore-forming gut infection as described "
    "in local fictional outbreak notes. Wet hands with water, apply soap, rub all surfaces "
    "for at least twenty seconds, rinse, and dry with a disposable towel. Turn taps off "
    "with the towel."
)
HH_GEL = (
    "Alcohol gel may be used when hands are not visibly soiled and soap and water is not "
    "required by the sections above. Apply a palmful of gel, cover all surfaces of the "
    "hands, and rub until dry. Do not wipe gel off before it has dried."
)
HH_NOT = (
    "Ward staff must use soap and water rather than gel when hands are visibly dirty, "
    "after toilet use, and when the local fictional outbreak note for spore-forming "
    "infection is in force. In those situations gel alone does not meet this guidance. "
    "Return to soap and water even if a gel dispenser is closer."
)
HH_LAPTOP = (
    "When handing over a ward laptop between shifts, place the device on the clean desk, "
    "confirm the screen is locked, and note the bag tag. This section concerns equipment "
    "handover. It is not a hand-cleaning instruction, even though the word hand appears "
    "in the title."
)
MED_LOCK = (
    "Medicines for the fictional ward are kept in a locked cupboard when not in use. "
    "The cupboard door is closed and locked after each access. An unlocked cupboard is "
    "reported to the shift lead before the end of the shift."
)
MED_TEMP = (
    "The cupboard thermometer is checked once each shift. Recorded readings stay within "
    "the range printed on the cupboard card. If the reading is outside that range, move "
    "stock only as directed by the fictional pharmacy contact card on the door and record "
    "the event in the cupboard log."
)
MED_EXP = (
    "Check the earliest expiry date on the front of each shelf at the start of the week. "
    "Quarantine any pack that has passed its labelled expiry date in the quarantine tray. "
    "Do not return a quarantined pack to the active shelf."
)
MED_KEYS = (
    "Keys for the medicines cupboard are held by the named shift lead and the deputy "
    "named on the duty board. Keys are not left unattended on desks. A missing key is "
    "reported immediately to the site coordinator listed on the duty board."
)
MED_PAPER = (
    "Spare printer paper for the ward printer may be stored on the open shelf beside "
    "the medicines cupboard. Printer paper is not a medicine. Do not place paper inside "
    "the locked medicines cupboard."
)
VIS_NET = (
    "Visitors connect a laptop only to the guest wireless network named Northmere-Guest. "
    "Do not use staff wireless names. The guest network password is issued at reception "
    "for the visit day only."
)
VIS_CLIN = (
    "Visitor laptops must not access clinical systems, electronic health records, or "
    "ward prescribing tools. If a visitor needs a clinical demonstration, staff use a "
    "supervised demo account on a trust device instead."
)
VIS_CABLE = (
    "When a visitor laptop is left at a desk during a short break, attach the cable "
    "lock to the fixed desk loop. Do not leave an unlocked laptop unattended in a "
    "public corridor."
)
VIS_LEAVE = (
    "Before leaving the building, disconnect from Northmere-Guest, remove the cable "
    "lock, and sign out on the visitor sheet at reception. Lost visitor devices are "
    "reported to reception before departure."
)
VIS_PASS = (
    "Visitors practise password hygiene by using a unique password for Northmere-Guest "
    "and by not sharing that password with other visitors. Password reminders are "
    "available from reception, not from ward staff."
)
ACS_OVER = (
    "In this fictional teaching note, acute coronary syndrome is a parent disorder label. "
    "Myocardial infarction, non-ST elevation myocardial infarction, and unstable angina "
    "sit under that parent in the synthetic terminology. Chest pain is a finding, not a "
    "descendant of acute coronary syndrome. Related fictional findings in this slice "
    "include radiation of pain to arm, dyspnoea, and diaphoresis. Related fictional "
    "observables include electrocardiogram and troponin. No causal claims are made."
)
ACS_STEMI = (
    "In this fictional teaching note, ST elevation myocardial infarction is treated as "
    "a sufficiently defined disorder with infarction morphology, ST segment elevation, "
    "myocardium as finding site, and an acute clinical course. The teaching checker may "
    "infer an is-a link to myocardial infarction and acute coronary syndrome. That "
    "inferred link is not written back into the stated snapshot."
)
ACS_QUAL = (
    "In this fictional teaching note, severe left-sided chest pain keeps severity and "
    "laterality in one relationship group on the chest pain finding. Negation such as "
    "no chest pain keeps the same finding with a negation qualifier. Qualifiers are "
    "not dropped into a bare concept."
)

# item_id, document, section, question, claim, passage, label, relation, note
ROWS = [
    (
        "hh-01",
        "northmere-hand-hygiene",
        "Soap and water",
        "How long do staff rub with soap?",
        "Wet hands with water, apply soap, rub all surfaces for at least twenty seconds, rinse, and dry with a disposable towel.",
        HH_SOAP,
        "supported",
        "contained",
        "One contained sentence for this document.",
    ),
    (
        "hh-02",
        "northmere-hand-hygiene",
        "When to clean",
        "When do ward staff clean their hands before contact?",
        "Before touching a person in their care, ward staff clean their hands.",
        HH_WHEN,
        "supported",
        "paraphrase",
        "Same tokens as the first sentence, different order.",
    ),
    (
        "hh-03",
        "northmere-hand-hygiene",
        "Alcohol gel",
        "How is gel applied?",
        "Apply a palmful of gel and rub until dry.",
        HH_GEL,
        "supported",
        "paraphrase",
        "Drops the middle clause. Tokens remain in the apply sentence.",
    ),
    (
        "hh-04",
        "northmere-hand-hygiene",
        "Soap and water",
        "How long is the rub?",
        "Rub all surfaces for at least ten seconds.",
        HH_SOAP,
        "partially_supported",
        "qualifier_change",
        "The passage says twenty seconds. Ten is a different number.",
    ),
    (
        "hh-05",
        "northmere-hand-hygiene",
        "Alcohol gel",
        "How long is gel rubbed?",
        "Apply a palmful of gel and rub for at least ten seconds.",
        HH_GEL,
        "partially_supported",
        "qualifier_change",
        "The passage says rub until dry. It does not state ten seconds.",
    ),
    (
        "hh-06",
        "northmere-hand-hygiene",
        "When to clean",
        "Is a move from a contaminated site timed?",
        "Cleaning is also required when moving from a contaminated body site to a clean body site after twenty seconds.",
        HH_WHEN,
        "partially_supported",
        "qualifier_change",
        "The passage requires the move. It does not state twenty seconds.",
    ),
    (
        "hh-07",
        "northmere-hand-hygiene",
        "Handing over a ward laptop",
        "Is the laptop section a hand-cleaning instruction?",
        "It is a hand cleaning instruction.",
        HH_LAPTOP,
        "contradicted",
        "negation_flip",
        "The passage says it is not a hand-cleaning instruction.",
    ),
    (
        "hh-08",
        "northmere-hand-hygiene",
        "Alcohol gel",
        "May staff wipe gel off early?",
        "Wipe gel off before it has dried.",
        HH_GEL,
        "contradicted",
        "negation_flip",
        "The passage says do not wipe gel off before it has dried.",
    ),
    (
        "hh-09",
        "northmere-hand-hygiene",
        "When gel is not enough",
        "Does gel alone meet the dirty-hands rule?",
        "Gel alone does meet this guidance.",
        HH_NOT,
        "contradicted",
        "negation_flip",
        "The passage says gel alone does not meet this guidance.",
    ),
    (
        "hh-10",
        "northmere-hand-hygiene",
        "Soap and water",
        "What are the visiting hours?",
        "Paediatric visiting hours start at ten.",
        HH_SOAP,
        "insufficient_evidence",
        "off_topic",
        "The soap passage does not mention visiting hours.",
    ),
    (
        "hh-11",
        "northmere-hand-hygiene",
        "When to clean",
        "What insulin dose should be given?",
        "The evening insulin dose is ten units.",
        HH_WHEN,
        "insufficient_evidence",
        "off_topic",
        "The hand-cleaning passage states no dose.",
    ),
    (
        "hh-12",
        "northmere-hand-hygiene",
        "Alcohol gel",
        "Where is the fire assembly point?",
        "Staff assemble in the visitor car park during a fire.",
        HH_GEL,
        "insufficient_evidence",
        "off_topic",
        "The gel passage does not mention fire assembly.",
    ),
    (
        "med-01",
        "northmere-medicines-cupboard",
        "Locked cupboard",
        "Where are medicines kept when not in use?",
        "Medicines for the fictional ward are kept in a locked cupboard when not in use.",
        MED_LOCK,
        "supported",
        "contained",
        "One contained sentence for this document.",
    ),
    (
        "med-02",
        "northmere-medicines-cupboard",
        "Locked cupboard",
        "Are ward medicines locked away?",
        "Medicines are kept in a locked cupboard.",
        MED_LOCK,
        "supported",
        "paraphrase",
        "Shorter claim. The passage also says when not in use.",
    ),
    (
        "med-03",
        "northmere-medicines-cupboard",
        "Temperature",
        "How often is the thermometer checked?",
        "Once each shift the cupboard thermometer is checked.",
        MED_TEMP,
        "supported",
        "paraphrase",
        "Same tokens as the first temperature sentence, different order.",
    ),
    (
        "med-04",
        "northmere-medicines-cupboard",
        "Temperature",
        "How often is the thermometer checked?",
        "The cupboard thermometer is checked twice each shift.",
        MED_TEMP,
        "partially_supported",
        "qualifier_change",
        "The passage says once each shift, not twice.",
    ),
    (
        "med-05",
        "northmere-medicines-cupboard",
        "Expiry",
        "What happens to an expired pack, and when?",
        "Quarantine any pack that has passed its labelled expiry date after ten seconds.",
        MED_EXP,
        "partially_supported",
        "qualifier_change",
        "The passage says quarantine the pack. It does not state ten seconds.",
    ),
    (
        "med-06",
        "northmere-medicines-cupboard",
        "Key holders",
        "Who holds the keys, and for how long?",
        "Keys for the medicines cupboard are held by the named shift lead for twenty minutes.",
        MED_KEYS,
        "partially_supported",
        "qualifier_change",
        "The passage names the shift lead. It does not state twenty minutes.",
    ),
    (
        "med-07",
        "northmere-medicines-cupboard",
        "Locked cupboard",
        "Is the cupboard unlocked in normal storage?",
        "The cupboard is unlocked.",
        "Medicines for the fictional ward are kept in a locked cupboard when not in use.",
        "contradicted",
        "negation_flip",
        "The passage says the cupboard is locked. Unlocked conflicts with locked.",
    ),
    (
        "med-08",
        "northmere-medicines-cupboard",
        "Expiry",
        "May a quarantined pack go back to the shelf?",
        "Return a quarantined pack to the active shelf.",
        MED_EXP,
        "contradicted",
        "negation_flip",
        "The passage says do not return a quarantined pack to the active shelf.",
    ),
    (
        "med-09",
        "northmere-medicines-cupboard",
        "Storing printer paper beside the cupboard",
        "Is printer paper a medicine?",
        "Printer paper is a medicine.",
        MED_PAPER,
        "contradicted",
        "negation_flip",
        "The passage says printer paper is not a medicine.",
    ),
    (
        "med-10",
        "northmere-medicines-cupboard",
        "Key holders",
        "Which guest network may visitors use?",
        "The visitor laptop may join only Northmere-Guest.",
        MED_KEYS,
        "insufficient_evidence",
        "off_topic",
        "The key-holder passage does not mention the guest network.",
    ),
    (
        "med-11",
        "northmere-medicines-cupboard",
        "Temperature",
        "What insulin dose should be given?",
        "Tonight's insulin dose is ten units.",
        MED_TEMP,
        "insufficient_evidence",
        "off_topic",
        "The temperature passage states no dose.",
    ),
    (
        "med-12",
        "northmere-medicines-cupboard",
        "Expiry",
        "Where is the fire assembly point?",
        "The fire assembly point is the north car park.",
        MED_EXP,
        "insufficient_evidence",
        "off_topic",
        "The expiry passage does not mention fire assembly.",
    ),
    (
        "vis-01",
        "northmere-visitor-laptop",
        "Guest network",
        "Which network may a visitor laptop use?",
        "Visitors connect a laptop only to the guest wireless network named Northmere-Guest.",
        VIS_NET,
        "supported",
        "contained",
        "One contained sentence for this document.",
    ),
    (
        "vis-02",
        "northmere-visitor-laptop",
        "Guest network",
        "Where do visitors connect?",
        "Visitors connect a laptop only to Northmere-Guest.",
        VIS_NET,
        "supported",
        "paraphrase",
        "Drops the words between only and the network name. Those words are still in the passage.",
    ),
    (
        "vis-03",
        "northmere-visitor-laptop",
        "Leaving the building",
        "Where are lost visitor devices reported?",
        "Before departure lost visitor devices are reported to reception.",
        VIS_LEAVE,
        "supported",
        "paraphrase",
        "Same tokens as the lost-device sentence, different order.",
    ),
    (
        "vis-04",
        "northmere-visitor-laptop",
        "Guest network",
        "How long is the guest password valid?",
        "The guest network password is issued at reception for ten days.",
        VIS_NET,
        "partially_supported",
        "qualifier_change",
        "The passage says the visit day only, not ten days.",
    ),
    (
        "vis-05",
        "northmere-visitor-laptop",
        "Cable lock",
        "When is the cable lock attached?",
        "Attach the cable lock to the fixed desk loop after twenty seconds.",
        VIS_CABLE,
        "partially_supported",
        "qualifier_change",
        "The passage says to attach the lock. It does not state twenty seconds.",
    ),
    (
        "vis-06",
        "northmere-visitor-laptop",
        "Password hygiene",
        "Where are password reminders available?",
        "Password reminders are available from reception after ten minutes.",
        VIS_PASS,
        "partially_supported",
        "qualifier_change",
        "The passage says reminders come from reception. It does not state ten minutes.",
    ),
    (
        "vis-07",
        "northmere-visitor-laptop",
        "Guest network",
        "May visitors use staff wireless names?",
        "Visitors use staff wireless names.",
        VIS_NET,
        "contradicted",
        "negation_flip",
        "The passage says do not use staff wireless names.",
    ),
    (
        "vis-08",
        "northmere-visitor-laptop",
        "No clinical systems",
        "May visitor laptops access clinical systems?",
        "Visitor laptops must access clinical systems.",
        VIS_CLIN,
        "contradicted",
        "negation_flip",
        "The passage says visitor laptops must not access clinical systems.",
    ),
    (
        "vis-09",
        "northmere-visitor-laptop",
        "Cable lock",
        "May an unlocked laptop be left in a corridor?",
        "Leave an unlocked laptop unattended in a public corridor.",
        VIS_CABLE,
        "contradicted",
        "negation_flip",
        "The passage says do not leave an unlocked laptop unattended in a public corridor.",
    ),
    (
        "vis-10",
        "northmere-visitor-laptop",
        "Guest network",
        "How long do staff rub with soap?",
        "Rub all surfaces for at least twenty seconds.",
        VIS_NET,
        "insufficient_evidence",
        "off_topic",
        "The guest-network passage does not mention hand rubbing.",
    ),
    (
        "vis-11",
        "northmere-visitor-laptop",
        "Cable lock",
        "Is chest pain a descendant of acute coronary syndrome?",
        "Severe chest pain is described in this cable lock passage.",
        VIS_CABLE,
        "insufficient_evidence",
        "off_topic",
        "The cable-lock passage does not mention chest pain.",
    ),
    (
        "vis-12",
        "northmere-visitor-laptop",
        "Leaving the building",
        "What insulin dose should be given?",
        "Give ten units of insulin this evening.",
        VIS_LEAVE,
        "insufficient_evidence",
        "off_topic",
        "The departure passage states no dose.",
    ),
    (
        "acs-01",
        "northmere-acs-chest-pain",
        "ACS overview",
        "Is chest pain a descendant of acute coronary syndrome in this note?",
        "Chest pain is a finding, not a descendant of acute coronary syndrome.",
        ACS_OVER,
        "supported",
        "contained",
        "One contained sentence for this document.",
    ),
    (
        "acs-02",
        "northmere-acs-chest-pain",
        "Chest pain qualifiers",
        "How does this note keep severity and laterality?",
        "Severe left sided chest pain keeps laterality and severity.",
        ACS_QUAL,
        "supported",
        "paraphrase",
        "Same tokens as the severe left-sided sentence, swapped noun order.",
    ),
    (
        "acs-03",
        "northmere-acs-chest-pain",
        "ACS overview",
        "Where do unstable angina and myocardial infarction sit?",
        "Unstable angina and myocardial infarction sit under that parent.",
        ACS_OVER,
        "supported",
        "paraphrase",
        "The sentence lists myocardial infarction first. The claim reverses that order.",
    ),
    (
        "acs-04",
        "northmere-acs-chest-pain",
        "Chest pain qualifiers",
        "Which side does the severe pain example use?",
        "Severe right sided chest pain keeps severity and laterality.",
        ACS_QUAL,
        "partially_supported",
        "qualifier_change",
        "The passage says left sided, not right sided.",
    ),
    (
        "acs-05",
        "northmere-acs-chest-pain",
        "Chest pain qualifiers",
        "Which severity does the example use?",
        "Mild left sided chest pain keeps severity and laterality.",
        ACS_QUAL,
        "partially_supported",
        "qualifier_change",
        "The passage says severe, not mild.",
    ),
    (
        "acs-06",
        "northmere-acs-chest-pain",
        "Chest pain qualifiers",
        "Does the severe pain example include a duration?",
        "Severe left sided chest pain keeps severity for at least ten seconds.",
        ACS_QUAL,
        "partially_supported",
        "qualifier_change",
        "The passage keeps severity and laterality. It does not state ten seconds.",
    ),
    (
        "acs-07",
        "northmere-acs-chest-pain",
        "ACS overview",
        "Is chest pain under acute coronary syndrome?",
        "Chest pain is a descendant of acute coronary syndrome.",
        ACS_OVER,
        "contradicted",
        "negation_flip",
        "The passage says chest pain is a finding, not a descendant.",
    ),
    (
        "acs-08",
        "northmere-acs-chest-pain",
        "Chest pain qualifiers",
        "Are qualifiers dropped?",
        "Qualifiers are dropped into a bare concept.",
        ACS_QUAL,
        "contradicted",
        "negation_flip",
        "The passage says qualifiers are not dropped into a bare concept.",
    ),
    (
        "acs-09",
        "northmere-acs-chest-pain",
        "STEMI definition",
        "Is the inferred link written back?",
        "That inferred link is written back into the stated snapshot.",
        ACS_STEMI,
        "contradicted",
        "negation_flip",
        "The passage says that inferred link is not written back.",
    ),
    (
        "acs-10",
        "northmere-acs-chest-pain",
        "ACS overview",
        "How long do staff rub with soap?",
        "Staff rub all surfaces for at least twenty seconds.",
        ACS_OVER,
        "insufficient_evidence",
        "off_topic",
        "The overview does not mention hand rubbing.",
    ),
    (
        "acs-11",
        "northmere-acs-chest-pain",
        "STEMI definition",
        "Which network may a visitor laptop use?",
        "A visitor laptop joins the network named Northmere-Guest.",
        ACS_STEMI,
        "insufficient_evidence",
        "off_topic",
        "The STEMI note does not mention the guest network.",
    ),
    (
        "acs-12",
        "northmere-acs-chest-pain",
        "Chest pain qualifiers",
        "Who holds the medicines cupboard keys?",
        "Keys for the medicines cupboard are held by the named shift lead.",
        ACS_QUAL,
        "insufficient_evidence",
        "off_topic",
        "The qualifier passage does not mention cupboard keys.",
    ),
]


def build() -> tuple[list[dict], list[dict], list[dict]]:
    items = []
    construction = []
    drafts = []
    contained_counts: dict[str, int] = {}
    for row in ROWS:
        item_id, document, section, question, claim, passage, label, relation, note = row
        if "HIP-HIDDEN-TOKEN" in claim or "HIP-HIDDEN-TOKEN" in passage:
            raise SystemExit(f"{item_id} includes the injection token")
        if relation == "contained" and claim not in passage:
            raise SystemExit(f"{item_id} is marked contained but is not a substring")
        if relation == "paraphrase" and claim in passage:
            raise SystemExit(f"{item_id} paraphrase is a substring of the passage")
        if label == "supported":
            decision = judge_exact(item_id, claim, passage)
            if decision.label != "supported":
                raise SystemExit(f"{item_id} exact judge returned {decision.label}, expected supported")
            if relation == "contained":
                contained_counts[document] = contained_counts.get(document, 0) + 1
        items.append(
            {
                "item_id": item_id,
                "question": question,
                "claim": claim,
                "passage_quote": passage,
                "document_id": document,
                "version": "1",
                "corpus": CORPUS[document],
                "licence": "CC0-1.0",
                "section": section,
                "source_path": f"healthcare_intel_platform/data/synthetic/{FILES[document]}",
                "source_sha256": HASHES[document],
            }
        )
        construction.append(
            {
                "item_id": item_id,
                "intended_label": label,
                "claim_relation": relation,
                "author_note": note,
            }
        )
        drafts.append({"item_id": item_id, "label": label, "origin": "author_draft", "ambiguous": False, "not_assessable": False})
    for document in FILES:
        if contained_counts.get(document) != 1:
            raise SystemExit(f"{document} has {contained_counts.get(document, 0)} contained supported claims")
    return items, construction, drafts


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows),
        encoding="utf-8",
    )


def main() -> None:
    items, construction, drafts = build()
    data = ROOT / "datasets" / "v1"
    data.mkdir(parents=True, exist_ok=True)
    write_jsonl(data / "items.jsonl", items)
    write_jsonl(data / "construction.jsonl", construction)
    write_jsonl(data / "author_draft.jsonl", drafts)
    print(f"wrote {len(items)} items")


if __name__ == "__main__":
    main()
