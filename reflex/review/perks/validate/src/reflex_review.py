#!/usr/bin/env python3
"""Bounded, read-only review-report integrity check for a governed perk.

Does NOT authenticate Git remotes/objects, certify a finding, or accept feedback.
"""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

LIMIT = 131072
ROW = re.compile(r'^\| \*\*(P[1-3])\*\* \| (.*?) \| (.*?) \| (.*?) \|$', re.M)
ROW_START = re.compile(r'^\|\s+\*\*P\d+\*\*', re.M)
HEX40 = re.compile(r'[0-9a-f]{40}')
HEX64 = re.compile(r'[0-9a-f]{64}')
ID = re.compile(r'R\d{2,3}')


def read_bounded(value: str) -> tuple[Path, bytes]:
    path = Path(value)
    if not path.is_absolute() or path.is_symlink():
        raise ValueError('INPUT_PATH_POLICY')
    fd = os.open(path, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= LIMIT:
            raise ValueError('INPUT_SIZE_OR_TYPE')
        raw = os.read(fd, LIMIT + 1)
        if len(raw) != info.st_size:
            raise ValueError('INPUT_CHANGED_OR_TOO_LARGE')
        return path, raw
    finally:
        os.close(fd)


def checked(md_path: str, json_path: str) -> dict:
    md_file, md_raw = read_bounded(md_path)
    js_file, js_raw = read_bounded(json_path)
    if md_file.parent != js_file.parent or md_file.name == js_file.name:
        raise ValueError('INPUT_PAIR_POLICY')
    md = md_raw.decode('utf-8')
    doc = json.loads(js_raw)
    if not isinstance(doc, dict) or doc.get('schema') != 'reflex/self-review-export/v0.1':
        raise ValueError('REVIEW_SCHEMA')
    if doc.get('status') != 'red_review_pending_owner' or doc.get('authority') != 'derived_from_human_review_markdown_not_generated_judgment':
        raise ValueError('REVIEW_AUTHORITY')
    if doc.get('source_sha256') != hashlib.sha256(md_raw).hexdigest():
        raise ValueError('REVIEW_MARKDOWN_DRIFT')
    source = doc.get('source')
    if (not isinstance(source, str) or Path(source).name != md_file.name
            or Path(source).is_absolute() or '..' in Path(source).parts):
        raise ValueError('REVIEW_SOURCE_PATH')
    subjects = doc.get('subjects')
    if not isinstance(subjects, dict) or not subjects or len(subjects) > 4:
        raise ValueError('REVIEW_SUBJECTS')
    for item in subjects.values():
        if (not isinstance(item, dict) or not HEX40.fullmatch(str(item.get('commit')))
                or not isinstance(item.get('timestamp'), str)
                or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}', item['timestamp'])):
            raise ValueError('REVIEW_SUBJECT_PIN_FORMAT')
    rows = ROW.findall(md)
    findings = doc.get('findings')
    if (not isinstance(findings, list) or not 0 < len(findings) <= 100
            or len(rows) != len(findings) or len(rows) != len(ROW_START.findall(md))):
        raise ValueError('REVIEW_ROWS')
    counts = {k: 0 for k in ('P1', 'P2', 'P3')}
    for index, (row, finding) in enumerate(zip(rows, findings), start=1):
        if not isinstance(finding, dict):
            raise ValueError('REVIEW_FINDING')
        priority, claim, observation, correction = row
        title = re.search(r'^\*\*(.*?)\*\*', claim)
        if (not title or finding.get('priority') != priority
                or finding.get('id') != f'R{index:02d}'
                or finding.get('title') != title.group(1)
                or finding.get('claim') != claim
                or finding.get('observation') != observation
                or finding.get('proposed_correction') != correction
                or finding.get('owner_disposition') != 'pending'):
            raise ValueError('REVIEW_ROW_DRIFT_OR_DISPOSITION')
        anchors = finding.get('anchors')
        if not isinstance(anchors, list) or not 0 < len(anchors) <= 16:
            raise ValueError('REVIEW_UNANCHORED')
        for anchor in anchors:
            if not isinstance(anchor, dict):
                raise ValueError('REVIEW_ANCHOR')
            path = anchor.get('path')
            if (anchor.get('subject') not in subjects or not isinstance(path, str)
                    or not path or Path(path).is_absolute() or '..' in Path(path).parts
                    or not HEX40.fullmatch(str(anchor.get('blob_oid')))
                    or type(anchor.get('start_line')) is not int or type(anchor.get('end_line')) is not int
                    or anchor['start_line'] < 1 or anchor['end_line'] < anchor['start_line']):
                raise ValueError('REVIEW_ANCHOR_FORMAT')
            if not any('`' + path + ':' + str(anchor['start_line']) in field for field in (claim,)):
                raise ValueError('REVIEW_ANCHOR_NOT_IN_CLAIM')
        counts[priority] += 1
    if doc.get('counts') != counts:
        raise ValueError('REVIEW_COUNTS')
    return {'schema': 'reflex/review-validation/v0.1',
            'status': 'valid_report_integrity_only',
            'findings': len(findings), 'counts': counts,
            'markdown_sha256': hashlib.sha256(md_raw).hexdigest(),
            'json_sha256': hashlib.sha256(js_raw).hexdigest(),
            'source_authenticated': False, 'findings_adjudicated': False,
            'owner_disposition': 'pending', 'action_authorized': False}


def main() -> int:
    try:
        result = checked(os.environ['REVIEW_MD_FILE'], os.environ['REVIEW_JSON_FILE'])
        store = Path(os.environ['RECORD_STORE'])
        if not store.is_absolute() or not store.is_dir() or store.is_symlink():
            raise ValueError('RECORD_STORE_POLICY')
        output = store / 'review_validation.json'
        with output.open('x', encoding='utf-8') as stream:
            json.dump(result, stream, indent=2)
            stream.write('\n')
        print(json.dumps({'tool': 'reflex_review', 'status': 'ok',
                          'findings': result['findings'], 'scope': 'report_integrity_only'}))
        return 0
    except (OSError, ValueError, KeyError, UnicodeError, TypeError, json.JSONDecodeError) as exc:
        # The error class, not input values or paths, crosses stdout/stderr.
        print(json.dumps({'tool': 'reflex_review', 'status': 'refused',
                          'code': type(exc).__name__}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
