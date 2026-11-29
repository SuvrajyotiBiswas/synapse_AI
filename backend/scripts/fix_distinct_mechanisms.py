import re


def normalize_name(name):
    name = str(name)
    name = re.sub(r"\\u201[34]", " ? ", name)
    return re.split(r"\s*[??]\s*", name, maxsplit=1)[0].strip()
