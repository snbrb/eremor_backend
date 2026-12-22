# Architecture and Programming Rules

Scope: TypeScript + React. **MUST** and **MUST NOT** are mandatory. **SHOULD** may be broken only with a written reason in the code or pull request.

## 1. Project structure

Organize by feature, not by file type.

```
src/
├── app/                 # entry point, providers, router, global error boundary
├── pages/               # route components; compose features, no business logic
├── features/
│   └── orders/
│       ├── api/         # requests, response schemas, query hooks
│       ├── components/  # UI used only by this feature
│       ├── hooks/
│       ├── model/       # types and pure business logic (no React)
│       └── index.ts     # public API of the feature
└── shared/              # ui/, lib/, api/, config/ (no business knowledge)
```

- Imports MUST flow one way: `app → pages → features → shared`.
- A feature MUST NOT import another feature's internals. Use its `index.ts`, or compose the two in a page.
- `shared/` MUST NOT import from `features/`, `pages/` or `app/`.
- Circular imports MUST NOT exist.
- Enforce these boundaries with lint rules, not memory.
- Keep code next to where it is used. Move it to `shared/` only when a second consumer needs it.

## 2. TypeScript

Required compiler options:

```json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "noImplicitOverride": true,
    "noFallthroughCasesInSwitch": true
  }
}
```

- MUST NOT use `any`. Use `unknown` and narrow it.
- MUST NOT use `@ts-ignore`. `@ts-expect-error` is allowed with a comment explaining why.
- SHOULD NOT use `as` or `!`. Validate or narrow instead. `as const` is fine.
- Data from outside the program (API, URL, storage, `postMessage`) MUST be validated at runtime with a schema, and the type derived from the schema.
- Model states as discriminated unions so invalid combinations cannot be written.

```ts
// Bad: allows { isLoading: true, error, data }
type State = { isLoading: boolean; error?: Error; data?: User };

// Good
type State =
  | { status: 'loading' }
  | { status: 'error'; error: Error }
  | { status: 'success'; data: User };
```

- `switch` over a union MUST be exhaustive (assign the value to `never` in `default`).
- Exported functions SHOULD declare their return type.

## 3. Components

- One component has one reason to change. Consider splitting above about 150 lines.
- MUST use function components. Error boundaries are the exception (class or a library).
- MUST NOT define a component inside another component.
- Props SHOULD be few and specific. Prefer `children` and composition over many boolean flags.
- Keep business rules in `model/` as pure functions; components only render and wire events.
- List keys MUST be stable IDs. Do not use the array index for lists that can reorder, insert or delete.
- MUST use semantic HTML (`button`, `a`, `label`, `nav`) and support keyboard use.

## 4. State

Choose the first option that works:

| Kind of state | Where it lives |
| --- | --- |
| Can be computed from props or state | Compute during render; do not store it |
| Used by one component | `useState` / `useReducer` |
| Filters, tabs, pagination | URL |
| Server data | A query library (e.g. TanStack Query) |
| Low-frequency app-wide values (theme, session) | Context |
| Complex shared client state | A small store (e.g. Zustand) |

- MUST NOT copy server data or props into local state to keep them "in sync".
- MUST NOT mutate state.

## 5. Effects and hooks

- `useEffect` is only for synchronizing with something outside React.
- MUST NOT use effects to derive data or to respond to a user action. Use render or the event handler.
- Every subscription, timer or listener MUST be cleaned up. Requests MUST be cancelled or their stale results ignored.
- MUST follow the Rules of Hooks, with `react-hooks` lint rules set to error.
- Add `useMemo`, `useCallback` or `memo` only for a measured problem or a required stable reference. If the React Compiler is enabled, rely on it first.

## 6. Data and errors

- Components MUST NOT call `fetch` directly. Go through the feature's `api/` layer on top of one shared HTTP client.
- Every async view MUST handle loading, error, empty and success.
- MUST NOT swallow errors. Handle them, or rethrow to a boundary that reports them.
- Put an error boundary at the app root and around independent sections.
- Show users a clear message and a way to retry. Do not show stack traces.

## 7. Code quality

- Names state intent: `isExpired`, `calculateTotal`, `handleSubmit`.
- Files: `PascalCase.tsx` for components, `useThing.ts` for hooks, `camelCase.ts` otherwise.
- SHOULD use named exports.
- No magic values; name constants.
- No dead code, commented-out code or stray `console.log`.
- Comments explain why, not what.
- Do not add an abstraction until it has a real use. A little duplication is cheaper than the wrong abstraction.

## 8. Performance

- Lazy-load routes and heavy dependencies.
- Virtualize very long lists.
- Check bundle size before adding a dependency.
- Measure before optimizing.

## 9. Definition of done

- [ ] Type check, lint, format and tests pass
- [ ] Module boundaries respected
- [ ] Loading, error and empty states handled
- [ ] Keyboard and screen reader basics work
- [ ] [security.md](security.md) and [testing.md](testing.md) rules met
