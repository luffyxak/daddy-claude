# What to look for when filling in Judgment

The script measures files. These are the questions only reading the code answers, grouped by stack. Answer the ones that matter for the work ahead; skip the rest.

## Every project

- Where does a request, command or job enter, and what path does it take to the data and back?
- Where is configuration read, and how does it reach the code that uses it (env vars, a settings object, dependency injection)?
- What is the error model: exceptions, result types, error codes? Is there a shared error type or a central handler?
- Which logger, and what does a typical log line look like?
- Which parts are generated, vendored or owned by another team? Do not hand-edit those.
- What does the CI workflow run that the package scripts do not? That is part of "done".

## Python

- Package layout: `src/` layout or flat? Absolute or relative imports?
- Typing: full type hints and a checker in CI, partial, or none? Match it.
- Data shapes: dataclasses, Pydantic models, attrs, TypedDict or plain dicts?
- Framework seams: Django apps and managers, FastAPI routers and dependencies, Flask blueprints.
- Tests: pytest fixtures in `conftest.py`, factories, or `unittest` classes? How is the database handled in tests?

## JavaScript and TypeScript

- Module style: ESM or CommonJS, default or named exports, path aliases from `tsconfig.json`.
- `strict` mode on? How are `null` and `undefined` handled?
- Data fetching and state: a shared client, React Query, Redux, signals, server components?
- Styling: Tailwind, CSS modules, styled-components? Is there a design-system folder to reuse?
- Validation at the edges: Zod, Yup, io-ts, hand-written?
- Tests: Vitest or Jest, Testing Library queries by role or by test id, MSW for network?

## Go

- Layout: `cmd/`, `internal/`, `pkg/`? Interfaces declared by the consumer or the producer?
- Errors: wrapping with `%w`, sentinel errors, custom types? `errors.Is` and `errors.As` usage.
- Context passing, logging library (`slog`, zap, zerolog), table-driven tests, testify or stdlib only.

## Rust

- Workspace crates and which one owns what. `anyhow` for apps, `thiserror` for libraries?
- Async runtime, error and `Result` aliases, feature flags in `Cargo.toml`.
- `unwrap()` policy: allowed in tests only? Clippy lints set in `lib.rs` or `clippy.toml`.

## Java and Kotlin

- Spring stereotypes and package-by-layer vs package-by-feature. Constructor injection?
- DTO vs entity separation, mapping library, null handling (Optional, Kotlin nullability).
- JUnit version, mocking library, test slices.

## Ruby

- Rails conventions in use (service objects, concerns, form objects)? RuboCop config.
- RSpec style: `let`, factories, request vs controller specs.

## PHP

- Laravel or Symfony idioms: form requests, service container bindings, Eloquent scopes.
- PSR-12 or a custom PHP CS Fixer ruleset. PHPUnit or Pest.

## Mobile and desktop

- Flutter: state management (Riverpod, Bloc, Provider), widget file structure, golden tests.
- Swift: SwiftUI vs UIKit, concurrency model, SwiftLint rules.
- Electron or Tauri: which process owns what, how IPC is typed.

## Infrastructure

- Terraform modules and naming, remote state, how environments are split.
- Docker: base images, multi-stage builds, which compose file is used in development.

Write what you find as short, checkable statements. "Handlers call services; services call repositories; nothing else touches the DB" is useful. "The code is well organized" is not.
