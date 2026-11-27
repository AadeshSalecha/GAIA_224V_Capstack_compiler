#!/usr/bin/env python3
"""Build an editable academic poster from the approved frozen report summary.
All text, workflows, quantitative charts and QR modules are native PPTX shapes.
No live database, evaluation rerun, grading key, grades file, or model API is read.
"""
from pathlib import Path
import argparse
import json
import re
import shutil
import subprocess
import tempfile
from itertools import groupby
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from reportlab.graphics.barcode.qr import QrCodeWidget

OUT = Path(__file__).resolve().parent
TEMPLATE = Path('/workspace/attachments/ee5c7947-65fd-49b7-878b-a19fc10ea2c1/poster-template-alice-kim.pptx')
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--template', type=Path, default=TEMPLATE)
parser.add_argument('--render', action='store_true', help='Also render PDF and PNG with LibreOffice + PyMuPDF')
args=parser.parse_args()
TEMPLATE=args.template
PPTX = OUT / 'fin_climate_finance_poster_draft.pptx'
MAROON='8C1515'; INK='242424'; MUTED='5F6367'; LIGHT='F5F4F2'; LINE='C9C7C3'; WHITE='FFFFFF'; AMBER='FFF1CF'; AMBERTEXT='795000'; GRAY='7E858C'; LIGHTMAROON='F7EBEB'
FONT='Arial'
TEXTS=[]
prs=Presentation(str(TEMPLATE))
prs.slide_width=Inches(36); prs.slide_height=Inches(24)
slide=prs.slides[0]
for sh in list(slide.shapes):
    sh._element.getparent().remove(sh._element)
# Do not retain the template's unused seal as a hidden embedded asset.
for rel in list(slide.part.rels.values()):
    if rel.reltype.endswith('/image'): slide.part.drop_rel(rel.rId)
slide.background.fill.solid(); slide.background.fill.fore_color.rgb=RGBColor.from_string(WHITE)

# Shapes use inches for physical poster dimensions, points for type and lines.
def rect(x,y,w,h,fill=None,line=None,lw=1, radius=False, name=''):
    sh=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill:
        sh.fill.solid(); sh.fill.fore_color.rgb=RGBColor.from_string(fill)
    else: sh.fill.background()
    if line:
        sh.line.color.rgb=RGBColor.from_string(line); sh.line.width=Pt(lw)
    else: sh.line.fill.background()
    if name: sh.name=name
    # Override the example template theme's default shape shadow.
    for er in sh._element.xpath('.//a:effectRef'): er.set('idx','0')
    return sh

def tx(x,y,w,h,text,size=25,color=INK,bold=False,align=PP_ALIGN.LEFT,fill=None,margin=0,italic=False,name=''):
    if fill: rect(x,y,w,h,fill)
    sh=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    if name: sh.name=name
    tf=sh.text_frame; tf.clear(); tf.word_wrap=True
    tf.margin_left=tf.margin_right=Inches(margin)
    tf.margin_top=tf.margin_bottom=0
    tf.vertical_anchor=MSO_ANCHOR.TOP
    for i,line in enumerate(text.split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.text=line; p.alignment=align
        p.space_before=Pt(0); p.space_after=Pt(0)
        p.line_spacing=1.12
        for r in p.runs:
            r.font.name=FONT; r.font.size=Pt(size); r.font.bold=bold
            r.font.italic=italic; r.font.color.rgb=RGBColor.from_string(color)
    TEXTS.append(text)
    return sh

def rule(x,y,w,color=LINE,lw=1): return rect(x,y,w,.012,color)
def section(x,y,w,label):
    rect(x,y,w,.68,MAROON)
    tx(x+.24,y+.11,w-.48,.5,label,31,WHITE,True)

def arrow(x,y,w=14.5):
    # A modest native vector arrow maintains the visual reading direction.
    sh=slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW,Inches(x+w/2-.16),Inches(y),Inches(.32),Inches(.40))
    sh.fill.solid(); sh.fill.fore_color.rgb=RGBColor.from_string(MAROON); sh.line.fill.background()
    for er in sh._element.xpath('.//a:effectRef'): er.set('idx','0')
    return sh

def workflow(y,num,title,body):
    rect(10.23,y,15.1,1.68,LIGHT,line=LINE,lw=.75)
    rect(10.23,y,.79,1.68,MAROON)
    tx(10.23,y+.51,.79,.6,str(num),35,WHITE,True,PP_ALIGN.CENTER)
    tx(11.28,y+.17,13.75,.48,title,29,MAROON,True)
    tx(11.28,y+.76,13.75,.80,body,24.5)

