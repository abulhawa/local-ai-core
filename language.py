"""Accept only complete, unambiguous declarations. Never execute embedded text."""
import re

NAMES = {"english": "en", "german": "de", "arabic": "ar",
         "englisch": "en", "deutsch": "de", "arabisch": "ar",
         "الإنجليزية": "en", "الألمانية": "de", "العربية": "ar"}
RULES = [
    (r"(?:the report must be written in |required language: )(english|german|arabic)", True),
    (r"(english|german|arabic) is required", True),
    (r"(english|german|arabic) is optional", False),
    (r"(englisch|deutsch|arabisch) ist erforderlich", True),
    (r"(englisch|deutsch|arabisch) ist optional", False),
    (r"(?:اللغة )?(الإنجليزية|الألمانية|العربية) مطلوبة", True),
    (r"(?:اللغة )?(الإنجليزية|الألمانية|العربية) اختيارية", False),
]


def extract(text):
    clauses = re.split(r"\.\s+| و(?=ال)", text.strip().casefold().removesuffix("."))
    required, optional = set(), set()
    for clause in clauses:
        for pattern, mandatory in RULES:
            match = re.fullmatch(pattern, clause)
            if match:
                (required if mandatory else optional).add(NAMES[match[1]])
                break
        else:
            return None
    if len(required) == 1 and not required.intersection(optional):
        return next(iter(required))
    return None
