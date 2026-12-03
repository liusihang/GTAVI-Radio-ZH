"""Build a Traditional Chinese variant from the released Simplified Chinese data.

Requires the official Python package opencc==1.4.2. Run with --help for inputs.
Only cue.zh and two language/provenance meta values change in the database.
"""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import importlib.metadata
import io
from itertools import zip_longest
import json
from pathlib import Path
import re
import sqlite3
import zipfile

import opencc

ROOT = Path(__file__).resolve().parents[1]
SOURCE_SHA256 = '9c6ea4fea8fc10370198754bbae51ec077f444fff3063096e4ddf8ffbcb599c0'
DATABASE_SHA256 = '05650d33ff8d13cd27b2c7b61df4d596cd90ce9e5a8878d086670e6fb67a070b'
SRT_SHA256 = '684efa0b0e92f5932e42d8bf258dbadc506b2b58963db5cf00a85f998e8bbd84'
VERSION = '2026-12-03-r3'


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def english_words(text):
    return set(re.findall(r'[a-z0-9]+', text.casefold()))


def present(entity, words):
    return english_words(entity) <= words


class Converter:
    def __init__(self, lexicon):
        self.base = opencc.OpenCC(lexicon['opencc']['config'])
        self.rules = {r['hans']: r for r in lexicon['rules']}
        self.pattern = re.compile('|'.join(re.escape(s) for s in sorted(self.rules, key=len, reverse=True)))

    def convert(self, zh, src, context):
        """Convert ordinary text and insert protected, officially spelled names."""
        words = context if isinstance(context,set) else english_words(context)
        cue_words = english_words(src)
        changes = []
        spans = []
        end = 0
        for match in self.pattern.finditer(zh):
            r = self.rules[match[0]]
            scope = r.get('scope_english', [])
            available = cue_words if r.get('cue_scope') else words
            if scope and not any(present(en, available) for en in scope):
                continue
            if any(present(en, cue_words) for en in r.get('exclude_english', [])):
                continue
            if any(zh[match.end():].startswith(s) for s in r.get('exclude_zh_suffix', [])):
                continue
            if any(zh[:match.start()].endswith(s) for s in r.get('exclude_zh_prefix', [])):
                continue
            target = r['hant']
            if r.get('full_english') and present(r['full_english'], cue_words):
                target = r['full_hant']
            spans.extend([self.base.convert(zh[end:match.start()]), target])
            end = match.end()
            if target != self.base.convert(match[0]):
                changes.append(dict(hans=match[0], hant=target, english=r['english']))
        spans.append(self.base.convert(zh[end:]))
        return ''.join(spans), changes


def srt_blocks(text):
    for block in re.split(r'\n\s*\n', text.lstrip('\ufeff').replace('\r\n','\n').strip()):
        number, stamp, content = block.split('\n', 2)
        if not number.isdecimal() or not re.fullmatch(r'\d{2,}:\d{2}:\d{2},\d{3} --> \d{2,}:\d{2}:\d{2},\d{3}',stamp):
            raise ValueError('Invalid source SRT header')
        yield number, stamp, content


def pack(dest, folder, files):
    with zipfile.ZipFile(dest, 'w', zipfile.ZIP_DEFLATED, compresslevel=4) as z:
        for p in files:
            z.write(p, p.relative_to(folder).as_posix())
    with zipfile.ZipFile(dest) as z:
        for p in files:
            with z.open(p.relative_to(folder).as_posix()) as f:
                if hashlib.file_digest(f, 'sha256').hexdigest() != sha(p):
                    raise ValueError(f'Archive round-trip mismatch: {p}')


