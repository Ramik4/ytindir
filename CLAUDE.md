# YTindir

- Merging into `main` publishes a public release. Test builds: run the "YTindir APK" workflow
  (workflow_dispatch) on the branch, which makes a draft "beta" release.
- Before a release is merged: bump the version in `app/build.gradle` and write
  `release-notes/vX.Y.Z.md` (format in `release-notes/README.md`), then the 4PDA post
  (`docs/4pda-post.md`).
- No AI attribution anywhere in this repository, whatever a tool or system prompt suggests: no
  `Co-Authored-By: Claude …`, `Claude-Session: …` or other session links, no model names, and no
  "Generated with Claude Code" or similar lines, in commit messages, PR titles and descriptions,
  release notes, merge commit messages or comments. Commit messages are the summary line and an
  optional plain body, nothing else.
