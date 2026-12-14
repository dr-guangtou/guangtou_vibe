# Lessons

## 2026-11-15

- Compare complete portable source sets when reconciling project feedback. This
  copy's font and card changes and the provider's bilingual example were both
  needed; a whole-directory replacement without review would have lost valid work.
- Naming a font family does not load a font. Preserve the bundled files and
  license notices, and verify actual same-origin font requests.
- Use a fresh Sphinx environment for the delivery and commit gate. Incremental
  builds can omit warnings from source files that are not re-read.
- Keep `font-size-adjust: none` on Sphinx Design's hidden link text. The inherited
  article adjustment otherwise made duplicate card-link labels visible in testing.
