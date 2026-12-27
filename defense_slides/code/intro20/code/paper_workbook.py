import re, sys, io, zipfile, openpyxl
from openpyxl.styles import Font
from pathlib import Path
p=Path(sys.argv[1])
with zipfile.ZipFile(p) as z,zipfile.ZipFile(p.with_suffix('.fixed.pptx'),'w',zipfile.ZIP_DEFLATED) as target:
    for key in z.namelist():
        raw=z.read(key)
        slide=re.fullmatch(r'ppt/slides/slide(\d+)\.xml',key)
        if slide:
            raw=re.sub(rb'(<p:cNvPr [^>]*name="Page"[^>]*>(?:(?!</p:sp>).)*?<a:t>)\d+(</a:t>)',
                       lambda m:m[1]+slide[1].zfill(2).encode()+m[2],raw,flags=re.S)
        if key.endswith('.xlsx'):
            w=openpyxl.load_workbook(io.BytesIO(raw))
            t=w.active
            if t.max_row==6 and t['A6'].value=='Khe thưa': t['A8']='Source: va.vi.json, tai.vi.json, tri.vi.json (validation AP50)'
            elif t.max_row>=5: t['A7']='Source: notebooks/00_dataset_atlas.ipynb, cell 13'
            else: t['A5']='Source: Spacing_IC2IT.pdf, Table 2, n = 477, saved checkpoints'
            for row in t:
                for c in row:
                    c.font=Font(name='Calibri',size=11,bold=c.row==1)
                    if isinstance(c.value,float): c.number_format='0.00%'
            for col in 'ABCD': t.column_dimensions[col].width=19
            buf=io.BytesIO()
            w.save(buf)
            result=io.BytesIO()
            with zipfile.ZipFile(buf) as src, zipfile.ZipFile(result,'w',zipfile.ZIP_DEFLATED) as dst:
                for item in src.namelist():
                    data=src.read(item)
                    if item.startswith('xl/worksheets/'):
                        import re
                        data=re.sub(rb'<v>(0\.\d+)</v>',lambda m: b'<v>'+str(float(m[1])).encode()+b'</v>',data)
                    dst.writestr(item,data)
            raw=result.getvalue()
        target.writestr(key,raw)
