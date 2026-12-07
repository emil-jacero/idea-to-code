# Good and Bad Tests

## Good Tests

**Integration-style**: Test through real interfaces, not mocks of internal parts.

```typescript
// GOOD: Tests observable behavior
test("user can checkout with valid cart", async () => {
  const cart = createCart();
  cart.add(product);
  const result = await checkout(cart, paymentMethod);
  expect(result.status).toBe("confirmed");
});
```

```python
# GOOD: Tests observable behavior
def test_user_can_checkout_with_valid_cart():
    cart = Cart()
    cart.add(product)
    result = checkout(cart, payment_method)
    assert result.status == "confirmed"
```

```go
// GOOD: Tests observable behavior
func TestCheckout_ValidCartIsConfirmed(t *testing.T) {
    cart := shop.NewCart()
    cart.Add(product)

    got, err := shop.Checkout(t.Context(), cart, paymentMethod)
    if err != nil {
        t.Fatalf("Checkout: %v", err)
    }
    if got.Status != shop.StatusConfirmed {
        t.Errorf("status = %q, want %q", got.Status, shop.StatusConfirmed)
    }
}
```

In Go, put the test in an external test package (`package shop_test`). The compiler then allows only the public API.

Characteristics:

- Tests behavior users/callers care about
- Uses public API only
- Survives internal refactors
- Describes WHAT, not HOW
- One logical assertion per test

## Bad Tests

**Implementation-detail tests**: Coupled to internal structure.

```typescript
// BAD: Tests implementation details
test("checkout calls paymentService.process", async () => {
  const mockPayment = jest.mock(paymentService);
  await checkout(cart, payment);
  expect(mockPayment.process).toHaveBeenCalledWith(cart.total);
});
```

```python
# BAD: Asserts on an internal call, not on the outcome
@patch("shop.checkout.payment_service")
def test_checkout_calls_payment_process(mock_payment):
    checkout(cart, payment)
    mock_payment.process.assert_called_once_with(cart.total)

# BAD: Tests a private method
def test_apply_discount_rounds_down():
    assert Cart()._apply_discount(999, 0.1) == 899
```

```go
// BAD: Spies on an internal collaborator, asserts on call count and arguments
type spyPayments struct{ calls []int64 }

func (s *spyPayments) Process(_ context.Context, amt int64) error {
    s.calls = append(s.calls, amt)
    return nil
}

func TestCheckout_CallsProcess(t *testing.T) {
    spy := &spyPayments{}
    shop.Checkout(t.Context(), cart, spy)
    if len(spy.calls) != 1 || spy.calls[0] != cart.Total() {
        t.Errorf("calls = %v", spy.calls)
    }
}

// BAD: In-package test (package shop) that calls an unexported helper
func TestApplyDiscount(t *testing.T) {
    if got := applyDiscount(999, 0.1); got != 899 {
        t.Errorf("applyDiscount = %d, want 899", got)
    }
}
```

Red flags:

- Mocking internal collaborators
- Testing private methods (a `_name` in Python, an unexported name from `package foo` in Go)
- Asserting on call counts/order
- Test breaks when refactoring without behavior change
- Test name describes HOW not WHAT
- Verifying through external means instead of interface

```typescript
// BAD: Bypasses interface to verify
test("createUser saves to database", async () => {
  await createUser({ name: "Alice" });
  const row = await db.query("SELECT * FROM users WHERE name = ?", ["Alice"]);
  expect(row).toBeDefined();
});

// GOOD: Verifies through interface
test("createUser makes user retrievable", async () => {
  const user = await createUser({ name: "Alice" });
  const retrieved = await getUser(user.id);
  expect(retrieved.name).toBe("Alice");
});
```

```python
# BAD: Bypasses interface to verify
def test_create_user_saves_to_database(db):
    create_user(name="Alice")
    row = db.execute("SELECT * FROM users WHERE name = ?", ("Alice",)).fetchone()
    assert row is not None

# GOOD: Verifies through interface
def test_created_user_is_retrievable(users):
    user = users.create(name="Alice")
    assert users.get(user.id).name == "Alice"
```

```go
// BAD: Bypasses interface to verify
func TestCreateUser_SavesRow(t *testing.T) {
    store.CreateUser(t.Context(), "Alice")
    var n int
    db.QueryRow(`SELECT count(*) FROM users WHERE name = $1`, "Alice").Scan(&n)
    if n != 1 {
        t.Errorf("rows = %d, want 1", n)
    }
}

// GOOD: Verifies through interface
func TestCreateUser_IsRetrievable(t *testing.T) {
    u, err := store.CreateUser(t.Context(), "Alice")
    if err != nil {
        t.Fatal(err)
    }
    got, err := store.GetUser(t.Context(), u.ID)
    if err != nil {
        t.Fatal(err)
    }
    if got.Name != "Alice" {
        t.Errorf("name = %q, want %q", got.Name, "Alice")
    }
}
```

**Tautological tests**: Expected value restates the implementation, so the test passes by construction.

```typescript
// BAD: Expected value is recomputed the way the code computes it
test("calculateTotal sums line items", () => {
  const items = [{ price: 10 }, { price: 5 }];
  const expected = items.reduce((sum, i) => sum + i.price, 0);
  expect(calculateTotal(items)).toBe(expected);
});

// GOOD: Expected value is an independent, known literal
test("calculateTotal sums line items", () => {
  expect(calculateTotal([{ price: 10 }, { price: 5 }])).toBe(15);
});
```

```python
# BAD: Expected value is recomputed the way the code computes it
def test_calculate_total_sums_line_items():
    items = [Item(price=10), Item(price=5)]
    expected = sum(i.price for i in items)
    assert calculate_total(items) == expected

# GOOD: Literal expectations, one case per row
@pytest.mark.parametrize("prices, want", [
    ([], 0),
    ([10], 10),
    ([10, 5], 15),
])
def test_calculate_total(prices, want):
    assert calculate_total([Item(price=p) for p in prices]) == want
```

```go
// BAD: The table computes "want" with the same logic as the code
{name: "two items", items: items, want: sumPrices(items)},

// GOOD: Literal expectations, one subtest per row
func TestCalculateTotal(t *testing.T) {
    tests := []struct {
        name   string
        prices []int64
        want   int64
    }{
        {"empty", nil, 0},
        {"one item", []int64{10}, 10},
        {"two items", []int64{10, 5}, 15},
    }
    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            if got := shop.CalculateTotal(itemsOf(tt.prices)); got != tt.want {
                t.Errorf("CalculateTotal = %d, want %d", got, tt.want)
            }
        })
    }
}
```

Table-driven tests (`pytest.mark.parametrize`, Go subtests) keep one logical assertion per test: each row passes or fails on its own.