def barchart(y,title,items,maxval,ticks,chart_name):
    tx(26.3,y,9.05,.48,title,25,INK,True)
    x0=29.78; plotw=4.52; rowh=.63; y0=y+.73
    for i,(label,val,col) in enumerate(items):
        yy=y0+i*rowh
        tx(26.3,yy+.025,3.28,.44,label,21.5)
        # Every bar width is derived from its frozen numeric value.
        rect(x0,yy+.035,plotw*val/maxval,.34,col,name=f'{chart_name}: {label} = {val}%')
        tx(x0+plotw*val/maxval+.11,yy-.003,1.15,.43,f'{val:g}%',22.5,col,True)
    axis_y=y0+len(items)*rowh+.06
    rule(x0,axis_y,plotw,LINE)
    for t in ticks:
        xx=x0+plotw*t/maxval
        rect(xx,axis_y,.012,.10,LINE)
        tx(xx-.36,axis_y+.13,.72,.35,f'{t:g}%',17.5,MUTED,False,PP_ALIGN.CENTER)
    return axis_y+.53

# Full-width academic title band; author is an explicit editable placeholder.
rect(0,0,36,2.62,MAROON)
tx(.62,.46,34.8,1.08,'fin: Evidence-grounded capital-provider matching for climate finance',58,WHITE,True)
tx(.66,1.80,34.6,.47,'Aadesh Salecha  ·  CS224V  |  Editable poster draft',23,WHITE)

# Template-aligned columns: left 9.25 in; center 15.8 in; right 9.65 in.
LX=.35; LW=9.25; CX=9.9; CW=15.8; RX=26.0; RW=9.65
section(LX,2.98,LW,'Motivation')
tx(.66,3.96,8.63,1.86,'Climate deals need several financing layers. Mandates are sparse and buried in documents; analysts need reasons they can verify.',27)
rect(.66,6.22,8.63,1.91,LIGHTMAROON)
tx(.93,6.49,8.08,.55,'Unknown ≠ ineligible',32,MAROON,True)
tx(.93,7.15,8.04,.78,'Missing evidence becomes an assumption.\nOnly validated restrictions eliminate.',23.5)

section(LX,8.86,LW,'Data & evaluation')
# Two-column data summary; all counts are the report's frozen snapshot.
tx(.68,9.93,4.10,.72,'4,667',43,MAROON,True)
tx(.69,10.75,4.10,.77,'capital providers',23)
tx(5.05,9.93,4.1,.72,'~31,400',43,MAROON,True)
tx(5.06,10.75,4.10,.88,'typed mandate\nclauses',23)
rule(.69,12.04,8.6)
tx(.68,12.40,4.10,.72,'161 / 64',41,MAROON,True)
tx(.69,13.25,4.1,.90,'held-out deals /\ninvestors',23)
tx(5.05,12.40,4.10,.72,'7 / 11',41,MAROON,True)
tx(5.06,13.25,4.1,.90,'real briefs /\ncapital-stack slots',23)
tx(.69,14.83,8.55,1.04,'Each held-out deal and its derived clauses are removed before evaluation.',24)
tx(.69,16.20,8.55,.78,'Frozen report benchmark;\nthese are not live database counts.',20.5,MUTED,italic=True)

section(LX,17.66,LW,'Next steps & demo')
tx(.68,18.63,8.60,1.57,'Evaluate the LLM reranking prototype on a fresh split. Complete the planned human rationale review.',25.5)
# QR modules are native PPTX rectangles, including the four-module quiet zone.
URL='https://gaia-224v.pages.dev/'
qr=QrCodeWidget(URL,barLevel='M'); qr.qr.make(); matrix=qr.qr.modules
qr_x=.70; qr_y=20.76; qr_size=2.44; border=4; n=len(matrix); mod=qr_size/(n+2*border)
rect(qr_x,qr_y,qr_size,qr_size,WHITE,line=LINE,lw=.7)
for r,row in enumerate(matrix):
    c=0
    for dark,g in groupby(row):
        count=len(list(g))
        if dark: rect(qr_x+(c+border)*mod,qr_y+(r+border)*mod,count*mod,mod,INK,name='QR module run')
        c+=count
tx(3.43,21.05,5.8,.46,'Try the public demo',25.5,MAROON,True)
link=tx(3.43,21.70,5.8,.78,'gaia-224v.pages.dev',22.5,MUTED)
for p in link.text_frame.paragraphs:
    for r in p.runs: r.hyperlink.address=URL

# Large central method area follows the dominant center of the example template.
section(CX,2.98,CW,'Method')
tx(10.23,3.97,15.10,.89,'LLMs translate and explain.\nSQL + Z3 decide eligibility.',29,INK,True)
workflow(5.28,1,'Intake  /  LLM','Quote typed deal facts from the brief.\nUnstated terms remain unresolved.')
arrow(10.23,7.10,15.1)
workflow(7.64,2,'SatIR@300  /  SQL','Retrieve a high-recall shortlist, ordered by supporting evidence; pass 300 providers per slot.')
arrow(10.23,9.46,15.1)
workflow(10.00,3,'VERDICT  /  Z3 + MaxSMT','Use hard restrictions and soft deal facts; report assumptions and minimal “fits if…” changes.')
arrow(10.23,11.82,15.1)
workflow(12.36,4,'Rank + explain','Rank by documented fit; write prose rationales from the solver trace only.')

