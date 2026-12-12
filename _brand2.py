import zipfile, re
z=zipfile.ZipFile(r'E:\AI接单\Clawhunt\delivery\work\2679\docx\manual-source.docx')
styles=z.read('word/styles.xml').decode('utf-8')
print(re.findall(r'w:styleId="([^"]+)"',styles)[:40])
xml=z.read('word/document.xml').decode('utf-8')
i=xml.find('rStyle')
print(xml[i-400:i+200] if i>0 else 'NO_RStyle')