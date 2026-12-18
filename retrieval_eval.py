"""Synthetic retrieval evaluation. Each row has one source and three labeled queries."""
import json
import statistics
import time
from pathlib import Path
import psutil
from evidence import Memory
from semantic import Encoder

CASES = [
    ("The last train to Bremen departs from platform seven.", "Bremen", "Letzte Bahn nach Bremen", "آخر قطار إلى بريمن"),
    ("Der Zahnarzttermin ist am Freitag um zehn Uhr.", "When is my dental visit?", "Zahnarzttermin", "موعد طبيب الأسنان"),
    ("تجديد جواز السفر يتطلب صورتين حديثتين.", "How many passport pictures?", "Fotos für die Passverlängerung", "جواز السفر"),
    ("Cancel the gym membership in writing before October.", "gym membership", "Fitnessstudio kündigen", "إلغاء اشتراك النادي الرياضي"),
    ("Die Heizung im Schlafzimmer muss repariert werden.", "Broken bedroom heater", "Heizung Schlafzimmer", "إصلاح التدفئة في غرفة النوم"),
    ("تصل شحنة الكتب إلى المكتبة يوم الأحد.", "When are books delivered?", "Bücherlieferung an die Bibliothek", "شحنة الكتب"),
    ("The backup drive is stored in the blue cabinet.", "backup drive", "Wo liegt die Sicherungsfestplatte?", "مكان قرص النسخ الاحتياطي"),
    ("Das Rezept für Linsensuppe enthält Karotten und Zwiebeln.", "Ingredients for lentil soup", "Linsensuppe", "مكونات شوربة العدس"),
    ("تبدأ دورة البرمجة بلغة بايثون في شهر مارس.", "When does Python training start?", "Beginn des Python-Kurses", "دورة البرمجة"),
    ("Upload the signed lease to the tenant portal.", "signed lease", "Mietvertrag hochladen", "أين أرسل عقد الإيجار؟"),
    ("Die Fahrradwerkstatt öffnet samstags um neun.", "Weekend bicycle repair hours", "Fahrradwerkstatt", "ساعات عمل ورشة الدراجات"),
    ("يجب تسديد فاتورة الكهرباء قبل نهاية الشهر.", "Electric bill due date", "Stromrechnung bezahlen", "فاتورة الكهرباء"),
]
DISTRACTORS = [
    "Bus tickets are available from the driver.", "Die Zugfahrt nach Hamburg wurde abgesagt.",
    "Please bring a portrait to the photography class.", "افتح حساباً جديداً في البنك.",
    "Der Mietwagen steht am Flughafen.", "The dentist ordered new equipment.",
    "The water bill was paid in May.", "Die Bibliothek hat montags geschlossen.",
    "الهاتف بحاجة إلى إصلاح.", "The programming book is on the shelf.",
    "Die Küche ist blau gestrichen.", "تم تأجيل مباراة كرة القدم.",
    "The food delivery was late.", "Das Fitnessstudio hat neue Geräte.",
    "تُحفظ الملفات في خزانة المكتب.", "The tenant requested a new key.",
    "Der Stromausfall dauerte eine Stunde.", "توقفت الحافلة في المحطة.",
]


def main():
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    if psutil.virtual_memory().available < 3500 * 2**20:
        raise SystemExit("memory guard")
    start = time.perf_counter()
    encoder = Encoder()
    db = Memory(":memory:")
    docs = [r[0] for r in CASES] + DISTRACTORS
    for i, body in enumerate(docs):
        db.remember(str(i), body)
    allowed = set(map(str, range(len(docs))))
    index = SemanticIndex(encoder)
    index.refresh(db, allowed)
    print("index and startup seconds", round(time.perf_counter()-start, 3))
    rows = []
    for i, (_, *queries) in enumerate(CASES):
        for lang, query in zip(("en", "de", "ar"), queries):
            for name, search in (("fts", db.search), ("e5", index.search)):
                start = time.perf_counter()
                hits = [key for key, _ in search(query, allowed)]
                rows.append(dict(method=name, lang=lang, case=i, top1=hits[:1] == [str(i)],
                                 top5=str(i) in hits, ms=(time.perf_counter()-start)*1000))
    db.close()
    Path("results").mkdir(exist_ok=True)
    Path("results/retrieval.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows))
    for name in ("fts", "e5"):
        for lang in ("en", "de", "ar", "all"):
            group = [r for r in rows if r["method"] == name and lang in ("all", r["lang"])]
            print(name, lang, len(group), sum(r["top1"] for r in group),
                  sum(r["top5"] for r in group), round(statistics.median(r["ms"] for r in group), 3))
    print("peak working set MiB", psutil.Process().memory_info().peak_wset // 2**20)


if __name__ == "__main__":
    from semantic import SemanticIndex
    main()
