# Changelog

## 0.3.1

- `git sap new` shares files with more Git options, including `-B`, `--track` and `--lock`. You can put the folder before or after `-b`.
- Keep sharing files when an absolute `core.hooksPath` has no `post-checkout` hook or the hook is a regular file without execute permission. Sap checks again before registering the worktree.
- `git sap doctor` explains when submodules or checkout filters at `HEAD` require Git. It exits with status 1 if it finds either or cannot inspect `HEAD`, including on Git versions without `git check-attr --source`. It reports prewarming problems separately.
- Find staging directories left by interrupted checkouts with `git sap doctor`. Inspect them before removing anything: they may hold the only copy of unfinished work.
- `new` and `fork` accept `--include ./target`. In `git sap warm`, you can put `--slots=4` before or after the branch. Bash and Zsh complete branch names in either position.
- If Sap cannot infer a folder in a bare repository, it now explains how to find a linked worktree.

## 0.3.0

- Run `git sap fork -b try/one` to start a new branch at `HEAD` with your unfinished work. Staged and unstaged changes stay separate, even in a partially staged file. Pause edits, staging and builds until the fork finishes.
- Add `--untracked` to copy non-ignored untracked files or `--include target` to reuse an ignored build directory. Check for secrets first.
- Speed up `fork` and `--include` by reading metadata in batches and cloning eligible directories in one APFS call. Sap checks each copied directory and asks Git to verify the new index and worktree registration.

## 0.2.2

- Add `git sap --version`, `git sap doctor` and `--print-path` for scripting worktree creation.
- Install a manual for `git sap --help` and `git help sap`, plus Bash and Zsh completions.
- Keep prewarming active across Homebrew upgrades and cleanup. If you previously ran `warm` with a manually installed binary, run `git sap cool` and enable it again after switching.
- Package a prebuilt executable for Apple Silicon Macs running macOS 15 or later.

## 0.2.1

- Speed up `--include` for directories of build artifacts.
- Coordinate simultaneous worktree registrations and recheck competing paths, symlinks, branch names and starting revisions before registration.

## 0.2.0

- Support multiple prewarmed spares for simultaneous checkouts.
- Reuse matching files from a worktree at the requested revision.
