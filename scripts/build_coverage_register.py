#!/usr/bin/env python3
"""Deterministic taxonomy crosswalk; references do not imply commercial qualification."""
import csv
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
source=read(ROOT/'data/source/Commercial_Portfolio_All_Entries.csv')
all_rows=source+[r for p in sorted((ROOT/'data/extensions').glob('*.csv')) for r in read(p)]
opps={r['Opportunity ID or reference']:r for r in all_rows if r['Record type']=='Opportunity / component'}
fields=['Coverage ID','Domain','Field / model','Related opportunity IDs','Treatment','Scope and limitations','Source entry ID']
rows=[]
def add(domain,name,ids='',treatment='Research / build route',note='',source_id=''):
    ids=ids.split()
    assert all(i in opps for i in ids),(name,ids)
    rows.append(dict(zip(fields,[f'COV-{len(rows)+1:04}',domain,name,'; '.join(ids),treatment,note,source_id])))
for r in source:
    if r['Record type']=='Opportunity / component':continue
    ref=r['Opportunity ID or reference']
    add('Source taxonomy: '+r['Record type'],r['Entry / product / service'],ref if ref in opps else '',
        'Preserved source reference','Taxonomy, lineage or alias; not an additional product.',r['Source entry ID'])
for name in sorted({r['Market segment'] for r in opps.values()}):
    add('Market segment',name,'','Catalogue grouping','See the generated subject index and opportunity records.')
assets=[
('Cash, savings, deposits and cash equivalents','OP-748 OP-752'),
('Government bonds, gilts, treasury bills and sovereign debt','OP-743 OP-746 OP-747'),
('Corporate, municipal and inflation-linked bonds','OP-743 OP-746 OP-747'),
('Bond funds, money-market funds and fixed-income ETFs','OP-745 OP-747 OP-749'),
('Listed equities, ordinary and preferred shares','OP-744 OP-749 OP-750'),
('Dividends and distribution income','OP-744 OP-749'),
('ETFs, index funds, mutual funds and investment trusts','OP-745 OP-749'),
('REITs and listed infrastructure funds','OP-745 OP-753'),
('Pensions, retirement savings and investment wrappers','OP-751 OP-752'),
('Residential, commercial, industrial property and land','OP-753 OP-754 OP-755 OP-756 OP-757'),
('Mortgages, rental income, occupancy and renovation','OP-753 OP-754 OP-755 OP-756'),
('Business equity, entrepreneurship, acquisition and franchise','OP-758 OP-759 OP-760 OP-761 OP-762 OP-763 OP-767'),
('Private equity, venture capital and startup interests','OP-761 OP-762 OP-766'),
('Alternative credit, peer-to-peer lending and crowdfunding','OP-597 OP-765'),
('Precious metals, commodities and collectibles','OP-764 OP-765'),
('Equipment ownership, leasing and physical inventory','OP-104 OP-765'),
('Renewable energy and infrastructure asset exposure','OP-745 OP-765'),
('Intellectual property, publishing and licensing royalties','OP-789 OP-793'),
('Digital assets, crypto and tokenised assets','OP-166 OP-765'),
('FX, derivatives and trading strategies (paper research only)','OP-166 OP-610 OP-617'),
('Annuities and insurance-based income research','OP-751 OP-765')]
for name,ids in assets:
    add('Investment and owned asset classes',name,ids,'Asset research / scenario support','Research classification only, not personalised advice, acquisition, an offer, or a live investment. Verify jurisdiction, liquidity, fees, valuation, rights and risks independently.')