# A real, source-grounded explanatory example: no private contact information.
tx(10.25,14.66,15.0,.53,'Worked example  /  CGIF guarantee',30,MAROON,True)
rect(10.24,15.49,7.33,2.14,LIGHT,line=LINE,lw=.75)
rect(17.83,15.49,7.51,2.14,LIGHT,line=LINE,lw=.75)
tx(10.51,15.71,6.8,.46,'Deal',25.5,INK,True)
tx(10.51,16.32,6.82,1.03,'Pakistan • USD 10M guarantee\nFinancing currency / tenor unstated',24)
tx(18.10,15.71,6.97,.46,'Mandate evidence',25.5,INK,True)
tx(18.10,16.32,6.97,1.03,'ASEAN+3 only\nRestriction not human-validated',24)
rect(10.24,17.99,15.10,3.00,AMBER,line='D9BB74',lw=.8)
tx(10.57,18.24,14.4,.47,'INCONCLUSIVE',25,AMBERTEXT,True)
tx(10.57,18.91,14.4,.72,'Fits if geography were within ASEAN+3.',29,INK,True)
tx(10.57,19.88,14.38,.88,'An unchecked restriction cannot yield ineligible.\nMissing terms remain assumptions to check.',24)
rule(10.25,21.66,15.07)
tx(10.25,22.04,15.0,1.28,'Evaluated: original SatIR@300 → VERDICT.\nLLM reranking prototype: not benchmarked here.\nSatIR@20 → LLM and the agent ranked more plausibly to GPT.',23,MUTED)

# Results: two vector charts with literal values, explicit units and populations.
section(RX,2.98,RW,'Results')
barchart(3.97,'Top-10 held-out recall  /  n = 161',[
 ('fin (ours)',41,MAROON),('SatIR only',29,GRAY),('Deal-count lookup',36,GRAY)],50,[0,25,50],'Held-out top10 recall')
barchart(7.98,'Reported GPT claim support (88 rationales/method)',[
 ('fin (ours)',93.9,MAROON),('SatIR@20 → LLM',81.2,GRAY),('Agent (SQL + web)',68.5,GRAY)],100,[0,50,100],'GPT claim support')
tx(26.3,11.36,9.03,.51,'Reconstructed archives; no contradicted fin claims.',20.5,MUTED)
rule(26.31,12.02,9.03)
tx(26.30,12.25,4.23,.68,'34%',40,MAROON,True)
tx(26.31,12.99,4.24,1.00,'52/151 true investors\nreaching solver lost if\nmissing → reject',19.5)
tx(31.08,12.25,4.2,.68,'97 / 97',40,MAROON,True)
tx(31.09,13.00,4.20,.84,'violations rejected¹\nwith the right fact',21.5)
tx(26.31,14.03,9.03,.43,'¹ Stress test treats restrictions as validated.',18.5,MUTED)

# Human graph intentionally contains no data marks, values, CI, or numerical axis.
section(RX,14.75,RW,'Human preference & limitations')
rect(26.31,15.69,9.03,.62,AMBER,line='D9BB74',lw=.7)
tx(26.4,15.80,8.85,.43,'HUMAN REVIEW PENDING',25,AMBERTEXT,True,PP_ALIGN.CENTER)
for xx,label in [(26.31,'Preferred explanation share'),(30.98,'Mean preference rank\n(lower is better)')]:
    rect(xx,16.60,4.36,2.18,None,line=LINE,lw=1)
    tx(xx+.15,16.81,4.06,.68,label,20.5,INK,True,PP_ALIGN.CENTER)
    tx(xx+.15,17.77,4.06,.48,'Awaiting completed review',19.5,MUTED,False,PP_ALIGN.CENTER)
tx(26.31,19.10,9.03,1.42,'23 matched comparisons / 69 original rationales.\nSame provider, brief and slot; three methods.\n7 briefs / 9 slots; identity-masked author preference.',21.5)
rule(26.31,20.80,9.03)
tx(26.31,21.08,9.03,1.80,'Silver labels: one known investor per deal.\nGPT grounding uses reconstructed archives.\nOne GPT grader; author has prior familiarity.\nShared-provider sample; human preference only.\nNo factual accuracy or ranking validation.',21.5)

# Small source footer, retained as editable text and as PPTX notes.
rule(.35,23.51,35.30)
tx(.48,23.63,35.0,.30,'Source: frozen project report, §§3–7 and Tables 3–5  •  Adapted from SatIR (arXiv:2604.08849) and VERDICT (arXiv:2609.03366)',15.5,MUTED)

