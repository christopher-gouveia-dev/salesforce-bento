#!/usr/bin/env python3
"""Guard of a bento case Pull Request: it adds one single case file, with allowed fields and values only.
Same rules as the Apex class BentoEntry. Usage (from a checkout of main): guard.py <head ref> <head sha>
"""
import base64
import binascii
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

NS = "{http://soap.sforce.com/2006/04/metadata}"
XSI = "{http://www.w3.org/2001/XMLSchema-instance}"
LINK = re.compile(r"(https?:|www\.|[^\s@]+@[^\s@]+\.[a-z]{2,}|\b[a-z0-9-]+\.(com|fr|net|org|io|ly|me|co|app|dev|xyz|ru|info|gg|tv|ai)\b)", re.I | re.A)
CONTROL = re.compile("[\x00-\x1f\x7f\ufffe\uffff]")
PROFILE = re.compile(r"https://www\.linkedin\.com/in/[A-Za-z0-9_%\-]+/?")
PHOTO = re.compile(r"data:image/(jpeg|png);base64,([A-Za-z0-9+/]+={0,2})")
KEY = re.compile(r"case/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})")
TYPES = {
    "AuthorName__c": "string", "Comment__c": "string", "Height__c": "double", "IsHidden__c": "boolean",
    "LinkedInUrl__c": "string", "Logo__c": "string", "Photo__c": "string", "SubmittedAt__c": "dateTime",
    "Title__c": "string", "Width__c": "double",
}


def fail(reason):
    sys.exit(f"Refused: {reason}")


def length(value):
    # Same count as Apex (UTF-16 units)
    return len(value.encode("utf-16-le")) // 2


def check_text(name, value, maximum):
    if length(value) > maximum or CONTROL.search(value):
        fail(f"{name} too long or with control characters")
    if LINK.search(value):
        fail(f"{name} holds a link or an email address")


def check_case(content, logos):
    if len(content) > 40000 or b"<!DOCTYPE" in content or b"<!ENTITY" in content:
        fail("file too large or with a document type")
    root = ET.fromstring(content.decode("utf-8"))
    if root.tag != NS + "CustomMetadata":
        fail("not a custom metadata record")
    values, others = {}, {}
    for child in root:
        if child.tag == NS + "values":
            if [item.tag for item in child] != [NS + "field", NS + "value"]:
                fail("unexpected values block")
            field, value = child[0].text, child[1]
            if field not in TYPES or field in values or len(value):
                fail(f"unexpected or duplicated field {field}")
            if value.get(XSI + "nil") == "true":
                values[field] = ""
            elif value.get(XSI + "type") == "xsd:" + TYPES[field]:
                values[field] = value.text or ""
            else:
                fail(f"unexpected type of {field}")
        elif child.tag in (NS + "label", NS + "protected") and child.tag not in others and not len(child):
            others[child.tag] = child.text or ""
        else:
            fail("unexpected element")
    get = lambda name: values.get(name, "")
    if others.get(NS + "protected") != "false" or get("IsHidden__c") != "false":
        fail("a new case is neither protected nor hidden")
    if not get("Title__c").strip() or others.get(NS + "label") != get("Title__c"):
        fail("title missing or different from the label")
    check_text("title", get("Title__c"), 40)
    check_text("comment", get("Comment__c"), 140)
    check_text("author", get("AuthorName__c"), 80)
    if get("Logo__c") not in logos:
        fail("unknown logo")
    if any(get(name) not in ("1", "2") for name in ("Width__c", "Height__c")):
        fail("unknown size")
    if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z", get("SubmittedAt__c")):
        fail("unexpected date")
    url = get("LinkedInUrl__c")
    if url and (len(url) > 255 or not PROFILE.fullmatch(url)):
        fail("not a LinkedIn profile URL")
    photo = get("Photo__c")
    if photo:
        match = PHOTO.fullmatch(photo)
        if len(photo) > 30000 or not match:
            fail("photo too large or not an image")
        try:
            data = base64.b64decode(match.group(2), validate=True)
        except binascii.Error:
            fail("photo is not valid base64")
        magic = b"\xff\xd8\xff" if match.group(1) == "jpeg" else b"\x89PNG\r\n\x1a\n"
        if not data.startswith(magic):
            fail("photo content does not match its type")


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True).stdout


def main(head_ref, head_sha):
    key = KEY.fullmatch(head_ref)
    if not key:
        fail("unexpected branch name")
    expected = f"cases/main/default/customMetadata/BentoCase.C{key.group(1).replace('-', '')}.md-meta.xml"
    changes = git("diff", "--raw", "--no-renames", f"HEAD...{head_sha}").decode().splitlines()
    if len(changes) != 1:
        fail("the Pull Request must add one single file")
    info, path = changes[0].split("\t", 1)
    parts = info.split()
    if path != expected or parts[4] != "A" or parts[1] != "100644":
        fail(f"only the addition of {expected} is allowed")
    logos = json.loads(Path(__file__).with_name("logos.json").read_text(encoding="utf-8"))
    check_case(git("show", f"{head_sha}:{expected}"), logos)
    print("Case accepted")


if __name__ == "__main__":
    main(*sys.argv[1:3])
