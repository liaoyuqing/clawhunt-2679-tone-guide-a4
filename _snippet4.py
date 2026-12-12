import zipfile, re
xml = zipfile.ZipFile("docx/manual-source.docx").read("word/document.xml").decode("utf-8")
print("text_nodes", xml.count("<w:t"), "rStyle_refs", len(re.findall(r'w:rStyle w:val="[^"]+"', xml)))
