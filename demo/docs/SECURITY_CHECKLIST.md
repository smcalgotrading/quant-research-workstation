# Security Checklist Before Publishing

Use this checklist for every public demo release.

## Source boundary

- [ ] The demo is an independent source tree.
- [ ] No imports reference the private application or private packages.
- [ ] No copied private algorithms, formulas or helper functions remain.
- [ ] No internal class, patch or experiment names reveal development history.

## Sensitive values

- [ ] No credentials, tokens, chat IDs, webhooks or API keys.
- [ ] No absolute local paths or usernames.
- [ ] No private email addresses, server addresses or database strings.
- [ ] No proprietary feature names or setup conditions.
- [ ] No production thresholds, presets or risk values presented as real defaults.

## Artifacts and data

- [ ] No trained models, metadata sidecars or caches.
- [ ] No real market datasets or exported client data.
- [ ] No logs, screenshots or reports containing private paths or values.
- [ ] Synthetic exports are marked `synthetic: true`.

## Git hygiene

- [ ] Run a secret scanner before commit.
- [ ] Review the complete Git diff, not only the current files.
- [ ] Confirm `.gitignore` excludes models, data, logs, caches and local settings.
- [ ] Create a fresh repository or orphan branch if private files ever existed in Git history.
- [ ] Do not rely on deleting a file in a later commit; secrets remain in history.
