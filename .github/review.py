"""Review source as data. Never import, check out or execute the student's code."""
import ast
import base64
import json
import os
import re
from urllib.request import Request, urlopen
from urllib.error import HTTPError

# Replaced when each practice repo is created.
CONFIG = {'file': 'library_api.py', 'id': 'shelf', 'hint': 'Keep the JSON response from main. The number after the comma controls the HTTP status.', 'mate': 'Sam', 'extra': 'self.assertEqual(response.get_json()["book_id"], 99)', 'test': 'Check that the JSON for missing book 99 includes book_id equal to 99.', 'answer': '"""Read-only library API for the Open Shelf mobile app."""\nfrom flask import Flask, jsonify\n\napp = Flask(__name__)\nBOOKS = {1: "Little Women", 2: "Treasure Island"}\n\n\n@app.get("/books/<int:book_id>")\ndef book(book_id):\n    if book_id in BOOKS:\n        return jsonify(title=BOOKS[book_id])\n    return jsonify(error="Book not found", book_id=book_id), 404\n', 'tests': 'import unittest\nfrom library_api import app\n\n\nclass BookTests(unittest.TestCase):\n    def test_lookup(self):\n        client = app.test_client()\n        self.assertEqual(client.get("/books/1").status_code, 200)\n        response = client.get("/books/99")\n        self.assertEqual(response.status_code, 404)\n        self.assertIn("book_id", client.get("/books/77").get_json())\n        # Add a regression check here.\n        self.assertEqual(response.get_json()["book_id"], 99)\n'}


def api(path, data=None, method=None):
    endpoint = 'https://api.github.com/repos/' + os.environ['GITHUB_REPOSITORY'] + '/'
    req = Request(endpoint + path, method=method, data=json.dumps(data).encode() if data else None,
                  headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'], 'Content-Type': 'application/json'})
    with urlopen(req, timeout=15) as result:
        return json.load(result)


def source(sha):
    if not re.fullmatch('[a-f0-9]{40}', sha):
        raise ValueError
    blob = api('git/blobs/' + sha)
    if blob['size'] > 8192:
        raise ValueError
    return base64.b64decode(blob['content']).decode('utf8')


def matches(raw, expected):
    try:
        return ast.dump(ast.parse(raw)) == ast.dump(ast.parse(expected))
    except (ValueError, SyntaxError, RecursionError):
        return False


def feedback(pr, files, commits):
    if not any(len(c['parents']) == 2 and c['parents'][1]['sha'] == pr['base']['sha'] for c in commits):
        return 'I need the team update in this branch. Start from starter, commit your fix, then merge upstream/main. Keep the merge commit.'
    if pr['changed_files'] > 2 or any(f['status'] != 'modified' or f['filename'] not in (CONFIG['file'], 'test_project.py') for f in files):
        return 'Keep this PR focused. Only edit ' + CONFIG['file'] + ' and test_project.py.'
    found = {f['filename']: f['sha'] for f in files}
    if CONFIG['file'] not in found or not matches(source(found[CONFIG['file']]), CONFIG['answer']):
        return 'Please keep both edits. ' + CONFIG['hint'] + ' Run python -m unittest. The practice checker expects the form in the README hint.'
    if 'test_project.py' not in found or not matches(source(found['test_project.py']), CONFIG['tests']):
        return 'The fix looks good. Please add one more test so this bug stays fixed. ' + CONFIG['test'] + '\n\nAdd this line inside the existing test at the comment.\n\n```python\n' + CONFIG['extra'] + '\n```\n\nRun python -m unittest, commit, push and post your review command again.'
    if pr['draft'] or len(pr['title'].strip()) < 10 or not all(x in (pr['body'] or '') for x in ['Refs #1', 'unittest']):
        return 'Mark the PR ready. Use a descriptive title of 10 characters or more. Include Refs #1 and your unittest command in the description.'
    return ''


def main():
    with open(os.environ['GITHUB_EVENT_PATH']) as f:
        event = json.load(f)
    match = re.fullmatch(r'/gitco ([a-f0-9]{32})', event['comment']['body'].strip())
    if not match:
        return
    number = event['issue']['number']
    path = 'pulls/' + str(number)
    pr = api(path)
    if pr['state'] != 'open' or pr['base']['ref'] != 'main' or pr['user']['id'] != event['comment']['user']['id']:
        return
    sha = pr['head']['sha']
    try:
        message = feedback(pr, api(path + '/files'), api(path + '/commits?per_page=100'))
    except (ValueError, UnicodeError, HTTPError):
        message = 'I could not read this change. Check the file sizes and try again.'
    if api(path)['head']['sha'] != sha:
        return
    body = {'project': CONFIG['id'], 'ticket': match[1], 'number': number,
            'sha': sha, 'login': pr['user']['login'], 'githubId': pr['user']['id'],
            'status': 'changes' if message else 'accepted', 'feedback': message}
    req = Request('https://gitco.vercel.app/api/journey', data=json.dumps(body).encode(),
                  headers={'Authorization': 'Bearer ' + os.environ['HOOK'], 'Content-Type': 'application/json'})
    with urlopen(req, timeout=15) as result:
        if not json.load(result).get('linked'):
            message = 'Open the project in Gitco. Check the account name and copy the review command again.'
    review = {'commit_id': sha, 'event': 'REQUEST_CHANGES' if message else 'COMMENT',
              'body': '**' + CONFIG['mate'] + ' · simulated review**\n\n' + (message or 'Practice accepted! You kept both changes and added the regression check. Closing without merging so everyone can practice.')}
    try:
        api(path + '/reviews', review)
    except HTTPError as exc:
        if exc.code not in (403, 422):
            raise
        api('issues/' + str(number) + '/comments', {'body': ('Changes requested. ' if message else '') + review['body']})
    if not message and api(path)['head']['sha'] == sha:
        api(path, {'state': 'closed'}, method='PATCH')


if __name__ == '__main__':
    main()
