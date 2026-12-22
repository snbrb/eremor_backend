# Security Rules

Scope: TypeScript + React front end. **MUST** and **MUST NOT** are mandatory. **SHOULD** may be broken only with a written reason.

**Core principle:** the browser is controlled by the user. Client-side checks improve the experience; only the server enforces security.

## 1. Cross-site scripting (XSS)

- Render untrusted data through JSX, which escapes text by default.
- MUST NOT use `dangerouslySetInnerHTML` unless the HTML is sanitized with a maintained library (e.g. DOMPurify) in one shared component.

```tsx
import DOMPurify from 'dompurify';

export function SafeHtml({ html }: { html: string }) {
  return <div dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(html) }} />;
}
```

- MUST NOT use `eval`, `new Function`, string arguments to timers, or `innerHTML` with untrusted data.
- URLs from users or APIs MUST be checked against allowed protocols before use in `href` or `src`.

```ts
const ALLOWED = new Set(['http:', 'https:', 'mailto:']);

export function safeUrl(value: string): string | undefined {
  try {
    const url = new URL(value, window.location.origin);
    return ALLOWED.has(url.protocol) ? url.href : undefined;
  } catch {
    return undefined;
  }
}
```

- MUST NOT spread untrusted objects into props (`<div {...userData} />`).
- External links with `target="_blank"` SHOULD set `rel="noopener noreferrer"`.

## 2. Authentication and sessions

- Session tokens SHOULD be in `HttpOnly`, `Secure`, `SameSite` cookies set by the server.
- MUST NOT store long-lived tokens or secrets in `localStorage` or `sessionStorage`.
- Cookie-authenticated requests that change data MUST have CSRF protection.
- MUST NOT change data with `GET`.
- Logout MUST invalidate the session on the server and clear cached user data.
- Use an established identity provider or library. MUST NOT write your own cryptography or auth protocol.

## 3. Authorization

- The server MUST check permission on every request, including ownership of the specific record.
- Hiding a button or guarding a route is UX only.
- APIs SHOULD return only the fields the user is allowed to see.

## 4. Secrets and configuration

- Everything in the front-end bundle is public, including `VITE_*` and `NEXT_PUBLIC_*` variables.
- MUST NOT put private API keys, database credentials or signing keys in client code.
- MUST NOT commit `.env` files with real values. Commit `.env.example` with placeholders.
- A leaked secret MUST be revoked and replaced. Deleting the commit is not enough.

## 5. Input and data

- Validate all external data at runtime with a schema, on the client and again on the server.
- Redirect targets taken from the URL MUST be limited to an allow list or same-origin paths.
- `postMessage` handlers MUST check `event.origin` and validate `event.data`. MUST NOT send sensitive data to target `*`.
- MUST NOT put passwords, tokens or personal data in URLs, logs, analytics or error reports.

## 6. Browser headers

The host or server SHOULD send:

| Header | Starting value |
| --- | --- |
| `Content-Security-Policy` | `default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'` |
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains` |
| `X-Content-Type-Options` | `nosniff` |
| `Referrer-Policy` | `strict-origin-when-cross-origin` |

- Adjust the policy to the app; avoid `unsafe-inline` and `unsafe-eval` in `script-src`.
- Roll out CSP in report-only mode first.
- Enable HSTS only when every affected subdomain supports HTTPS.
- CORS MUST NOT reflect any origin while allowing credentials.

## 7. Dependencies and supply chain

- MUST commit the lockfile and install in CI from it (`npm ci` or equivalent).
- Before adding a package, check that it is needed, maintained and spelled correctly.
- Run dependency and secret scanning in CI. Fix or formally accept high and critical findings before release.
- SHOULD delay adopting brand-new releases and limit install scripts.
- Third-party scripts MUST be reviewed; use Subresource Integrity for fixed CDN files.

## 8. Release checklist

- [ ] No secrets in code, history or bundle
- [ ] No unsanitized HTML or unchecked URLs
- [ ] Server enforces authorization for every new endpoint
- [ ] No sensitive data in logs or URLs
- [ ] Security headers present in production
- [ ] Dependency scan reviewed
- [ ] Public source maps are a deliberate decision

## 9. Reporting

Report suspected vulnerabilities privately to the project owner, not in a public issue.
