# Testing Rules

Scope: TypeScript + React. **MUST** and **MUST NOT** are mandatory. **SHOULD** may be broken only with a written reason.

**Core principle:** test behavior that users and callers depend on, not implementation details.

## 1. Tools

| Purpose | Recommended |
| --- | --- |
| Unit and component tests | Vitest + React Testing Library |
| User interactions | `@testing-library/user-event` |
| Network mocking | Mock Service Worker (MSW) |
| End-to-end | Playwright |
| Accessibility | axe |

## 2. What to test where

| Level | Covers | Amount |
| --- | --- | --- |
| Static | Types and lint | All code |
| Unit | Business rules in `model/`, utilities | Every branch that matters |
| Component / integration | Features with their hooks and API layer | Most UI tests |
| End-to-end | Critical journeys (sign in, checkout) | Few |

## 3. Rules

- Every bug fix MUST include a test that fails without the fix.
- New behavior MUST include tests in the same pull request.
- Tests MUST be independent and pass in any order.
- MUST NOT call real external services from unit or component tests.
- MUST NOT use fixed sleeps. Wait for a visible result.
- MUST NOT use real personal data or production credentials.
- MUST NOT leave `.only` in committed code. A skipped test needs a reason and an issue link.

## 4. Naming and layout

- Place tests next to the code: `OrderList.tsx`, `OrderList.test.tsx`.
- Put end-to-end tests in `e2e/`.
- Name tests by behavior: `shows an error and lets the user retry`.
- Structure each test as Arrange, Act, Assert.

## 5. Component tests

Query in this order: `getByRole`, `getByLabelText`, `getByText`, and `getByTestId` only as a last resort.

```tsx
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';
import { LoginForm } from './LoginForm';

test('submits the entered email', async () => {
  const user = userEvent.setup();
  const onSubmit = vi.fn();
  render(<LoginForm onSubmit={onSubmit} />);

  await user.type(screen.getByLabelText(/email/i), 'test@example.com');
  await user.click(screen.getByRole('button', { name: /sign in/i }));

  expect(onSubmit).toHaveBeenCalledWith({ email: 'test@example.com' });
});
```

- MUST NOT assert on internal state, private functions or CSS class names used only for styling.
- SHOULD NOT mock your own components or hooks. Mock at the boundary (network, time, browser APIs).
- Avoid large snapshots. Assert the specific thing that matters.

## 6. Required cases

For every data-driven view, test:

- [ ] Loading
- [ ] Success
- [ ] Empty
- [ ] Error and retry
- [ ] Unauthorized or forbidden, if it applies

For every form, test valid submit, invalid input, server error and double submit.

For security helpers, test hostile input, for example a `javascript:` URL or HTML containing event handlers.

## 7. Coverage

- Target at least 80% branch coverage overall and close to 100% for money, permissions and validation logic.
- Coverage shows what was not run. It does not prove the tests are good.
- MUST NOT write assertion-free tests to raise the number.

## 8. CI

Every pull request MUST pass, in order:

1. Type check
2. Lint and format check
3. Unit and component tests with coverage
4. Production build
5. End-to-end smoke tests

A flaky test is a bug. Fix it or quarantine it with an owner and a deadline; do not just rerun until it passes.
