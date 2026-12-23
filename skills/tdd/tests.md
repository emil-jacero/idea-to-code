# Good and Bad Tests

## Good Tests

**Integration-style**: Test through real interfaces, not mocks of internal parts. A good test builds the input through the public API, calls the public entry point and asserts on the observable result, such as the status of a checkout.

In Go, put the test in an external test package (`package shop_test`). The compiler then allows only the public API.

Characteristics:

- Tests behavior users/callers care about
- Uses public API only
- Survives internal refactors
- Describes WHAT, not HOW
- One logical assertion per test

## Bad Tests

**Implementation-detail tests**: Coupled to internal structure. A test that patches or spies on an internal collaborator and asserts on its call count or arguments, or that calls a private method or an unexported helper, breaks on a refactor with no change of behavior.

Red flags:

- Mocking internal collaborators
- Testing private methods (a `_name` in Python, an unexported name from `package foo` in Go)
- Asserting on call counts/order
- Test breaks when refactoring without behavior change
- Test name describes HOW not WHAT
- Verifying through external means instead of interface

A test verifies through the interface and never reads the store behind it: after `createUser`, it calls `getUser` and checks the result, and it runs no query against the database.

**Tautological tests**: Expected value restates the implementation, so the test passes by construction. An expected value is a known literal and is never computed the way the code computes it.

Table-driven tests (`pytest.mark.parametrize`, Go subtests) keep one logical assertion per test: each row passes or fails on its own, and each row holds literal expectations.
