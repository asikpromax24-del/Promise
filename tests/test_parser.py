import pytest
import datetime
from utils.parser import parse_natural_language

def test_natural_language_parser():
    text = "রফিক ভাইকে শুক্রবারের মধ্যে ৫০০০ টাকা ফেরত দেব"
    parsed = parse_natural_language(text)
    
    assert parsed["promise_type"] == "outbound"
    assert parsed["person"] == "রফিক"
    assert "৫০০০" in parsed["title"]
    assert isinstance(parsed["deadline"], datetime.datetime)

def test_self_promise_parser():
    text = "প্রতিদিন ৩০ মিনিট পড়াশোনা করব"
    parsed = parse_natural_language(text)
    
    assert parsed["promise_type"] == "self"
    assert isinstance(parsed["deadline"], datetime.datetime)