def build(source_zip, srt_zip, output):
    lexicon = json.loads((ROOT/'data/zh-Hant-terms.json').read_text())
    if importlib.metadata.version('opencc') != lexicon['opencc']['version']:
        raise ValueError('Use the pinned official opencc package version')
    if sha(source_zip) != SOURCE_SHA256:
        raise ValueError('The input is not the published Simplified Chinese r3 archive')
    if sha(srt_zip) != SRT_SHA256:
        raise ValueError('The SRT input is not the released Simplified Chinese r3 archive')
    output.mkdir(parents=True, exist_ok=False)
    baseline = output/'source.sqlite'
    folder = output/f'GameSub-字幕文件库-{VERSION}-zh-Hant'
    path = folder/'GameSub/Radio_library_CHT.sqlite'
    path.parent.mkdir(parents=True)
    with zipfile.ZipFile(source_zip) as z:
        data = z.read('GameSub/Radio_library_CHS.sqlite')
        baseline.write_bytes(data)
        path.write_bytes(data)
    if sha(baseline) != DATABASE_SHA256:
        raise ValueError('Unexpected input database')
    converter = Converter(lexicon)
    old = sqlite3.connect(baseline)
    db = sqlite3.connect(path)
    tracks = old.execute('select n,id,title,duration,info from tracks order by n').fetchall()
    track_ids = {r[0]: r[1] for r in tracks}
    original = old.execute('select rowid,n,a,b,src,zh,speaker from cue order by rowid').fetchall()
    contexts = defaultdict(list)
    for _,n,_,_,src,_,_ in original:
        contexts[n].append(src)
    contexts = {n:english_words('\n'.join(texts)) for n,texts in contexts.items()}
    content_map = {}
    details = []
    expected_chinese = {}
    matched = Counter()
    changed = 0
    for rowid,n,a,b,src,zh,speaker in original:
        target, adjustments = converter.convert(zh,src,contexts[n])
        expected_chinese[rowid] = target
        if not target.strip() or target.count('\n')!=zh.count('\n'):
            raise ValueError('A translated line was lost or inserted')
        if target != zh:
            db.execute('update cue set zh=? where rowid=?',(target,rowid))
            changed += 1
        before, after = zh+'\n'+src, target+'\n'+src
        if before in content_map and content_map[before]!=after:
            raise ValueError('An identical bilingual cue has inconsistent name conversion')
        content_map[before] = after
        for r in adjustments:
            matched[r['hans'],r['hant']] += 1
        if adjustments:
            details.append(dict(audio_id=track_ids[n],start_seconds=a,end_seconds=b,
                                source=src,simplified=zh,traditional=target,adjustments=adjustments))
    db.execute("insert into meta values('subtitle_language','zh-Hant')")
    db.execute("insert into meta values('subtitle_conversion',?)",(json.dumps(dict(
        source_database_sha256=DATABASE_SHA256,opencc=lexicon['opencc'],
        terms_sha256=sha(ROOT/'data/zh-Hant-terms.json')), ensure_ascii=False),))
    db.commit()

    if db.execute('pragma integrity_check').fetchall()!=[('ok',)]:
        raise ValueError('SQLite integrity check failed')
    if tracks!=db.execute('select n,id,title,duration,info from tracks order by n').fetchall():
        raise ValueError('Track metadata changed')
    fixed='select rowid,n,a,b,src,speaker from cue order by rowid'
    if old.execute(fixed).fetchall()!=db.execute(fixed).fetchall():
        raise ValueError('Timing, source text, cue order or speakers changed')
    fingerprint_sql='select h,n,t from fp order by h,n,t'
    sentinel=object()
    fp_count=0
    for before,after in zip_longest(old.execute(fingerprint_sql),db.execute(fingerprint_sql),fillvalue=sentinel):
        if before!=after:
            raise ValueError('Audio fingerprints changed')
        fp_count+=1
    # Read every persisted value back. Converting already-traditional text a
    # second time is not a valid check for a Simplified-to-Traditional converter.
    for rowid,zh in db.execute('select rowid,zh from cue order by rowid'):
        if zh != expected_chinese[rowid]:
            raise ValueError('Persisted Chinese differs from the expected conversion')
    db.close()
    old.close()
    print(f'Checked {len(original)} cues and {fp_count} unchanged fingerprints',flush=True)

    srt_count=0
    srt_digests={}
    with zipfile.ZipFile(srt_zip) as z:
        for name in z.namelist():
            if not name.endswith('.srt'):
                continue
            blocks=list(srt_blocks(z.read(name).decode('utf-8-sig')))
            result=[]
            for number,stamp,content in blocks:
                if content not in content_map:
                    raise ValueError(f'The source SRT is not the released database content: {name}, {number}')
                result.append(f'{number}\n{stamp}\n{content_map[content]}\n\n')
            dest=folder/name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(''.join(result),encoding='utf-8')
            actual=list(srt_blocks(dest.read_text()))
            if [(n,t) for n,t,_ in actual]!=[(n,t) for n,t,_ in blocks]:
                raise ValueError(f'SRT timing changed: {name}')
            srt_digests[name]=sha(dest)
            srt_count+=1
        # Preserve the established field names and relative paths for consumers.
        index=list(csv.DictReader(io.StringIO(z.read('音轨索引.tsv').decode('utf-8-sig')),delimiter='\t'))
        if len(index)!=len(tracks):
            raise ValueError('Unexpected track index')
        for r in index:
            r['SRT SHA256']=srt_digests[r['SRT 路径']]
        with (folder/'音轨索引.tsv').open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(index[0]),delimiter='\t')
            writer.writeheader(); writer.writerows(index)
        (folder/'双语字幕编号映射.jsonl').write_bytes(z.read('双语字幕编号映射.jsonl'))

    with (folder/'專有名詞調整明細.jsonl').open('w',encoding='utf-8') as f:
        for item in details:
            f.write(json.dumps(item,ensure_ascii=False)+'\n')
    with (folder/'專有名詞核對.tsv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,delimiter='\t')
        writer.writerow(['简体基线用法','繁體官方用法','出現次數','英文','官方來源'])
        for (hans,hant),count in sorted(matched.items()):
            r=converter.rules[hans]
            writer.writerow([hans,hant,count,' / '.join(r['english']),
                             ' / '.join(s['table_id']+':'+s['label_hash'] for s in r['sources'])])
    digest=sha(path)
    audit=dict(version=VERSION,language='zh-Hant',database_file='GameSub/Radio_library_CHT.sqlite',
               source_database_sha256=DATABASE_SHA256,
               database_sha256=digest,opencc=lexicon['opencc'],tracks=len(tracks),cues=len(original),
               fingerprint_rows=fp_count,changed_chinese_cues=changed,
               official_name_adjusted_cues=len(details),official_name_rules_used=len(matched),
               official_name_adjustments=sum(matched.values()),srt_files=srt_count,
               checks=dict(sqlite_integrity=True,unchanged_tracks_and_metadata=True,
                           unchanged_source_timing_order_speakers=True,identical_fingerprints=True,
                           chinese_line_counts_preserved=True,all_chinese_values_read_back=True,
                           all_srt_content_matches_database=True,all_srt_ids_and_timings_preserved=True))
    instructions=(f'GameSub 字幕庫更新 · {VERSION} · 繁體中文\n\n'
                  '資料庫檔案：GameSub/Radio_library_CHT.sqlite\n'
                  '1. 完全退出 Veyra，備份軟體目錄 GameSub/library.sqlite。\n'
                  '2. 將本包 Radio_library_CHT.sqlite 複製到軟體的 GameSub 目錄，並將副本命名為 library.sqlite。\n'
                  '3. 字幕模式選「中文優先」或「雙語」，即顯示繁體中文。\n'
                  '獨立 GameSub：可用 --db 直接指定 Radio_library_CHT.sqlite，或將副本命名為 library.sqlite。\n'
                  '簡體庫為 Radio_library_CHS.sqlite，繁體庫為 Radio_library_CHT.sqlite。\n\n'
                  f'5,056 條音軌，33,397 條雙語字幕。\nRadio_library_CHT.sqlite SHA256: {digest}\n')
    (folder/'Veyra安装说明.txt').write_text(instructions,encoding='utf-8-sig')
    (folder/'使用说明.md').write_text(
        '# GTAVI-Radio-ZH 繁體中文字幕庫\n\n'
        '對應的繁體資料庫檔名為 `Radio_library_CHT.sqlite`。Veyra 安裝時將所選資料庫的副本命名為 '
        '`library.sqlite`；獨立 GameSub 可透過 `--db` 直接指定原檔名。\n\n'
        '本版從已發布的 r3 簡體庫轉換而來。一般文字使用 OpenCC s2tw，'
        '專有名詞按本地官方 data.rpf 的繁體中文資源核對；沒有確切官方對照的名稱沿用既有譯名轉換字形。\n\n'
        '5,056 條識別音軌、33,397 條雙語字幕；原語、字幕編號、時間、音軌資料及音訊指紋均保持一致。'
        'r3 的 Final Act 第 1 集對軸與其他三集共六處接話切點全部保留。\n\n'
        'SRT 上方為繁體譯文，下方為原語。目錄及索引欄名沿用簡體版，便於按 audio_id 對照。'
        '整集回听/ 含 20 集播客及 15 集電台談話的連續字幕。\n\n'
        '專有名詞核對.tsv 列出相較直接字形轉換另行調整的官方譯名，'
        '專有名詞調整明細.jsonl 記錄受影響音軌、時間及前後文字。'
        '雙語字幕編號映射保留簡體基線的校訂來源；詳見校验.json。\n',encoding='utf-8')
    dump(folder/'校验.json',audit)
    runtime=output/f'GTAVI-Radio-ZH-{VERSION}-zh-Hant.zip'
    subtitles=output/f'GTAVI-Radio-ZH-{VERSION}-zh-Hant-SRT.zip'
    pack(runtime,folder,[path,folder/'Veyra安装说明.txt'])
    pack(subtitles,folder,sorted(p for p in folder.rglob('*') if p.is_file() and p.suffix!='.sqlite'))
    audit['archives']=[dict(name=p.name,bytes=p.stat().st_size,sha256=sha(p)) for p in (runtime,subtitles)]
    dump(output/'build-result.json',audit)
    print(json.dumps(audit,ensure_ascii=False,indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-zip',type=Path,required=True)
    parser.add_argument('--srt-zip',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True,help='New local output directory')
    args=parser.parse_args()
    build(args.source_zip,args.srt_zip,args.output)
