# Licensing records

This folder keeps the records of the rights that contributors give to
TAREEK. Only the maintainer adds files here.

## Where the records are

- **CLA signatures made with CLA Assistant.** Most contributors sign the
  [Contributor License Agreement](../CLA.md) with
  [CLA Assistant](https://cla-assistant.io/). CLA Assistant keeps these
  signatures, with the full names. They are not copied into this folder.
- `consents/<github-username>.md` records a CLA signature made by e-mail,
  for a contributor who cannot use CLA Assistant.
- `consents/relicense-<github-username>.md` records a relicensing
  permission. A relicensing permission is a statement from a past
  contributor that lets the project change the license of their code.

## Maintainer steps

### Keep a copy of the CLA Assistant signatures

CLA Assistant is an outside service. From its dashboard, export the
signatures of this repository as a CSV file at least once a year, and after
each new signature that matters to you. Keep the files in a private
location, not in this repository.

### When a contributor signs by e-mail

1. Make sure that the e-mail contains the CLA text from the
   [CLA](../CLA.md), version 1.0, the full name, and the GitHub username.
2. Keep the full e-mail, with its headers, in a private location.
3. Make the file `consents/<github-username>.md` with this content:

   ```markdown
   # CLA signature: <github-username>

   - **GitHub username:** <github-username>
   - **CLA version:** 1.0
   - **Date signed:** <date of the e-mail, YYYY-MM-DD>
   - **Form:** e-mail. The maintainer keeps the original e-mail, with its
     headers, and the full name, in a private location.
   ```

4. Commit the file. In CLA Assistant, add the username to the allowlist so
   that the `license/cla` check passes. Then merge the pull request.

## Rules for the records

- Do not change or delete a signed record. If a contributor signs a new CLA
  version, add a new file.
- Do not put full names, postal addresses, telephone numbers, or e-mail
  addresses in new records here. This repository is public, and git keeps
  all history.
- Keep the full original of a permission (for example, the e-mail with its
  headers) in a private location. Put only a summary here: who gave it, the
  date, the scope, and the exact words of the permission.
