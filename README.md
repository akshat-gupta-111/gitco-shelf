# Open Shelf

A Flask project for [Gitco](https://gitco.akshatcodes.me). This repo is for practice. GitHub issues, comments and pull requests here are public.

## Issue #1

The library API sends a success status even when a book is missing. Fix the error response in GET /books/<id>. Return HTTP 404 for a missing book.

1. Fork this project and clone your fork. Open the folder. Use Python 3.11 or newer and Git. The starter branch comes from the original repo.
2. Set up a virtual environment. On Windows, use `.venv\Scripts\Activate.ps1` in PowerShell instead of the source line.

```sh
git remote add upstream https://github.com/akshat-gupta-111/gitco-shelf.git
git fetch upstream
git switch -c fix-shelf upstream/starter
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest
```

3. The first test should fail. Edit `library_api.py`. Run the tests again, then save the fix.

```sh
git add library_api.py
git commit -m "Fix issue one"
git merge upstream/main
```

4. Git should stop with a conflict. Sam changed the same line. Their update says “I added the requested book ID to our error JSON so the library app can show it. Keep that field.” Remove the conflict markers and keep both changes. If you need to start this merge again, use `git merge --abort` before redoing it. Avoid rebasing or squashing for this exercise.

```sh
python -m unittest
git add library_api.py
git commit -m "Combine both changes"
git push -u origin fix-shelf
```

5. Open a pull request against the original main branch. Use a clear title and include `Refs #1` and `python -m unittest` in your description. Copy your public review comment from Projects in Gitco. Post it as a separate PR comment. Never post your sign-in key.
6. Read the review. Update test_project.py, run the tests, commit, push and post the same command again. The bot compares Python structure without running your code. It closes accepted PRs without merging. The starter branch stays available for everyone.

Try the app locally with `python -m flask --app library_api run`.

<details><summary>Stuck? See the exact form for this exercise.</summary>

Before merging, change `return jsonify(error="Book not found"), 200` to `return jsonify(error="Book not found"), 404`.

After merging, use `return jsonify(error="Book not found", book_id=book_id), 404`. Other valid solutions may fall outside this practice checker.
</details>
