# Rust Memory Safety Guide

## 🔒 Key Principle: No Memory Leaks by Default

**Rust prevents memory issues at compile time** through:
1. **Ownership System**
2. **Borrow Checker**
3. **Lifetimes**

You don't need manual memory management like in C/C++!

---

## 🎯 Ownership Rules (Enforced at Compile Time)

### Rule 1: Each Value Has One Owner
```rust
fn main() {
    let s = String::from("hello"); // s owns the string
    // When s goes out of scope, memory is automatically freed
} // s is dropped here, memory cleaned up
```

### Rule 2: When Owner Goes Out of Scope, Memory is Freed
```rust
fn process_data() {
    let data = vec![1, 2, 3]; // data owns the vector
    println!("{:?}", data);
} // data goes out of scope → memory automatically freed
```

### Rule 3: Only One Owner at a Time
```rust
let s1 = String::from("hello");
let s2 = s1; // Ownership moved to s2

// println!("{}", s1); // ❌ COMPILE ERROR! s1 no longer owns the data
println!("{}", s2); // ✅ OK
```

**Compile Error Prevents Use-After-Free:**
```
error[E0382]: borrow of moved value: `s1`
  --> src/main.rs:4:20
   |
2  |     let s1 = String::from("hello");
   |         -- move occurs because `s1` has type `String`
3  |     let s2 = s1;
   |              -- value moved here
4  |     println!("{}", s1);
   |                    ^^ value borrowed here after move
```

---

## 📝 Borrowing (Prevents Double-Free)

### Immutable Borrow
```rust
fn print_length(s: &String) { // Borrows, doesn't own
    println!("Length: {}", s.len());
} // Nothing to free, we only borrowed

fn main() {
    let s = String::from("hello");
    print_length(&s); // Borrow s
    println!("{}", s); // ✅ Still valid, we only borrowed
}
```

### Mutable Borrow (Prevents Data Races)
```rust
fn main() {
    let mut s = String::from("hello");

    let r1 = &s;     // ✅ OK - immutable borrow
    let r2 = &s;     // ✅ OK - multiple immutable borrows allowed
    println!("{}, {}", r1, r2);

    let r3 = &mut s; // ✅ OK - mutable borrow (after r1, r2 done)
    r3.push_str(" world");

    // let r4 = &s;  // ❌ COMPILE ERROR! Can't borrow while mutable borrow exists
}
```

**Compile Error Prevents Data Races:**
```rust
let mut s = String::from("hello");
let r1 = &mut s;
let r2 = &mut s; // ❌ ERROR: cannot borrow `s` as mutable more than once
```

---

## 🔄 In Our Doc-Agent CLI

### Example 1: No Memory Leaks in Interactive Loop
```rust
// src/cli/mod.rs
async fn interactive_loop(&self) -> Result<()> {
    let mut rl = DefaultEditor::new()?; // rl owns the editor

    loop {
        let readline = rl.readline("> "); // Temporary borrow

        match readline {
            Ok(line) => {
                // line owns the string
                self.process_message(&line).await?; // Borrow line
                // line is dropped here
            }
            Err(_) => break,
        }
    }

    Ok(())
} // rl is dropped here, all memory cleaned up automatically
```

**What happens:**
1. `rl` (editor) is created
2. Each iteration creates `line` (owned string)
3. `line` is borrowed by `process_message`
4. `line` is dropped at end of iteration → memory freed
5. Loop continues...
6. When loop exits, `rl` is dropped → all memory freed

**No memory leaks!** ✅

### Example 2: Arc (Reference Counting) - Still Safe!
```rust
// src/cli/mod.rs
let ctrl_c_count = Arc::new(AtomicU8::new(0));
let ctrl_c_count_clone = ctrl_c_count.clone(); // Increment ref count

tokio::spawn(async move {
    // Uses ctrl_c_count_clone
}); // When task ends, clone is dropped, ref count decrements

// When main drops ctrl_c_count, ref count decrements
// When ref count reaches 0, memory is freed
```

**Arc is safe because:**
- Reference counted
- When last reference is dropped → memory freed
- No manual `free()` needed

---

## ⚠️ The Only Ways to "Leak" Memory in Rust

### 1. Intentional Leaking (Rare)
```rust
let s = String::from("hello");
std::mem::forget(s); // Intentionally leak memory (almost never needed)
```

### 2. Reference Cycles with Rc/Arc
```rust
use std::rc::Rc;
use std::cell::RefCell;

// Creating a cycle
let a = Rc::new(RefCell::new(vec![]));
let b = Rc::new(RefCell::new(vec![a.clone()]));
a.borrow_mut().push(b.clone()); // Cycle! a → b → a

// This won't be freed automatically
// Solution: Use Weak references to break cycles
```

**In our CLI:** We don't have cycles, so this isn't an issue! ✅

### 3. Never Dropping (Infinite Loops)
```rust
loop {
    let data = vec![1, 2, 3];
    std::mem::forget(data); // Leak on every iteration
}
```

**In our CLI:** We drop properly on each iteration! ✅

---