notes = slide.notes_slide.notes_text_frame
notes.text = ('DRAFT — human review pending. All statistics are the report benchmark snapshot, not current app data. '
 'Frozen top-10 recall: fin 41%, SatIR only 29%, deal-count lookup 36%, n=161 held-out deals. '
 'GPT claim support (claim-level; 88 rationales per method): fin 93.9%, SatIR@20 → LLM 81.2%, agent (SQL+web) 68.5%. '
 'Missing-as-reject loses 52 of the 151 true investors reaching the solver (34% rounded). '
 'The human-preference frames are empty; the review is not complete. The preference study compares 23 matched triplets (69 original rationales), three methods, seven briefs and nine financing slots. Within each comparison, the provider, brief and slot are shared. Best/worst choices permit ties, skip and none useful; older absolute ratings are not preference votes. The author has prior familiarity and comparisons select shared recommendations. This evaluates explanation preference, not grounding, factual accuracy or provider ranking. GPT claim support is reported against reconstructed archives, not claimed as an audit of original model inputs. '
 'Original SatIR@300 → VERDICT was evaluated. The current trace-based reranking prototype is not benchmarked here. '
 'The source template supplies only the maroon three-column structure; its placeholder project and author text are not facts. '
 'Author/course line: Aadesh Salecha · CS224V, supplied for this draft.')
prs.core_properties.title='fin: Evidence-grounded capital-provider matching for climate finance'
prs.core_properties.subject='Academic research poster draft — human review pending'
prs.core_properties.author='Aadesh Salecha'
prs.core_properties.keywords='fin, SatIR, VERDICT, climate finance, human review pending, frozen benchmark'
prs.core_properties.comments='Built as editable native PowerPoint shapes from the approved poster plan.'
prs.save(str(PPTX))

# Artifact-only QA: bounds + text manifest; no source repo files are written.
issues=[]
for i,sh in enumerate(slide.shapes):
    if sh.left < 0 or sh.top < 0 or sh.left+sh.width > prs.slide_width+8 or sh.top+sh.height > prs.slide_height+8:
        issues.append({'index':i,'name':sh.name,'reason':'outside slide'})
word_count=len(re.findall(r"\S+",' '.join(TEXTS)))
manifest={'output':PPTX.name,'slides':len(prs.slides),'size_inches':[36,24],
 'editable_shapes':len(slide.shapes),'visible_word_count':word_count,'bounds_issues':issues,
 'chart_values':{'top10_recall_percent':{'fin':41,'SatIR only':29,'Deal-count lookup':36},
 'gpt_claim_support_percent':{'fin':93.9,'SatIR@20 → LLM':81.2,'Agent (SQL + web)':68.5}},
 'chart_notes':'Point estimates only. Recall percentages are rounded report values. No confidence intervals are fabricated.',
 'missing_as_reject':{'lost':52,'true_investors_reaching_solver':151,'reported_rounded_percent':34},
 'grounding_units':'reported claim-level supported share against reconstructed archives; 88 rationales per method',
 'human_results':'PENDING: no data marks, values, confidence intervals or numerical axes',
 'human_review_design':{'comparison_count':23,'original_rationale_count':69,'required_choices_per_comparison':2,'method_count':3,'brief_count':7,'slot_count':9,'matching':'Same provider, brief and financing slot within each comparison','selection':'Common providers within the three methods original top-eight recommendation lists','design':'Identity-masked, single-author explanation preference study; prior familiarity and shared-recommendation selection','pending_panels':['Preferred explanation share','Mean preference rank (lower is better)'],'analysis_unit':'Matched comparison, summarized with equal weight per original brief; 69 rationales are not independent observations'},
 'qr_url':URL,'qr_matrix_modules':n}
(OUT/'poster_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
(OUT/'poster_text.txt').write_text('\n\n'.join(TEXTS)+'\n')
print(json.dumps(manifest,indent=2))

if args.render:
    import fitz
    soffice=shutil.which('soffice') or '/opt/codex/runtimes/codex-primary-runtime/dependencies/bin/override/soffice'
    profile=Path(tempfile.mkdtemp(prefix='.lo-profile-',dir=OUT))
    try:
        subprocess.run([soffice, '-env:UserInstallation='+profile.as_uri(), '--headless', '--convert-to', 'pdf', '--outdir', str(OUT), str(PPTX)],check=True)
    finally:
        shutil.rmtree(profile,ignore_errors=True)
    pdf=OUT/'fin_climate_finance_poster_draft.pdf'
    with fitz.open(pdf) as doc:
        page=doc[0]
        scale=2400/page.rect.width
        page.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False).save(OUT/'fin_climate_finance_poster_preview.png')
        print('Rendered PDF/PNG; PDF word count:',len(page.get_text().split()))