online=[
('Editorial planning, production, scheduling and repurposing','OP-768 OP-795'),
('Video, shorts, livestream and creator analytics','OP-770 OP-142 OP-446'),
('Podcasts, original audio and music production','OP-771 OP-052 OP-442'),
('Blogs, newsletters, publishing and evergreen search','OP-772 OP-777 OP-014'),
('Digital advertising, sponsorship and affiliate commissions','OP-773 OP-774 OP-776'),
('Email marketing and permission-based audience development','OP-778 OP-779'),
('Paid memberships, communities and patronage','OP-779 OP-780'),
('Digital downloads, templates, printables, design and stock assets','OP-015 OP-017 OP-091 OP-095 OP-100 OP-775 OP-793'),
('E-books, research libraries, paid data and original media licences','OP-014 OP-090 OP-097 OP-646 OP-789'),
('Online courses, tuition, coaching and educational licensing','OP-151 OP-153 OP-781'),
('Micro-SaaS, recurring software, AI agents, API and usage revenue','OP-012 OP-169 OP-632 OP-638 OP-780'),
('Website themes, CMS plugins and browser extensions','OP-092 OP-784 OP-785 OP-786'),
('Audio, graphics, game engine plugins and extension marketplaces','OP-052 OP-443 OP-453 OP-636 OP-637 OP-786'),
('Online retail, digital storefronts and ecommerce fulfilment','OP-023 OP-063 OP-775 OP-783'),
('Print-on-demand, supplier fulfilment and dropshipping models','OP-782 OP-783'),
('Marketplaces, classified listings, directories, job boards','OP-064 OP-169 OP-170 OP-171 OP-172 OP-661'),
('Game publishing, game assets and original interactive entertainment','OP-066 OP-067 OP-100 OP-454 OP-652'),
('Website hosting, domains and online asset acquisition','OP-173 OP-653 OP-715 OP-718 OP-788'),
('Website monetisation, conversion optimisation, lead generation','OP-777 OP-778 OP-787'),
('Online agencies, consulting and white-label services','OP-023 OP-790 OP-791'),
('Commercial licences, royalties, distribution and rights management','OP-769 OP-789 OP-793'),
('Product and order management, support, documentation and delegation','OP-775 OP-786 OP-791 OP-794'),
('Business validation, acquisition, growth, franchising and operating systems','OP-763 OP-767 OP-792')]
for name,ids in online:
    add('Online and creator business models',name,ids,'Build / validate','Related opportunities are starting points, not proof of a complete implementation or income stream. Check rights, platform terms and demand.')
out=ROOT/'registry/commercial-coverage.csv'
with out.open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
counts=Counter(r['Domain'] for r in rows)
doc=['# Commercial field and business-model coverage','',
     f'The current catalogue contains **{len(opps)} permanent opportunities**. The immutable source has 742 opportunities; append-only intake adds 25 investment/property/business and 28 online/creator opportunities. The coverage index has **{len(rows)} references**; these are taxonomy links, not extra products.','',
     '[Full machine-readable coverage index](../registry/commercial-coverage.csv) · [Live catalogue](../master/README.md) · [Build status](../registry/BUILD_STATUS.md) · [Product library](../products/README.md)','',
     '## Coverage totals','','| Domain | References |','|---|---:|']
doc.extend(f'| {k} | {v} |' for k,v in counts.items())
for domain,group in [('Investment and owned asset classes',assets),('Online and creator business models',online)]:
    doc.extend(['','## '+domain,'','| Field / business model | Related opportunities |','|---|---|'])
    doc.extend('| '+name+' | '+', '.join(ids.split())+' |' for name,ids in group)
doc.extend(['','## Operating boundaries','',
'The 179 original non-product source records (including aliases and lineage) remain intact. New coverage categories and references are not duplicate products. Each product has one stable opportunity ID and a qualified artifact or canonical repository link. New entries carry tentative pricing and delivery assumptions, not market forecasts or measured market size. Market financial instruments are not themselves software products; related build routes are neutral tools for cataloguing, scenario exploration or research. No trades, purchases, accounts, live marketing, affiliate links or financial transactions are authorised by this index. Online businesses require continuing operations, maintenance, rights checks, real customer validation and delivery qualification; passive income is not guaranteed. This is an expandable taxonomy, not a claim that every conceivable business model has been discovered.',''])
(ROOT/'docs/asset-and-online-business-coverage.md').write_text('\n'.join(doc),encoding='utf-8')
print(f'{len(rows)} coverage references; {len(opps)} opportunity IDs validated')