## 🧪 Common Patterns in Our Code

### Pattern 1: Temporary Ownership
```rust
async fn process_message(&self, message: &str) -> Result<()> {
    let formatted = format!("You: {}", message); // formatted owns the string
    println!("{}", formatted);
    // formatted is dropped here → memory freed
    Ok(())
}
```

### Pattern 2: Moving Ownership
```rust
tokio::spawn(async move {
    // Takes ownership of variables from outer scope
    // When task completes, owned data is dropped
});
```

### Pattern 3: Borrowing in Function
```rust
fn print_message(msg: &str) { // Borrows msg
    println!("{}", msg);
} // Nothing to free, we only borrowed
```

---

## 🔍 Compile-Time Checks

### The Borrow Checker Prevents:

1. **Use-After-Free**
```rust
let s = String::from("hello");
let r = &s;
drop(s); // ❌ COMPILE ERROR
println!("{}", r); // Would be use-after-free
```

2. **Double-Free**
```rust
let s = String::from("hello");
drop(s);
drop(s); // ❌ COMPILE ERROR - already dropped
```

3. **Dangling Pointers**
```rust
fn dangle() -> &String { // ❌ COMPILE ERROR
    let s = String::from("hello");
    &s // s will be dropped, but we're returning a reference
} // ERROR: `s` does not live long enough
```

4. **Data Races**
```rust
let mut data = vec![1, 2, 3];
let r1 = &data;
let r2 = &mut data; // ❌ COMPILE ERROR - can't have mutable while immutable exists
```

---

## ✅ Best Practices in Our CLI

### 1. Let Rust Handle Memory
```rust
// ✅ GOOD - Automatic cleanup
async fn load_data() -> Result<String> {
    let content = tokio::fs::read_to_string("file.txt").await?;
    Ok(content) // content moved to caller, eventually dropped
}

// ❌ BAD - Manual memory management (not needed in Rust)
// No malloc/free in Rust!
```

### 2. Use References When Possible
```rust
// ✅ GOOD - Borrow instead of clone
fn process(data: &str) {
    println!("{}", data);
}

// ❌ LESS EFFICIENT - Clone unnecessarily
fn process(data: String) { // Takes ownership, forces clone at call site
    println!("{}", data);
}
```

### 3. Clone Only When Needed
```rust
// ✅ GOOD - Clone only when you need ownership
let ctrl_c_count_clone = ctrl_c_count.clone(); // Needed for async task

// ❌ BAD - Unnecessary clone
let unnecessary = some_string.clone(); // If you could just borrow
```

---

## 🚨 How to Spot Memory Issues

### Compiler Will Tell You!

**Example 1: Ownership Error**
```rust
let s = String::from("hello");
let s2 = s;
println!("{}", s); // ❌ ERROR: value borrowed here after move
```

**Example 2: Lifetime Error**
```rust
fn get_ref() -> &str { // ❌ ERROR: missing lifetime specifier
    let s = String::from("hello");
    &s
}
```

**Example 3: Borrow Error**
```rust
let mut v = vec![1, 2, 3];
let r = &v;
v.push(4); // ❌ ERROR: cannot borrow `v` as mutable
println!("{:?}", r);
```

### Runtime Tools (If Needed)

```bash
# Valgrind-like tool for Rust
cargo install cargo-valgrind
cargo valgrind run

# Memory profiler
cargo install cargo-instruments
cargo instruments --template Allocations
```

**But in practice:** If it compiles, memory is safe! 🎉

---

## 📊 Memory Safety Guarantee

| Language | Memory Safety | When Checked |
|----------|---------------|--------------|
| C/C++ | ❌ Manual | Runtime (seg faults, leaks) |
| Java/Python | ✅ GC | Runtime (GC pauses) |
| **Rust** | ✅ **Zero-cost** | **Compile time** |

**Rust's Motto:** "If it compiles, it's memory safe!"

---

## 🎯 Summary for Our Doc-Agent CLI

### What We Do Right ✅

1. **No manual memory management** - Rust handles it
2. **Borrowing in loops** - No accumulation
3. **Arc for shared state** - Safe reference counting
4. **Proper scoping** - Variables dropped when done

### What Rust Prevents 🛡️

1. **Memory leaks** - Automatic cleanup
2. **Use-after-free** - Borrow checker
3. **Double-free** - Ownership system
4. **Data races** - Mutable XOR shared

### When to Worry 🤔

**Almost never!** But watch for:
- Reference cycles (we don't have any)
- Intentional `std::mem::forget` (we don't use it)
- Never-ending loops that allocate (we clean up each iteration)

### The Bottom Line 🎉

**In our CLI, memory safety is guaranteed by the compiler.**

If it compiles → it's safe!

No memory leaks, no dangling pointers, no data races!

---

## 🔗 Further Reading

- [The Rust Book - Ownership](https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html)
- [Rust by Example - Lifetimes](https://doc.rust-lang.org/rust-by-example/scope/lifetime.html)
- [Rustonomicon - Advanced Rust](https://doc.rust-lang.org/nomicon/)
