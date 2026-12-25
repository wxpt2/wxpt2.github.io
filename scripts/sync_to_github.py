#!/usr/bin/env python3
"""Sync tracked source files to GitHub via REST API (bypasses git transport).

Usage:
    export GITHUB_TOKEN=ghp_xxx
    python scripts/sync_to_github.py [commit_message]

Environment:
    GITHUB_TOKEN   Personal Access Token with `repo` and `workflow` scopes.
    GITHUB_OWNER   Optional, defaults to wxpt2.
    GITHUB_REPO    Optional, defaults to wxpt2.github.io.
"""

import os
import sys
import json
import base64
import subprocess

TOKEN = os.environ.get('GITHUB_TOKEN')
if not TOKEN:
    sys.exit('Error: GITHUB_TOKEN is not set.')

OWNER = os.environ.get('GITHUB_OWNER', 'wxpt2')
REPO = os.environ.get('GITHUB_REPO', 'wxpt2.github.io')
API = 'https://api.github.com'
MESSAGE = sys.argv[1] if len(sys.argv) > 1 else 'Update blog content'


def curl(method, path, payload=None):
    cmd = ['curl', '-s', '--fail', '--max-time', '40', '-X', method,
           '-H', 'Authorization: Bearer ' + TOKEN,
           '-H', 'Accept: application/vnd.github+json',
           '-H', 'Content-Type: application/json']
    if payload is not None:
        cmd += ['--data-binary', '@-']
    cmd.append(API + path)
    inp = json.dumps(payload).encode('utf-8') if payload is not None else None
    out = subprocess.check_output(cmd, input=inp)
    return json.loads(out.decode('utf-8'))


def main():
    files = subprocess.check_output(['git', 'ls-files'], text=True).strip().splitlines()
    print(f'Syncing {len(files)} tracked files to {OWNER}/{REPO} ...')

    ref = curl('GET', f'/repos/{OWNER}/{REPO}/git/ref/heads/main')
    parent_sha = ref['object']['sha']

    tree = []
    for f in files:
        with open(f, 'rb') as fh:
            content = base64.b64encode(fh.read()).decode('ascii')
        blob = curl('POST', f'/repos/{OWNER}/{REPO}/git/blobs',
                    {'content': content, 'encoding': 'base64'})
        tree.append({'path': f, 'mode': '100644', 'type': 'blob', 'sha': blob['sha']})

    t = curl('POST', f'/repos/{OWNER}/{REPO}/git/trees', {'tree': tree})
    c = curl('POST', f'/repos/{OWNER}/{REPO}/git/commits',
             {'message': MESSAGE, 'tree': t['sha'], 'parents': [parent_sha]})
    curl('PATCH', f'/repos/{OWNER}/{REPO}/git/refs/heads/main', {'sha': c['sha']})
    print('Commit:', c['sha'])
    print('GitHub Actions will rebuild and publish to https://' + OWNER + '.github.io/')


if __name__ == '__main__':
    main()
