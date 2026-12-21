#!/usr/bin/env python
# coding: utf-8
"""List the compiled XML with a hash of each file, and compare two lists.

The CI compiles on Windows and on Linux. The XML must be the same on both,
because the zips of a Release are made on Linux only and a user may compile
on Windows. Each compile job writes a manifest, and the compare-xml job
compares the two.

Commands:
  make --xml-dir DIR --output FILE
      Write one line per XML file under DIR (the output of
      `python scripts/run_tests.py --compile-only --output-dir DIR`):
      "<sha256>  <path relative to DIR, with />". The lines are sorted by
      path. The value of creationDateTime (the date of the compile) is
      blanked before hashing; every other byte counts, line endings included.
  compare FILE_A FILE_B
      Exit with 0 if the two manifests list the same files with the same
      hashes, 1 otherwise. Each difference is printed.

Usage:
  python scripts/xml_manifest.py make --xml-dir out --output xml-manifest.txt
  python scripts/xml_manifest.py compare windows/xml-manifest.txt linux/xml-manifest.txt
"""
import argparse
import hashlib
import os
import re
import sys

_DATE = re.compile(br'creationDateTime="[^"]*"')


def file_hash(path):
    # type: (str) -> str
    with open(path, 'rb') as f:
        data = f.read()
    return hashlib.sha256(_DATE.sub(b'creationDateTime=""', data)).hexdigest()


def make(xml_dir):
    # type: (str) -> list
    """Return the sorted list of (relative path, hash) of the XML under xml_dir."""
    entries = []
    for base, _dirs, names in os.walk(xml_dir):
        for name in names:
            if not name.lower().endswith('.xml'):
                continue
            path = os.path.join(base, name)
            rel = os.path.relpath(path, xml_dir).replace(os.sep, '/')
            entries.append((rel, file_hash(path)))
    entries.sort()
    return entries


def write_manifest(entries, path):
    # type: (list, str) -> None
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        for rel, digest in entries:
            f.write('%s  %s\n' % (digest, rel))


def read_manifest(path):
    # type: (str) -> dict
    result = {}
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\r\n')
            if not line:
                continue
            digest, rel = line.split('  ', 1)
            result[rel] = digest
    return result


def compare(a, b, name_a='A', name_b='B'):
    # type: (dict, dict, str, str) -> list
    """Return the differences of two manifests as lines of text."""
    lines = []
    for rel in sorted(set(a) | set(b)):
        if rel not in b:
            lines.append('only in %s: %s' % (name_a, rel))
        elif rel not in a:
            lines.append('only in %s: %s' % (name_b, rel))
        elif a[rel] != b[rel]:
            lines.append('differs: %s' % rel)
    return lines


def main(argv=None):
    # type: (list) -> int
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='command')
    p_make = sub.add_parser('make')
    p_make.add_argument('--xml-dir', required=True)
    p_make.add_argument('--output', required=True)
    p_compare = sub.add_parser('compare')
    p_compare.add_argument('file_a')
    p_compare.add_argument('file_b')
    args = parser.parse_args(argv)

    if args.command == 'make':
        entries = make(args.xml_dir)
        write_manifest(entries, args.output)
        print('%d XML files listed in %s' % (len(entries), args.output))
        # An empty list would make the comparison pass without comparing.
        if not entries:
            print('error: no XML file under ' + args.xml_dir)
            return 1
        return 0
    if args.command == 'compare':
        a = read_manifest(args.file_a)
        b = read_manifest(args.file_b)
        lines = compare(a, b, args.file_a, args.file_b)
        for line in lines:
            print('error: ' + line)
        if not a or not b:
            print('error: an empty manifest')
            return 1
        if lines:
            print('%d differences in %d files.' % (len(lines), len(set(a) | set(b))))
            return 1
        print('The %d XML files are the same.' % len(a))
        return 0
    parser.print_help()
    return 2


if __name__ == '__main__':
    sys.exit(main())
