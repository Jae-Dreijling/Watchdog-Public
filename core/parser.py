from typing import List


def contains_error(line: str, keywords: List[str]) -> bool:
    line_lower = line.lower()
    for keyword in keywords:
        if keyword.lower() in line_lower:
            return True
    return False
