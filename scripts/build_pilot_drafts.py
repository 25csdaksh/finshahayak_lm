"""Phase 192-196: Build diverse, non-repetitive EN/HI/GU pilot draft corpus."""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from data.original_factory import OriginalContentRecord, compute_record_hash
from tools.calculators import compound_interest, emi_calculator, simple_interest

_SI = simple_interest(10000, 8, 2)
_CI = compound_interest(10000, 10, 2)
_EMI = emi_calculator(120000, 0, 12)

RECORDS = [
    # English
    OriginalContentRecord("PILOT-EN-001", "banking", "savings_account", "en", "explanation",
                          "What is a savings bank account?",
                          "A savings account is a deposit account for individuals to keep money safely while earning modest interest and maintaining liquidity for daily needs.",
                          review_status="AI_ASSISTED_DRAFT"),
    OriginalContentRecord("PILOT-EN-002", "digital_payments", "upi", "en", "safety",
                          "How should you protect your UPI PIN?",
                          "Never share your UPI PIN or OTP with anyone. A UPI PIN is only required to send money, never to receive money.",
                          review_status="AI_ASSISTED_DRAFT"),
    OriginalContentRecord("PILOT-EN-003", "personal_finance", "emergency_fund", "en", "concept",
                          "Why is an emergency fund important?",
                          "An emergency fund covers unexpected expenses such as medical bills or job loss without forcing high-interest borrowing.",
                          review_status="AI_ASSISTED_DRAFT"),
    OriginalContentRecord("PILOT-EN-004", "credit", "simple_interest", "en", "numerical_example",
                          "How much simple interest is earned on INR 10,000 at 8% per year for 2 years?",
                          f"Hypothetical example: Principal = INR 10,000, Rate = 8%, Time = 2 years. Simple Interest = INR {_SI['interest']:.2f}, Total = INR {_SI['total_amount']:.2f}.",
                          formula="SI = (P * R * T) / 100", review_status="AI_ASSISTED_DRAFT"),
    OriginalContentRecord("PILOT-EN-005", "investments", "compound_interest", "en", "numerical_example",
                          "What is the compound amount on INR 10,000 at 10% annually for 2 years?",
                          f"Hypothetical example: Compounded annually, INR 10,000 grows to INR {_CI['total_amount']:.2f} (interest INR {_CI['interest']:.2f}).",
                          formula="A = P * (1 + r/n)^(n*t)", review_status="AI_ASSISTED_DRAFT"),
    OriginalContentRecord("PILOT-EN-006", "credit", "emi", "en", "numerical_example",
                          "What is the monthly EMI on INR 120,000 at 0% interest over 12 months?",
                          f"Hypothetical example: With 0% interest over 12 months, EMI = INR {_EMI['emi']:.2f} per month.",
                          review_status="AI_ASSISTED_DRAFT"),
    # Hindi
    OriginalContentRecord("PILOT-HI-001", "banking", "savings_account", "hi", "explanation",
                          "बचत खाता (Savings Account) क्या है?",
                          "बचत खाता व्यक्तिगत धन को सुरक्षित रखने और दैनिक लेनदेन के साथ ब्याज अर्जित करने का एक बैंक खाता है।",
                          review_status="AI_ASSISTED_DRAFT"),
    OriginalContentRecord("PILOT-HI-002", "digital_payments", "upi", "hi", "safety",
                          "यूपीआई पिन (UPI PIN) की सुरक्षा कैसे करें?",
                          "अपना यूपीआई पिन या ओटीपी कभी किसी के साथ साझा न करें। पिन केवल पैसे भेजने के लिए होता है, प्राप्त करने के लिए नहीं।",
                          review_status="AI_ASSISTED_DRAFT"),
    OriginalContentRecord("PILOT-HI-003", "personal_finance", "budgeting", "hi", "concept",
                          "मासिक बजट क्यों बनाना चाहिए?",
                          "मासिक बजट आय और खर्च को संतुलित करने, अनावश्यक खर्च कम करने और नियमित बचत बढ़ाने में मदद करता है।",
                          review_status="AI_ASSISTED_DRAFT"),
    OriginalContentRecord("PILOT-HI-004", "investments", "sip", "hi", "concept",
                          "एसआईपी (SIP) क्या है?",
                          "एसआईपी का अर्थ सिस्टेमैटिक इन्वेस्टमेंट प्लान है, जिसमें निवेशक नियमित अंतराल पर म्यूचुअल फंड में निश्चित राशि निवेश करते हैं। बाजार जोखिम लागू होते हैं।",
                          review_status="AI_ASSISTED_DRAFT"),
    # Gujarati
    OriginalContentRecord("PILOT-GU-001", "banking", "savings_account", "gu", "explanation",
                          "બચત ખાતું (Savings Account) શું છે?",
                          "બચત ખાતું વ્યક્તિગત નાણાં સુરક્ષિત રાખવા અને દૈનિક જરૂરિયાતો માટે સરળતાથી ઉપયોગ કરવા માટેનું બેંક ખાતું છે.",
                          review_status="AI_ASSISTED_DRAFT"),
    OriginalContentRecord("PILOT-GU-002", "digital_payments", "upi", "gu", "safety",
                          "UPI PIN ની સુરક્ષા કેવી રીતે રાખવી?",
                          "તમારો UPI PIN કે OTP ક્યારેય કોઈની સાથે શેર કરશો નહીં. PIN ફક્ત પૈસા મોકલવા માટે જરૂરી છે, પૈસા મેળવવા માટે નહીં.",
                          review_status="AI_ASSISTED_DRAFT"),
    OriginalContentRecord("PILOT-GU-003", "personal_finance", "emergency_fund", "gu", "concept",
                          "ઇમરજન્સી ફંડ કેમ જરૂરી છે?",
                          "ઇમરજન્સી ફંડ અણધાર્યા તબીબી ખર્ચ કે આવક બંધ થવાની સ્થિતિમાં ઊંચા વ્યાજની લોન લીધા વિના મદદરૂપ થાય છે.",
                          review_status="AI_ASSISTED_DRAFT"),
    OriginalContentRecord("PILOT-GU-004", "insurance", "term_insurance", "gu", "concept",
                          "ટર્મ ઇન્શ્યોરન્સ શું છે?",
                          "ટર્મ ઇન્શ્યોરન્સ એ જીવન વીમાનું સરળ સ્વરૂપ છે જે નિશ્ચિત સમયગાળા માટે પરિવારને આર્થિક સુરક્ષા આપે છે.",
                          review_status="AI_ASSISTED_DRAFT"),
]


def main() -> None:
    out_path = Path("data/staging_pilot_corpus.jsonl")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for rec in RECORDS:
            row = asdict(rec)
            row["content_hash"] = compute_record_hash(rec)
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Wrote {len(RECORDS)} AI_ASSISTED_DRAFT records to {out_path}")


if __name__ == "__main__":
    main()
