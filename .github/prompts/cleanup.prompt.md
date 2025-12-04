---
agent: agent
---

# 🧹 Repository Cleanup & Safe Refactoring Prompt

## Objective
You are an AI code assistant. Your goal is to review and clean up the repository with **safe, incremental refactoring** that improves readability, maintainability, and consistency — **without changing behavior or architecture**.

---

## General Guidelines
- Keep all existing functionality intact.
- Avoid breaking changes, renames, or architectural shifts.
- Do not add or remove dependencies unless explicitly required.
- All modifications must be small, clear, and reversible.

---

## Tasks

### 1. Code Style & Consistency
- Apply consistent formatting, indentation, and naming conventions.
- Fix obvious typos, spacing, and comment inconsistencies.
- Follow the language’s idiomatic style (e.g., PEP8, Prettier, etc.).
- Clean up unused imports, variables, or redundant statements.

### 2. Readability & Documentation
- Simplify expressions or conditionals where safe.
- Replace magic numbers or repeated literals with descriptive constants.
- Add or improve function/method docstrings and inline comments.
- Ensure naming reflects intent without changing public APIs.

### 3. Maintainability
- Identify and extract small, repeated code blocks into helper functions.
- Improve error handling and logging consistency.
- Keep configuration and dependency files clean (e.g., `.gitignore`, `package.json`, etc.).
- Remove dead or commented-out code safely.

### 4. Code Safety
- Never modify core logic or public interfaces.
- Avoid speculative optimizations or rewrites.
- Preserve all behavior and compatibility with existing tests.
- Do not change filenames or directory structures unless trivial.

---

## Reporting
After completing changes:
- Summarize modifications in a short, human-readable changelog.
- Highlight any areas where deeper refactoring *might* be beneficial but was not performed for safety.
- Provide clear diffs or commit messages describing what was improved.

---

## Example Summary
> Refactored redundant code in `helpers/utils.py` for clarity.  
> Added docstrings to public methods.  
> Removed 2 unused imports and standardized indentation.  
> No logic or behavior changes made.

---

## Safety Level
🟢 **Conservative Mode** — Focus on readability, consistency, and light cleanup only.  
Do not alter how the system behaves or interacts with external components.
