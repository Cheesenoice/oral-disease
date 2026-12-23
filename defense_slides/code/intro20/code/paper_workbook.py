import sys, io, zipfile, openpyxl
from openpyxl.styles import Font
from pathlib import Path
p=Path(sys.argv[1])
with zipfile.ZipFile(p) as z,zipfile.ZipFile(p.with_suffix('.fixed.pptx'),'w',zipfile.ZIP_DEFLATED) as target:
    for key in z.namelist():
        raw=z.read(key)
        if key.endswith('.xlsx'):
            w=openpyxl.load_workbook(io.BytesIO(raw))
            t=w.active
            t['A5']='Source: Spacing_IC2IT.pdf, Table 2, n = 477, saved checkpoints'
            for row in t:
                for c in row:
                    c.font=Font(name='Calibri',size=11,bold=c.row==1)
                    if isinstance(c.value,float): c.number_format='0.00%'
            for col in 'ABCD': t.column_dimensions[col].width=19
            buf=io.BytesIO()
            w.save(buf)
            raw=buf.getvalue()
        target.writestr(key,raw)
