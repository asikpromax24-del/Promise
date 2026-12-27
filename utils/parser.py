import datetime
import re

def parse_natural_language(text: str) -> dict:
    """
    Limited Bengali / English Natural Language Parser for V1.
    Example: "রফিক ভাইকে শুক্রবারের মধ্যে ৫০০০ টাকা ফেরত দেব"
    """
    text_lower = text.lower()
    
    # Determine type
    promise_type = "self"
    person = None
    
    # Simple heuristics
    if "কাউকে" in text_lower or "কে" in text_lower or "ভাই" in text_lower or "বন্ধু" in text_lower or "ক্লায়েন্ট" in text_lower or "দাব" in text_lower or "ফেরত দেব" in text_lower or "পাঠাব" in text_lower:
        if "আমাকে" in text_lower or "দেবে" in text_lower or "পাঠাবে" in text_lower:
            promise_type = "inbound"
        else:
            promise_type = "outbound"
            
    # Extract person name if outbound/inbound
    # Common words suffix like ভাইকে, কে, কে
    words = text.split()
    if promise_type != "self" and len(words) > 0:
        person = words[0] # Simple extraction heuristic for V1

    # Deadline calculation (Default to 3 days later if not specified)
    days_offset = 3
    if "আজ" in text_lower:
        days_offset = 0
    elif "আগামীকাল" in text_lower or "কাল" in text_lower:
        days_offset = 1
    elif "শুক্রবার" in text_lower:
        days_offset = 5
    elif "সপ্তাহ" in text_lower:
        days_offset = 7

    deadline = datetime.datetime.utcnow() + datetime.timedelta(days=days_offset, hours=20) # 8 PM

    return {
        "promise_type": promise_type,
        "person": person or ("নিজ" if promise_type == "self" else "অন্য ব্যক্তি"),
        "title": text,
        "description": text,
        "deadline": deadline
    }