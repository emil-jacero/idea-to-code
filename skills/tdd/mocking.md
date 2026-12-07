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

Pass external dependencies in rather than creating them internally:

```typescript
// Easy to mock
function processPayment(order, paymentClient) {
  return paymentClient.charge(order.total);
}

// Hard to mock
function processPayment(order) {
  const client = new StripeClient(process.env.STRIPE_KEY);
  return client.charge(order.total);
}
```

```python
# Easy to mock
def process_payment(order: Order, payments: PaymentClient) -> Charge:
    return payments.charge(order.total)

# Hard to mock
def process_payment(order: Order) -> Charge:
    client = StripeClient(os.environ["STRIPE_KEY"])
    return client.charge(order.total)
```

In Go, the consumer declares the interface, with only the methods it needs:

```go
// Easy to mock
type Charger interface {
    Charge(ctx context.Context, amount int64) (Charge, error)
}

func ProcessPayment(ctx context.Context, o Order, c Charger) (Charge, error) {
    return c.Charge(ctx, o.Total)
}

// Hard to mock
func ProcessPayment(ctx context.Context, o Order) (Charge, error) {
    c := stripe.NewClient(os.Getenv("STRIPE_KEY"))
    return c.Charge(ctx, o.Total)
}
```

A hand-written fake is often clearer than a mock library:

```python
class FakePayments:
    def __init__(self):
        self.charged: list[int] = []

    def charge(self, amount: int) -> Charge:
        self.charged.append(amount)
        return Charge(id="ch_1", amount=amount)

def test_charges_order_total():
    payments = FakePayments()
    process_payment(Order(total=4200), payments)
    assert payments.charged == [4200]
```

```go
type fakeCharger struct{ charged []int64 }

func (f *fakeCharger) Charge(_ context.Context, amt int64) (Charge, error) {
    f.charged = append(f.charged, amt)
    return Charge{ID: "ch_1", Amount: amt}, nil
}
```

**2. Prefer SDK-style interfaces over generic fetchers**

Create specific functions for each external operation instead of one generic function with conditional logic:

```typescript
// GOOD: Each function is independently mockable
const api = {
  getUser: (id) => fetch(`/users/${id}`),
  getOrders: (userId) => fetch(`/users/${userId}/orders`),
  createOrder: (data) => fetch('/orders', { method: 'POST', body: data }),
};

// BAD: Mocking requires conditional logic inside the mock
const api = {
  fetch: (endpoint, options) => fetch(endpoint, options),
};
```

```python
# GOOD: One method per operation
class UserAPI(Protocol):
    def get_user(self, user_id: str) -> User: ...
    def get_orders(self, user_id: str) -> list[Order]: ...

# BAD: The fake has to parse paths
class API(Protocol):
    def request(self, method: str, path: str, body: dict | None = None) -> dict: ...
# fake: if path.endswith("/orders"): ... elif path.startswith("/users/"): ...
```

```go
// GOOD
type Users interface {
    GetUser(ctx context.Context, id string) (User, error)
    ListOrders(ctx context.Context, userID string) ([]Order, error)
}

// BAD: The fake switches on req.URL.Path and builds *http.Response bodies by hand
type Doer interface {
    Do(req *http.Request) (*http.Response, error)
}
```

The SDK approach means:
- Each mock returns one specific shape
- No conditional logic in test setup
- Easier to see which endpoints a test exercises
- Type safety per endpoint

Test the real adapter behind the SDK interface once, in its own tests (in Go, against `httptest.NewServer`). Every other test uses a fake.

**3. Inject time and randomness**

Pass a clock and a random source in. Tests then give fixed values:

```python
class Sessions:
    def __init__(self, clock: Callable[[], datetime], rng: random.Random):
        self._clock = clock
        self._rng = rng

    def is_expired(self, s: Session) -> bool:
        return self._clock() > s.expires_at

    def new_token(self) -> str:
        return f"{self._rng.getrandbits(64):016x}"

# test
fixed = datetime(2026, 1, 1, tzinfo=UTC)
sessions = Sessions(clock=lambda: fixed, rng=random.Random(42))
```

```go
type Sessions struct {
    now func() time.Time
    rng *rand.Rand // math/rand/v2
}

func (s *Sessions) Expired(sess Session) bool {
    return s.now().After(sess.ExpiresAt)
}

// test
s := &Sessions{
    now: func() time.Time { return time.Date(2026, 1, 1, 0, 0, 0, 0, time.UTC) },
    rng: rand.New(rand.NewPCG(1, 2)),
}
```

**4. Prefer a real or in-memory file system to a mock**

In Go, accept `fs.FS` and test with `fstest.MapFS`:

```go
func LoadConfig(fsys fs.FS, name string) (Config, error) {
    data, err := fs.ReadFile(fsys, name)
    if err != nil {
        return Config{}, err
    }
    return parse(data)
}

// test
fsys := fstest.MapFS{"app.yaml": {Data: []byte("port: 8080\n")}}
cfg, err := LoadConfig(fsys, "app.yaml")
```

In Python, accept a `Path` and use pytest's `tmp_path`. Nothing is mocked:

```python
def load_config(path: Path) -> Config:
    return parse(path.read_text())

def test_load_config(tmp_path):
    cfg_file = tmp_path / "app.yaml"
    cfg_file.write_text("port: 8080\n")
    assert load_config(cfg_file).port == 8080
```

## Don't Mock Your Own Code

Patching your own module couples the test to internal structure:

```python
# BAD: Breaks when calculate_tax is renamed or inlined, with no behavior change
@patch("shop.orders.calculate_tax", return_value=100)
def test_order_total(mock_tax):
    assert order_total(Order(subtotal=1000)) == 1100

# GOOD: Runs the real tax code and checks the result
def test_order_total_includes_25_percent_vat():
    assert order_total(Order(subtotal=1000, country="SE")) == 1250
```

In Go, the same smell is an interface (for example `TaxCalculator`) that exists only so a test can replace it. Call the real function.
