# When to Mock

Mock at **system boundaries** only:

- External APIs (payment, email, etc.)
- Databases (sometimes - prefer test DB)
- Time/randomness
- File system (sometimes)

Don't mock:

- Your own classes/modules
- Internal collaborators
- Anything you control

## Designing for Mockability

At system boundaries, design interfaces that are easy to mock:

**1. Use dependency injection**

Pass external dependencies in rather than creating them internally. A function that builds its own client inside its body is hard to mock; a function that takes the client as a parameter is easy to mock.

In Go, the consumer declares the interface, with only the methods it needs.

A hand-written fake is often clearer than a mock library: a small class or struct with the same method that records its arguments in a list, which the test then asserts on.

**2. Prefer SDK-style interfaces over generic fetchers**

Create specific functions for each external operation instead of one generic function with conditional logic. One method for each operation, such as `get_user` and `get_orders`, is independently mockable; one generic `request(method, path)` makes the fake parse paths and switch on them.

The SDK approach means:
- Each mock returns one specific shape
- No conditional logic in test setup
- Easier to see which endpoints a test exercises
- Type safety per endpoint

Test the real adapter behind the SDK interface once, in its own tests (in Go, against `httptest.NewServer`). Every other test uses a fake.

**3. Inject time and randomness**

Pass a clock and a random source in. Tests then give fixed values: a clock that returns a fixed time and a random source with a fixed seed (in Go, `rand.New(rand.NewPCG(1, 2))` from `math/rand/v2`).

**4. Prefer a real or in-memory file system to a mock**

In Go, accept `fs.FS` and test with `fstest.MapFS`.

In Python, accept a `Path` and use pytest's `tmp_path`. Nothing is mocked.

## Don't Mock Your Own Code

Patching your own module couples the test to internal structure: the test breaks when the patched function is renamed or inlined, with no change of behavior. Run the real code and check the result.

In Go, the same smell is an interface (for example `TaxCalculator`) that exists only so a test can replace it. Call the real function.
