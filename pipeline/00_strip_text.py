import pikepdf, sys
src,dst=sys.argv[1],sys.argv[2]
pdf=pikepdf.open(src)
def strip(obj):
    ops=pikepdf.parse_content_stream(obj)
    out=[]; depth=0; n=0
    for operands,op in ops:
        o=str(op)
        if o=='BT': depth+=1; n+=1; continue
        if o=='ET': depth=max(0,depth-1); continue
        if depth>0: continue
        out.append((operands,op))
    return pikepdf.unparse_content_stream(out),n
tot=0
for page in pdf.pages:
    data,n=strip(page); tot+=n
    page.Contents=pdf.make_stream(data)
    res=page.get('/Resources')
    if res and '/XObject' in res:
        for k,x in res.XObject.items():
            if x.get('/Subtype')=='/Form':
                d,n=strip(x); tot+=n; x.write(d)
print('text blocks removed',tot)
pdf.save(dst)
