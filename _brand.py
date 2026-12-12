import zipfile, re
z=zipfile.ZipFile(r'E:\AI接单\Clawhunt\delivery\work\2679\docx\manual-source.docx')
xml=z.read('word/document.xml').decode('utf-8')
styles=z.read('word/styles.xml').decode('utf-8')
ids=re.findall(r'w:styleId="([^"]+)"',styles)
print('style_ids',[i for i in ids if 'rand' in i or 'Brand' in i])
brand=re.findall(r'<w:r>(?:(?!</w:r>).)*?w:rStyle w:val="(Brand[^"]*)"',xml,re.S)
print('brand_style_refs',len(brand),set(brand))
print('brand_name_count',xml.count('会员空间平台'))