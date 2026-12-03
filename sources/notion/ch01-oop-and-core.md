54 questions. Source: <code>oop-and-core.md</code>. Heading numbers are the repo's question IDs; since the Nov 2026 update questions are asked in file order (1.1–1.5 were asked before the update). Since 2026-11-23 every entry uses the short style: Level, Wrong, Missing, Repo answer, Senior extra, at most 2 follow-ups. Since 2026-11-24 Level is a score: 0–2 not there yet, 3–4 Junior, 5–6 Junior+, 7 Middle, 8 Middle+, 9–10 Senior.

---

## 1.1 equals() and hashCode()

<b>Question:</b> What is the contract between <code>equals()</code> and <code>hashCode()</code>? What goes wrong if you override <code>equals()</code> but forget to override <code>hashCode()</code>?

### Lap 1 — <date start="2026-11-17" />

<b>My answer:</b>

> Equals and hash code plays huge role when we work with hash-based collections like hash map or hash set. There is a contract between them. If two objects are equal, they must have the same hash code. If two object has same hash code, it doesn't mean they are equal. So this is a contract. We always need to obey this contract when we try to overwrite them, and it's usually recommended to overwrite. If you need to overwrite one, you need to overwrite the other one. If we don't overwrite, if contract is broken, imagine like when we try to put item into hash map, it gets put to certain like bucket, but when we try to get it calculates its hash code, and when it needs to calculate hash code, it cannot get it returns null.

<b>Level:</b> 5/10 (Junior+). Both main rules are right, but what breaks was too vague.

<b>Wrong:</b> none.

<b>Missing:</b>

- What breaks, step by step: equal objects get different hash codes → different buckets → <code>get()</code> returns null, <code>HashSet</code> keeps duplicates.
- The other rules: <code>hashCode()</code> stays the same while the object doesn't change; the <code>equals()</code> contract (reflexive, symmetric, transitive, consistent, <code>x.equals(null)</code> is false).
- The defaults in <code>Object</code>: <code>equals()</code> is <code>==</code>, <code>hashCode()</code> is based on identity.
- Wording: <b>override</b>, not "overwrite".

<b>Repo answer:</b>

- Rules: equal objects must have equal hash codes; equal hash codes don't mean equal objects (a collision); <code>hashCode()</code> returns the same value while the fields used by <code>equals()</code> don't change; the hash must not use differences that <code>equals()</code> ignores (<code>return 1</code> is legal, just slow).
- <code>equals()</code> contract: reflexive, symmetric, transitive, consistent, <code>x.equals(null)</code> is false. In <code>Object</code>, <code>equals()</code> compares references and <code>hashCode()</code> is tied to identity.
- Override only <code>equals()</code> → two equal objects can get different hash codes, so a hash collection can't find or replace the object: logic bugs and memory leaks.
- Common follow-up: change a field of an object that is already in a <code>HashSet</code>/<code>HashMap</code>, and it stays in the old bucket, so <code>contains()</code>/<code>get()</code> stop finding it. Key state must stay stable.

<b>Senior extra:</b>

- <code>HashMap.get()</code> order: hash the key → pick the bucket → for each entry: same hash? → same reference (<code>==</code>)? → <code>equals()</code>? → otherwise null.
- Real-world traps: <code>equals()</code>/<code>hashCode()</code> on a JPA entity with a DB-generated <code>@Id</code>, and Lombok <code>@Data</code> on entities.

<b>Reviews:</b>

- <date start="2026-11-18" /> <code>HashMap.get()</code> step by step: found the hash check with a hint; the reference <code>==</code> check was explained. Say the full order yourself on lap 2.

---

## 1.2 Core principles of OOP

<b>Question:</b> What are the core principles of OOP? Explain each one in your own words and give a Java example.

### Lap 1 — <date start="2026-11-17" />

<b>My answer:</b>

> So there are four main principles of object-oriented programming. And this first principle is inheritance. Inheritance is worked through parent and child model. One class can act as parent, other class can act as child. So child class can extend its parent's class and get all the public protected field and methods shape, parent class, and rectangle, triangle, child classes. So this is inheritance. Other is polymorphism. Polymorphism is many shapes of our object. It can be defined with methods. With methods we can have two examples: method overriding, method overloading. Method overriding happens with interface implementation or class extension. We can override one method and give our specific implementation of the method. And method overloading happens in the same class of two or more methods. We can have same name and return type. So this method overloading. Then with class, I don't remember. So there is another one is encapsulation. Encapsulation is worked with like hiding the axis of the fields and doing only definition of the fields, like marking fields like private static. It can only be accessed through class, not its reference. And we can have public getters and setters, but we need to be careful with working with collections, because collections go through its reference, and with reference we can change the collections items. Then we have abstraction. With abstraction, main idea is using abstract classes and interfaces.

<b>Level:</b> 4/10 (Junior). All four named and one good point (a getter that returns a collection leaks it), but two factual mistakes and a thin abstraction part.

<b>Wrong:</b>

- Overloading: same name, <b>different parameter list</b> (number, types or order of types). The return type doesn't count.
- Encapsulation: <code>private</code> hides a field. <code>static</code> has nothing to do with encapsulation; it means "belongs to the class".

<b>Missing:</b>

- Why we encapsulate: to protect the object's rules (invariants).
- Polymorphism: one reference type, many objects; the JVM picks the method from the real object at runtime. Names: compile-time (overloading) and runtime (overriding).
- Abstraction is the idea (show what matters, hide the details); abstract classes and interfaces are only the tools.
- A class extends one class but implements many interfaces. No code examples.

<b>Repo answer:</b>

- <b>Encapsulation:</b> state and behaviour behind a contract that protects the object's rules. <code>private</code> helps, but getters and setters alone are not encapsulation: a setter that allows a negative balance, or a getter that returns the inner mutable list, breaks it. <code>account.withdraw(amount)</code> checks the rules; <code>setBalance(...)</code> hands them to the caller.
- <b>Inheritance:</b> a class takes state and behaviour from a parent, for code reuse. One parent class, many interfaces.
- <b>Polymorphism:</b> treat objects of different types the same way through a common interface or base class. Compile-time = overloading; runtime = overriding (the JVM picks the implementation at runtime).
- <b>Abstraction:</b> keep the important features, ignore the details; done with abstract classes and interfaces (a contract with no fixed implementation).
- Repo follow-ups: prefer composition over inheritance (Effective Java item 18). Association = any link; aggregation = weak part-whole, the part lives on its own (Student and Department); composition = strong part-whole, the part dies with the whole (House and Room).

<b>Senior extra:</b>

- Abstraction vs encapsulation in one line: abstraction decides <i>what</i> to show, encapsulation protects <i>how</i> it is done.
- Getter for a list: <code>List.copyOf()</code> gives a copy; <code>Collections.unmodifiableList()</code> gives a read-only view that still shows later changes.

<b>Reviews:</b>

- <date start="2026-11-23" /> Overloading: correct (return type isn't part of the signature). Fixed.
- <date start="2026-11-23" /> <code>static balance</code>: first said yes; after the two-account example found that all accounts would share one balance. Fixed.

---

## 1.3 String pool and immutability

<b>Question:</b> What is the String pool, and why is <code>String</code> immutable in Java? What are the benefits of making it immutable?

### Lap 1 — <date start="2026-11-17" />

<b>My answer:</b>

> So, because in Java, many variables and many values can be described as string. So type string is used many places, many times. So there is a cost of using that, and because of that, string, every single new string might take new memory areas. So it's bad. It can fill up memory very fast. And because of that, for optimization of string memory usage, Java created string pool. String pool is used for storing the same reference objects of the memory as the single object. So they are not two separate objects. When we create string with literals with the same value, they are all the same reference. When we try to check them as equal, they are the same. But when we try to create string with new keyword as object, it doesn't go to string pool. So it's out of the string pool, but we can get our string objects out of string pool using intern method. So, but there is a cost of using string pool very much, because string pool itself can be very dangerous. Because it's stored on the heap. When we intentionally do memory dump or memory leak, we can get maybe our precious values like passwords or keys. So this what string pool is. And the next question was immutability. It's the reason string is immutable, because it's mostly used for passwords, and the problem is because it's object, it goes with reference, and they can change the password when we give them via methods. So this is the problem. So every single time we try to modify a string, it creates new string. So immutability works, and we don't have dynamic password problem.

<b>Level:</b> 5/10 (Junior+). The pool part is mostly right; "why immutable" misses the main reasons.

<b>Wrong:</b>

- The password risk is not about the heap (<code>char[]</code> is on the heap too). It is that a <code>String</code> can't be wiped, so the secret stays readable until GC.

<b>Missing:</b>

- The pool only works <i>because</i> String is immutable: many variables share one object.
- Thread safety and hash code caching.
- <code>intern()</code> returns the pooled copy (adds it if missing). Runtime strings (<code>s5 + "va"</code>, <code>substring()</code>) aren't pooled; compile-time constants (<code>"ja" + "va"</code>) are.
- <code>String</code> is <code>final</code>; the pool is on the heap since Java 7.

<b>Repo answer:</b>

- <code>String</code> is immutable and <code>final</code>. Its methods return a result and never change the original.
- Benefits: thread safety (no locks), stable values (paths, URLs, class names), cached hash code (a good <code>HashMap</code> key). For secrets you need to wipe, use <code>char[]</code>: a <code>String</code> can't be cleared on demand.
- Pool: a heap area that caches literals. A literal checks the pool and reuses the object or adds it. <code>new String("Hello")</code> makes a separate object (the literal itself is already pooled). <code>intern()</code> returns the pooled object.
- Pool in PermGen before Java 7, on the heap since Java 7; pooled strings are garbage-collected. Runtime strings are not pooled automatically.
- <code>"java" == "ja" + "va"</code> → true (compile-time constant); <code>"java" == s5 + "va"</code> → false; <code>"java" == (s5 + "va").intern()</code> → true.

<b>Senior extra:</b>

- Java 9 compact strings: <code>byte[]</code> + a coder, Latin-1 text uses 1 byte per char.
- G1 string deduplication shares the backing arrays of equal strings; it is not <code>intern()</code> (the String objects stay different).

<b>Reviews:</b>

- <date start="2026-11-18" /> <code>char[]</code> vs <code>String</code> for passwords: explained (wipe it right after use with <code>Arrays.fill(pwd, '\0')</code>). Say it yourself on lap 2.

---

## 1.4 Exception hierarchy: checked and unchecked

<b>Question:</b> Describe the exception hierarchy in Java. What is the difference between checked and unchecked exceptions, and where does <code>Error</code> fit in?

### Lap 1 — <date start="2026-11-17" />

<b>My answer:</b>

> So on top of hierarchy, there is row. Then there is there is error and exception. An exception exception has another row, like runtime exception and not runtime exception, you know. Okay. So all checked exceptions are compile time exceptions. When our Java code compiles, it's checked when loading the class. So runtime exceptions are under runtime exception. When we want to create runtime exception, we just extend from runtime exception. When we need checked exception, we can extend from exception. Error fits. The meaning of error is like it's not on our control. Like it doesn't connect to coding. Like maybe out of maybe server is down. Maybe there is no connection. Maybe there is like global problems. All the global problems are under error.

("row" = <code>Throwable</code>, a voice-typing slip.)

<b>Level:</b> 4/10 (Junior). The tree shape is right, but two factual mistakes on key points.

<b>Wrong:</b>

- Checked exceptions are checked by the <b>compiler</b>, not at class loading. All exceptions are thrown at runtime; "checked" means you must catch or declare.
- "Server down / no connection" is a normal exception (<code>ConnectException</code>, an <code>IOException</code>). <code>Error</code> is a serious JVM problem: <code>OutOfMemoryError</code>, <code>StackOverflowError</code>, <code>NoClassDefFoundError</code>.

<b>Missing:</b>

- The catch-or-declare rule, said out loud.
- <code>Error</code> is unchecked too.
- Examples, and when to use which (checked = the caller can recover; unchecked = a bug or broken contract).
- Wording: <b>checked exception</b>, not "compile time exception".

<b>Repo answer:</b>

- <code>Throwable</code> → <code>Error</code> and <code>Exception</code>. <code>Error</code>: serious problems you usually can't recover from (<code>OutOfMemoryError</code>, <code>StackOverflowError</code>, class linking errors). Business code doesn't catch them; a narrow handler at the edge may log, but must not treat the service as healthy.
- Checked: everything not under <code>RuntimeException</code> or <code>Error</code> (usually <code>Exception</code> subclasses like <code>IOException</code>, <code>SQLException</code>). The compiler forces <code>try-catch</code> or <code>throws</code>.
- Unchecked: <code>RuntimeException</code> and <code>Error</code> subclasses; no forced handling; usually bugs (<code>NullPointerException</code>, <code>IllegalArgumentException</code>, <code>IndexOutOfBoundsException</code>).
- Repo follow-ups: checked for expected, recoverable cases (file missing), unchecked for bugs; Spring wraps checked into unchecked <code>DataAccessException</code>. <code>throw</code> throws, <code>throws</code> declares. Multi-catch can't join a parent and its child. <code>return</code> in <code>finally</code> overwrites the result and swallows the exception.

<b>Senior extra:</b>

- <code>ClassNotFoundException</code> (checked, from <code>Class.forName()</code>) vs <code>NoClassDefFoundError</code> (an <code>Error</code>: the class was there at compile time but is missing at runtime).
- On <code>OutOfMemoryError</code>, let the process die and restart: <code>-XX:+ExitOnOutOfMemoryError</code>, <code>-XX:+HeapDumpOnOutOfMemoryError</code>.
- Spring maps vendor codes (PostgreSQL <code>23505</code> → <code>DuplicateKeyException</code>) into Transient/NonTransient types. <code>@Transactional</code> rolls back only on unchecked exceptions by default.

<b>Reviews:</b>

- <date start="2026-11-18" /> <code>throw</code> vs <code>throws</code>, and the override rule (same, narrower, none or unchecked; never wider): correct.
- <date start="2026-11-18" /> Why Spring wraps <code>SQLException</code>: you got exception translation via <code>@Repository</code>; vendor codes and the Transient/NonTransient split were explained.
- <date start="2026-11-18" /> <code>return</code> in <code>try</code> vs <code>finally</code>: first guess wrong; after a hint: <code>finally</code> always runs, and its <code>return</code> wins and swallows exceptions.
- <date start="2026-11-23" /> <code>Files.readString()</code> without <code>throws</code>: correct (the compiler checks it; catch or declare). Fixed.
- <date start="2026-11-23" /> "Connection refused" is an exception; named OOM and StackOverflow; mixed up "class not found" (see Senior extra). Fixed.

---

## 1.5 Pass by value or by reference

<b>Question:</b> Is Java pass-by-value or pass-by-reference? Explain what actually happens when you pass a primitive and when you pass an object to a method.

### Lap 1 — <date start="2026-11-17" />

<b>My answer:</b>

> Java is passed by value, and when we give primitives, it simply copies the value and it puts type and gives to method. And when we use object types, it goes through reference. It's the actual reference to our object. Our sending method can modify our object because it has a reference.

<b>Level:</b> 4/10 (Junior). The headline is right, but the object part contradicts it.

<b>Wrong:</b>

- "It goes through reference, it's the actual reference" sounds like pass-by-reference. Java passes a <b>copy of the reference</b>.

<b>Missing:</b>

- The two results: changing the object is visible; pointing the parameter at a new object is not.
- Proof: a <code>swap(a, b)</code> method can't work in Java.
- No code example.

<b>Repo answer:</b>

- Java passes everything <b>by value</b>. There is no pass-by-reference like in C++.
- Primitives: a copy of the value; changes inside the method don't touch the original.
- Objects: a copy of the reference, pointing to the same object. Changing the object's state (a setter) is visible to the caller; assigning a new object to the parameter is not.
- Example <code>modify(int primitive, StringBuilder reference)</code>: <code>primitive = 100</code> has no effect; <code>reference.append(...)</code> is visible; <code>reference = new StringBuilder(...)</code> has no effect.

<b>Senior extra:</b>

- Interview line: "Java is always pass-by-value. For objects, the value that gets copied is the reference."
- <code>Integer i; i++</code> inside a method isn't visible either: unboxing and boxing put a new object into the local copy.

<b>Reviews:</b>

- <date start="2026-11-23" /> <code>modify(n, s)</code>: output right (<code>1 / hi x</code>); had the idea "it's a copy" and learned the interview line. Fixed.

---

## 1.6 Abstract classes and interfaces: key differences

<b>Question:</b> What are the key differences between an abstract class and an interface? When would you choose one over the other?

### Lap 1 — <date start="2026-11-18" />

<b>My answer:</b>

> So both define abstraction. Actually, interface is by default abstract, but you don't have to use keyword abstract. The first big difference is interface is interface, and abstract is a regular class, and we both use them for abstraction, but main difference is we use abstract classes when we want to, when we have like fields, or it's like normal fields, you know, fields in public static void in string, and in string in interface default modifier access modifier is default, and in abstract it's public, and we can have static. All the methods are by default abstract methods, but we can have regular methods when we define them as private or static or final, because they cannot be extend. When class extends, it cannot be overwritten, and of course it cannot be overwritten when we implement the interface. So when we used the one over the other? So it's a good question. So when we want to have like fields, you know, like it can be used when we use extension. Like you can use that for abstract classes.

<b>Level:</b> 3/10 (Junior). One right idea (need fields → abstract class), but modifiers mixed up and the biggest differences missing.

<b>Wrong:</b>

- Interface fields are always <code>public static final</code> (constants, no instance state). Interface methods are <code>public</code> by default.
- Interface methods can't be <code>final</code>. Methods with a body are <code>default</code>, <code>static</code> (Java 8) and <code>private</code> (Java 9).

<b>Missing:</b>

- A class extends one class but implements many interfaces.
- An abstract class has constructors and instance fields; an interface has neither.
- When to choose: interface = a contract shared by unrelated classes (<code>Comparable</code>, <code>AutoCloseable</code>); abstract class = shared code and state in one family (template method, <code>AbstractList</code>).
- Wording: <b>override</b>, not "overwrite".

<b>Repo answer:</b>

- Interface: a contract (what a class must do). A class can implement many. Methods are <code>public abstract</code> by default; <code>default</code> and <code>static</code> since Java 8, <code>private</code> since Java 9. Fields are always <code>public static final</code>, no instance fields (a final reference can still point to a mutable object). No constructors.
- Abstract class: a base class (what an object is). Only one direct superclass. Any methods with any modifiers, instance fields (state), constructors.
- Diamond: two interfaces with the same default method → the compiler makes you override it; pick one with <code>A.super.hello()</code>.
- When to choose: interface for a behaviour contract between unrelated classes; abstract class for shared code and state in one hierarchy.

<b>Senior extra:</b>

- An interface with one abstract method is a functional interface and works with lambdas; an abstract class doesn't.
- An abstract class's constructor runs through <code>super(...)</code> from the subclass constructor.

<b>Reviews:</b>

- <date start="2026-11-23" /> Interface fields: first said <code>private static final</code>, fixed to <code>public static final</code> after a hint. Why <code>private int count</code> and <code>final void reset()</code> don't compile had to be explained.

<b>Follow-ups:</b>

- [ ] Re-check: what modifiers does an interface field get, and why doesn't <code>private int count = 0;</code> compile in an interface?
- [ ] Re-check: why can't an interface method be <code>final</code>? What do you use for a helper nobody should override?

---

## 1.31 Default and static interface methods, and the diamond problem

<b>Question:</b> Java 8 added <code>default</code> and <code>static</code> methods to interfaces. Why were they added, and how is a <code>default</code> method different from a <code>static</code> one? A class implements two interfaces that both have <code>default void hello()</code>. What happens, and how do you fix it?

### Lap 1 — <date start="2026-11-18" />

<b>My answer:</b>

> As far as I know, default using default access modifier in interfaces added recently. So, as far as I guess, static methods like work as normal static modifiers. They can be accessed through interface itself, not its reference. And default ones are always stayed in the interface, so they can be used as helper methods inside interface. And the other question was, when we get two default methods from two interfaces, of course this is a problem, and the reference must be specified in that case, using which class type of method implementation should be used.

<b>Level:</b> 3/10 (Junior). The diamond idea is right, but <code>default</code> methods are backwards and the "why" is missing.

<b>Wrong:</b>

- <code>default</code> here is not an access modifier; it marks a method with a body. Interface methods are <code>public</code>.
- <code>default</code> methods don't stay in the interface: implementing classes inherit them and can override them. Helpers that stay inside are <code>private</code> methods (Java 9).

<b>Missing:</b>

- Why they were added: backward compatibility (<code>stream()</code>, <code>forEach()</code>, <code>removeIf()</code> in <code>Collection</code>).
- <code>static</code> interface methods are not inherited: only <code>Interface.method()</code> works.
- Diamond: compile error, override in the class, <code>B.super.hello()</code>, and the 3 rules.
- Say "since Java 8", not "recently".

<b>Repo answer:</b>

- Since Java 8: <code>default</code> methods (inherited, can be overridden) and <code>static</code> methods (not inherited).
- Why: grow an API without breaking old code (adding <code>stream()</code>, <code>forEach()</code>, <code>removeIf()</code> to <code>Collection</code>/<code>Iterable</code> would otherwise break every <code>List</code> implementation). And <code>static</code> helpers live next to the contract (<code>Comparator.comparing()</code>) instead of in utility classes like <code>Collections</code>.
- <code>static</code> interface method: only <code>GreetingService.defaultService()</code>, not through the implementing class or an object. <code>private</code> methods (Java 9) share code between default methods. A class can re-declare a default method <code>abstract</code>.
- Diamond rules: (1) the class wins over the interface; (2) the more specific interface wins (<code>B extends A</code>); (3) otherwise a compile error: override and pick with <code>B.super.hello()</code>. Plain <code>super</code> doesn't work for interfaces.
- Not full multiple inheritance: interfaces have no state, and the compiler removes every ambiguity.

<b>Senior extra:</b>

- A <code>default</code> method can't override <code>equals()</code>/<code>hashCode()</code>/<code>toString()</code> (compile error): <code>Object</code>'s class version would always win anyway (rule 1).

<b>Reviews:</b>

- <date start="2026-11-23" /> <code>Greeter</code>/<code>Polite</code>: first said all compile and <code>default</code> = package-private (Lap 1 mistakes again). After two hints: <code>Polite.create()</code> doesn't compile (static isn't inherited), and <code>hello()</code> is <code>public</code>, so a package-private override narrows access and doesn't compile. Fixed. New: <code>new Greeter() {}</code> is an anonymous class.

---

## 1.27 Access modifiers: private, package-private, protected and public

<b>Question:</b> What access modifiers does Java have? Explain who can see a field or method with each one, from the most narrow to the most wide.

### Lap 1 — <date start="2026-11-18" />

<b>My answer:</b>

> Yes, the most widest modifier is public. Public can be used anywhere, like literally anywhere. And the other one is protected. Protected is used under the package and can be used through inheritance. And the other one is default. Default is only can be used under the package, cannot be used through inheritance. And the most narrow one is private. Private only belongs to the class.

<b>Level:</b> 6/10 (Junior+). All four right and in order, no mistakes, but none of the details.

<b>Wrong:</b> none.

<b>Missing:</b>

- Package-private: subclasses in the same package see it; only subclasses in other packages don't. Say "package-private", not "default".
- The <code>protected</code> trap: in another package, a subclass sees it only through its own type, not through a <code>Parent</code> reference.
- <code>private</code> covers the whole top-level class (nested classes see each other's private members).
- Rules: a top-level class is only <code>public</code> or package-private; fields <code>private</code>; an override can widen access, never narrow it.

<b>Repo answer:</b>

- Table: <code>private</code> = class only; package-private = class + package; <code>protected</code> = + subclasses in other packages; <code>public</code> = everyone. Their job is encapsulation: show the minimum.
- <code>private</code>: the whole top-level class, so nested classes see each other's private members (nestmates).
- Package-private: no modifier; a package is a real access boundary. Trap: forgetting <code>public</code> on a method meant to be public.
- <code>protected</code>: package + subclasses anywhere, but in another package only through a reference of the subclass's own type (<code>this.value</code>, <code>child.value</code>), not <code>Parent p; p.value</code>.
- Rules: top-level classes only <code>public</code> or package-private; fields almost always <code>private</code> (a public field is a contract you can't change); overrides can only widen access (Liskov); give the minimum visibility, it is easier to widen later.

---

## 1.49 Why do a field and a method of the same object give different answers after a cast?

<b>Question:</b> What does this print, and why do the field and the method of the same object give different answers?

```java
class Plan {
    String name = "base";
    String label() { return name; }
}

class Trial extends Plan {
    String name = "trial";
    @Override String label() { return name; }
}

Plan p = new Trial();
System.out.println(p.name + " / " + p.label());
System.out.println(((Trial) p).name);
```

### Lap 1 — <date start="2026-11-18" />

<b>My answer:</b>

> I mean, it looks very deep question for me. Like, isn't the answer is simply trial for each one? I don't know. If it's wrong, I don't know.

<b>Level:</b> 2/10 (not there yet). Guessed "trial" everywhere, with no explanation.

<b>Wrong:</b>

- The output is <code>base / trial</code>, then <code>trial</code>.

<b>Missing:</b>

- Fields are not polymorphic, only methods are: <code>p.name</code> is chosen at compile time from the variable type; <code>p.label()</code> at runtime from the real object.
- A <code>Trial</code> object has two <code>name</code> fields; the child's field hides the parent's.
- The cast only changes the type of the expression, not the object.

<b>Repo answer:</b>

- The object has two separate fields. <code>p.name</code> picks the field by the variable type (<code>Plan</code>). For an overridden method, the JVM picks the implementation by the real class. Inside <code>Trial.label()</code>, <code>name</code> means <code>Trial</code>'s field. <code>((Trial) p).name</code> gives <code>trial</code> because the expression before the dot now has another type; the object didn't change.
- Fix: keep one accessor method. Otherwise some code reads one field and some the other, and a write through a parent reference changes only the parent's field.

<b>Senior extra:</b>

- Static methods behave like fields here: hidden, not overridden, chosen by the variable type.

<b>Reviews:</b>

- <date start="2026-11-23" /> Animal/Dog: said <code>woof / woof</code>, the Lap 1 mistake again. Right: <code>... / woof</code>. <code>a.sound</code> is chosen at compile time by the variable type (<code>Animal</code>); <code>a.speak()</code> at runtime by the real object (<code>Dog</code>). Not fixed yet: re-check at the end of the chapter.

<b>Follow-ups:</b>

- [ ] <code>Animal a = new Dog();</code>, both declare <code>sound</code>, and <code>Dog</code> overrides <code>speak()</code>. What does <code>a.sound + " / " + a.speak()</code> print, and which part is decided at compile time?
- [ ] <code>Trial</code> doesn't declare its own <code>name</code>; it only sets <code>name = "trial";</code> in its constructor. What does <code>p.name</code> print now?

---

## 1.10 How to create an immutable class

<b>Question:</b> How do you create an immutable class in Java? Walk me through the rules. What do you have to be careful about if the class has a <code>List</code> or a <code>Date</code> field?

### Lap 1 — <date start="2026-11-18" />

<b>My answer:</b>

> To use immutable class in Java, it is very common thing to do. First of all, we need to make class final and all our fields final, so it's important. The main idea of making our fields final is not to give access to outside world straight. We just give them public methods, getter, setter. So in setters we can check the values, and there is one thing to be very careful about when using collections and data, date, because they go through reference, and when they get using getter method, they actually get access to our real list and date. In that case, we give them copy. We need to copy or deep copy our list and copy our date. So we just give them the copies, not real objects.

<b>Level:</b> 5/10 (Junior+). <code>final</code> class, <code>final</code> fields and copies from getters are right; "setters" is a red flag.

<b>Wrong:</b>

- No setters in an immutable class. A "change" returns a new object (<code>withName(...)</code>).
- <code>final</code> doesn't hide a field; <code>private</code> does. You need <code>private final</code>.

<b>Missing:</b>

- Defensive copy on the way <b>in</b> (constructor), not only out.
- All fields set once, in the constructor; why the class is <code>final</code> (a subclass could add mutable state or override getters).
- <code>List<String></code> needs a plain copy; <code>List<Date></code> needs each <code>Date</code> copied too.
- Benefits (thread-safe, safe <code>HashMap</code> key) and modern options (<code>record</code>, <code>java.time</code>).

<b>Repo answer:</b>

- An immutable object can't change its state after creation; it is thread-safe and can be shared (e.g. <code>String</code>).
- Rules: (1) class <code>final</code>; (2) all fields <code>private final</code>, set only in the constructor; (3) no setters or other mutating methods; (4) defensive copies of mutable fields (collections, arrays, <code>Date</code>) in the constructor and in getters; (5) "changing" methods return a new instance (like <code>String.substring()</code>).
- <code>record</code> (Java 16) is only shallowly immutable: <code>record Box(List<String> items)</code> doesn't copy the list. Fix: <code>public Box { items = List.copyOf(items); }</code>.

<b>Senior extra:</b>

- <code>final</code> fields also give safe publication (Java Memory Model): other threads see them fully set once the constructor finishes.
- Prefer <code>java.time</code> (<code>LocalDate</code>, <code>Instant</code>) over <code>Date</code>: they are immutable, so no copies are needed.

<b>Reviews:</b>

- <date start="2026-11-23" /> Modifiers: said <code>private final</code>. Right, but didn't say what each does (<code>private</code> hides the field, <code>final</code> means it can't be reassigned after the constructor). "Change" the name: said <code>public changeName() { validations }</code>, the Lap 1 mistake again: that mutates the object (and a <code>final</code> field can't be reassigned anyway). Right: <code>public Person withName(String newName) { return new Person(newName, ...); }</code>, returning a new object like <code>String.substring()</code> or <code>LocalDate.plusDays()</code>. Not fixed yet: re-check at the end of the chapter.

<b>Follow-ups:</b>

- [ ] There are no setters. How do you "change" the name of an immutable <code>Person</code>? Write the method signature.
- [ ] <code>final</code> vs <code>private</code> on a field: what does each one do, and why do you need both?

---

## 1.30 Deep copy and shallow copy: Cloneable, copy constructor, serialization

<b>Question:</b> What is the difference between a shallow copy and a deep copy? What ways are there to copy an object in Java (<code>clone()</code>, a copy constructor, serialization), and which one would you use?

### Lap 1 — <date start="2026-11-18" />

<b>My answer:</b>

> Copy is just copying one object or copying a list, but sometimes we have list of objects. They might have their own lists, each item. So in that case, we use deep copy. Deep copy means copying inner items, because if we just copy our outer object, the inner item objects are the real reference. So deep copy means copying like every single item inside the list. So there are some ways, like object copy or recollections copy, arrays copy, and yes.

<b>Level:</b> 3/10 (Junior). The basic idea is right, but the ways to copy and which one to use weren't answered.

<b>Wrong:</b> none.

<b>Missing:</b>

- Clear definitions: shallow shares the inner objects; deep copies the whole graph.
- The three ways: <code>clone()</code> (shallow, broken design), copy constructor (recommended), serialization (deep, slow).
- Which one you would use (the question asked).
- <code>new ArrayList<>(list)</code>, <code>List.copyOf()</code>, <code>Arrays.copyOf()</code>, <code>arr.clone()</code> are all shallow; immutable objects never need a deep copy.

<b>Repo answer:</b>

- Shallow copy copies the object but shares inner objects by reference; deep copy copies the whole graph. Change an inner object in a shallow copy and the original changes too.
- <code>clone()</code>: shallow by default; broken design (<code>Cloneable</code> is a marker with no methods, <code>clone()</code> is <code>protected</code> in <code>Object</code>); you must make it public and copy mutable fields by hand. Bloch says avoid it.
- Copy constructor / static factory: the recommended way; full control over what is deep and what is shared.
- Immutable objects (<code>String</code>, <code>Integer</code>, <code>LocalDate</code>) can be shared; only mutable branches need a deep copy.
- Serialization: write to bytes and read back; keeps shared references and cycles, but slow, everything must be <code>Serializable</code>, <code>transient</code> fields are lost, <code>serialVersionUID</code> must match.
- Cycles: a naive manual deep copy loops forever; serialization handles them. Some objects shouldn't be copied at all (streams, connections).

---

## 1.20 Records and sealed classes

<b>Question:</b> What is a <code>record</code> in Java? What does the compiler generate for you, and what are its limits? What are <code>sealed</code> classes and interfaces, and what problem do they solve?

### Lap 1 — <date start="2026-11-18" />

<b>My answer:</b>

> record are a very convenient way to use class if you want immutability. By default, the fields are public and static, and there are by default git translators and allworks constructor. They are very commonly used for return objects for APIs, because you just build them and return them. And sealed classes, you actually never use sealed class, so you don't have to know what a sealed class is.

("git translators" = getters/accessors, "allworks constructor" = all-args constructor, voice-typing slips.)

<b>Level:</b> 3/10 (Junior). The use case is right, but the fields are described wrong and sealed was skipped.

<b>Wrong:</b>

- Record fields are <code>private final</code> instance fields, not <code>public static</code>. You read them with <code>p.x()</code>, not <code>p.getX()</code>.
- Skipping sealed ("you never use it") is the worst interview answer: say what you know and reason out loud.

<b>Missing:</b>

- The full generated list: fields, canonical constructor, accessors, <code>equals()</code>, <code>hashCode()</code>, <code>toString()</code>.
- Limits: <code>final</code>, can't extend a class, can implement interfaces, shallow immutability.
- The compact constructor for validation.
- Sealed use cases: <code>Success | Failure</code>, order states, payment methods.

<b>Repo answer:</b>

- Record (Java 16): a compact data carrier, shallowly immutable. Generated: <code>private final</code> fields, canonical constructor, accessors named like the field (<code>x()</code>), <code>equals()</code>, <code>hashCode()</code>, <code>toString()</code>. Automatically <code>final</code>, can't extend another class, can implement interfaces. Compact constructor for validation: <code>public Point { if (x < 0 || y < 0) throw new IllegalArgumentException(); }</code>.
- Good for DTOs and values, but nested mutable components (a list) are not copied for you.
- Sealed (Java 17): lists who may extend the type with <code>permits</code>. Each subtype must be <code>final</code>, <code>sealed</code> or <code>non-sealed</code>. Subtypes must be in the same module (or the same package without modules).
- Main benefit: a <code>switch</code> with pattern matching checks that all subtypes are covered; add a new one and every forgotten <code>switch</code> stops compiling. Good for <code>Success | Failure</code>, expression trees, order states.

<b>Senior extra:</b>

- A record can't be a JPA <code>@Entity</code> (it is final, has no no-args constructor, and is immutable), but it works well for DTO projections in Spring Data.

<b>Reviews:</b>

- <date start="2026-11-23" /> Record: said the fields are <code>private final</code> and getters are generated (right), but didn't name the accessor (<code>p.x()</code>, not <code>getX()</code>) or the rest (canonical constructor, <code>equals()</code>, <code>hashCode()</code>, <code>toString()</code>). Sealed: didn't know. Right: each permitted subtype must be <code>final</code>, <code>sealed</code> or <code>non-sealed</code>; a <code>switch</code> over <code>Shape</code> needs no <code>default</code>, and adding a new subtype makes every switch that misses it stop compiling. Not fixed yet: re-check at the end of the chapter.

<b>Follow-ups:</b>

- [ ] <code>record Point(int x, int y)</code>: what does the compiler generate, and how do you read <code>x</code>?
- [ ] <code>sealed interface Shape permits Circle, Square</code>: what must <code>Circle</code> and <code>Square</code> declare, and what does a <code>switch</code> over <code>Shape</code> gain?

---

## 1.48 Why doesn't a record with an array get content-based equality, and how do you protect its state?

<b>Question:</b> What does <code>a.equals(b)</code> print, and why? Is <code>Packet</code> really immutable after the last line? How would you fix both problems?

```java
record Packet(byte[] data) { }

Packet a = new Packet(new byte[]{1, 2});
Packet b = new Packet(new byte[]{1, 2});
System.out.println(a.equals(b));

a.data()[0] = 9;
```

### Lap 1 — <date start="2026-11-18" />

<b>My answer:</b>

> Equals will be false because they are two different arrays. And yes, you can modify index items of array because making array final doesn't mean you cannot change the items. It just means you cannot just dereference this. Reference keeps the same, so items can change. There's no problem.

<b>Level:</b> 5/10 (Junior+). Both facts are right (<code>false</code>, and a final array's elements can change), but no fix.

<b>Wrong:</b>

- "There's no problem" is wrong: the record looks immutable, but its state changes from outside.

<b>Missing:</b>

- Why <code>false</code>: a record's <code>equals()</code> compares each component with its <code>equals()</code>, and arrays use identity.
- The fix has two separate parts: defensive copies (in and out), and <code>equals()</code>/<code>hashCode()</code> with <code>Arrays.equals()</code>/<code>Arrays.hashCode()</code>. Copies alone don't fix equality.
- Wording: <code>final</code> means "can't be reassigned", not "can't be dereferenced".

<b>Repo answer:</b>

- Record equality compares component values with each component's <code>equals()</code>; an array's <code>equals()</code> is identity, so two arrays with the same content aren't equal. A final reference to an array doesn't stop changes to its elements.
- Defensive copies in and out stop outside changes, but don't give content equality. For that, override <code>equals</code> and <code>hashCode</code> together with <code>Arrays.equals</code>/<code>Arrays.hashCode</code> (and handle <code>null</code>).
- Keep the record rule: a record rebuilt from its accessors must equal the original. A copying accessor plus the inherited by-reference array comparison breaks it.
- Often simpler: a separate immutable byte-value type, or immutable components (<code>List.copyOf</code> for <code>List<String></code>). Don't use any record as a map key just because <code>hashCode</code> is generated.

<b>Senior extra:</b>

- Also override <code>toString()</code> with <code>Arrays.toString()</code>, otherwise it prints something like <code>[B@1b6d3586</code>.

<b>Reviews:</b>

- <date start="2026-11-23" /> Problem: right this time (the <code>final</code> reference doesn't protect the elements, so the record only looks immutable). The two fixes weren't given. Right: (1) defensive copies with <code>data.clone()</code> in the compact constructor and in the accessor; (2) override <code>equals()</code>/<code>hashCode()</code> with <code>Arrays.equals()</code>/<code>Arrays.hashCode()</code>. Not fixed yet: re-check the fixes at the end of the chapter.

<b>Follow-ups:</b>

- [ ] Why is it a problem that <code>a.data()[0] = 9</code> works, and what are the two separate fixes?

---

## 1.8 The keywords final, finally and finalize

<b>Question:</b> What is the difference between <code>final</code>, <code>finally</code> and <code>finalize</code>? Explain each one, including what <code>final</code> means for a variable, a method and a class.

### Lap 1 — <date start="2026-11-18" />

<b>My answer:</b>

> Look, I will destroy this question and I will get senior answer. Wait. So final can be used for variable. It means the value of the variable cannot be changed. And final can be used for method. It means it cannot be overwritten. And final can be used for class. It means it cannot be extended. So there is finally. Finally is the keyword of try catch. Finally is actually a very powerful keyword in try catch. It's commonly used for closing connections or cleanup, because finally always runs. And finalize it is the variable in objects class that we get by default. It just used in concurrency.

<b>Level:</b> 5/10 (Junior+). <code>final</code> and <code>finally</code> are right; <code>finalize</code> is wrong on both points.

<b>Wrong:</b>

- <code>finalize</code> is a method (<code>protected void finalize()</code> in <code>Object</code>), not a variable.
- It has nothing to do with concurrency; the GC might call it before freeing the object.

<b>Missing:</b>

- A <code>final</code> variable is assigned only once; for an object, the reference is fixed but the object can still change.
- When <code>finally</code> doesn't run (the JVM exits or is killed, <code>try</code> never ends), and that <code>return</code> in <code>finally</code> swallows exceptions.
- try-with-resources as the modern cleanup; examples (<code>String</code>, <code>Integer</code>).
- Wording: <b>override</b>, not "overwrite".

<b>Repo answer:</b>

- <code>final</code>: a variable is assigned once (a compile-time constant only if it is a primitive or <code>String</code> with a constant expression; for a reference, the object can still change); a method can't be overridden; a class can't be extended (<code>String</code>, <code>Integer</code>).
- <code>finally</code>: runs when control leaves <code>try-catch</code>, with or without an exception, even after <code>return</code> in <code>try</code>. Used to free resources. Not guaranteed if the JVM ends or <code>try</code> never finishes. <code>return</code>/<code>throw</code> in <code>finally</code> overwrites the result and the exception. Prefer try-with-resources.
- <code>finalize</code>: a method of <code>Object</code> from the old finalization mechanism; it might run after the object becomes unreachable, or never. Deprecated since Java 9, for removal since Java 18. For closing resources use <code>AutoCloseable</code>.

<b>Senior extra:</b>

- <code>Cleaner</code> (Java 9) replaces <code>finalize()</code> for safety-net cleanup.
- Effectively final: a local variable that is never reassigned; lambdas and anonymous classes can only capture these.
- <code>static final</code> compile-time constants are inlined into other classes at compile time.

<b>Reviews:</b>

- <date start="2026-11-23" /> <code>finalize()</code>: a method of <code>Object</code>, deprecated. Fixed. Why and what instead had to be explained: the GC may call it late or never, it slows GC and can bring the object back to life; use try-with-resources (<code>AutoCloseable</code>), and <code>Cleaner</code> only as a safety net. It still exists: deprecated since Java 9, for removal since Java 18.

<b>Follow-ups:</b>

- [x] What is <code>finalize()</code>, why was it deprecated, and what do you use instead?

---

## 1.9 The static keyword: fields, methods, blocks and nested classes

<b>Question:</b> What does <code>static</code> mean in Java? Explain it for fields, methods, initialization blocks and nested classes. Why can't a static method use <code>this</code>?

### Lap 1 — <date start="2026-11-18" />

<b>My answer:</b>

> Static keyword means the field, variable, or thing that belongs to class belongs to class. You know, we cannot get this through reference. You can get access to this through class. So static can be used for fields. It means, for example, you have class animal and color. If it's static, you can do animals.color. You cannot get this using like giraffe or lion. And static keyword can be used for methods. The first thing like in my mind, when you use static method, all the other methods use this method should be static too. And the same thing, the same rule applies for static methods. They can be accessed through class, not through reference. Static and in interface, static methods cannot be overwritten. It belongs to interface and always has method body. And initialization blocks is the same rule, of course. The very big difference is they are run when loading the class, not even actually using the class. All the static field method static blocks are run when class is loaded, like compile time. So static block and non-static block different is the same like that. Static blocks run first, and if there are multiple static blocks, they will be used in order they are written. And static classes, we use static classes for utility classes actually. Yes, they can have static methods, static field.

<b>Level:</b> 3/10 (Junior). The core idea is right, and so is the order of static blocks, but four mistakes and <code>this</code> not answered.

<b>Wrong:</b>

- The call rule is backwards: instance methods can call static ones; static methods can't use instance members directly.
- Static blocks run at runtime, once, when the class is initialized (first real use), not at compile time.
- "Static classes for utility classes" mixes two things: a static nested class has no hidden link to an outer object (<code>Map.Entry</code>, a <code>Builder</code>); a utility class is a <code>final</code> class with a <code>private</code> constructor and static methods.
- <code>lion.count</code> does compile (with a warning); the field is picked by the variable type.

<b>Missing:</b>

- Why no <code>this</code>: a static method has no current object.
- Static methods are hidden, not overridden.
- A better example: a shared counter or a constant, not <code>color</code>.
- Wording: <b>override</b>, not "overwrite".

<b>Repo answer:</b>

- <code>static</code> ties a member to the class, not to objects.
- Static fields: one copy per class, shared by all objects (constants <code>public static final</code>, instance counters).
- Static methods: called through the class name (<code>Math.max()</code>); can't be overridden, only hidden, so no polymorphism.
- Static blocks: run once when the class is initialized, before the first object. Loading and initialization are different steps (reading a compile-time constant usually doesn't initialize the class).
- Static nested classes: no hidden reference to an outer object (unlike inner classes), so no memory leaks; e.g. <code>Map.Entry</code>.
- No <code>this</code>: <code>this</code> is the current object; a static method lives outside any object and may run before any object exists. Same reason it can't use instance fields and methods directly.

<b>Senior extra:</b>

- <code>private static int counter; counter++</code> in a Spring singleton service: shared by all requests, so it is a race condition and hidden global state; use <code>AtomicInteger</code> or a metrics counter.
- <code>Animal a = null; a.count</code> (a static field) doesn't throw NPE: the compiler turns it into <code>Animal.count</code>.

<b>Reviews:</b>

- <date start="2026-11-23" /> <code>Counter</code> snippet: the rule is right now (a static method can use only static members directly), but said <code>inc()</code> doesn't compile too. Right: only <code>print()</code> inside <code>log()</code> fails; an instance method can use <code>count</code> and call <code>log()</code>. Static block: "runs the very first time", too vague. Right: once, at runtime, when the class is initialized (first <code>new</code>, static method call or non-constant static field access). Static nested class: didn't know. Right: an ordinary class inside another with no hidden link to an outer object (<code>new Counter.Builder()</code> needs no <code>Counter</code>); a utility class is a <code>final</code> class with a <code>private</code> constructor that is never created. Not fixed yet: re-check at the end of the chapter.

<b>Follow-ups:</b>

- [ ] Can an instance method call a static method? Can a static method call an instance method? When do static blocks run?
- [ ] What is a static nested class, and how is it different from a utility class like <code>Math</code>?

---

## 1.28 Order of class and object initialization in an inheritance hierarchy

<b>Question:</b> What does this print, in what order, and why? What changes if you call <code>new Child()</code> a second time?

```java
class Parent {
    static { System.out.println("static Parent"); }
    { System.out.println("instance Parent"); }
    Parent() { System.out.println("constructor Parent"); }
}

class Child extends Parent {
    static { System.out.println("static Child"); }
    { System.out.println("instance Child"); }
    Child() { System.out.println("constructor Child"); }
}

new Child();
```

### Lap 1 — <date start="2026-11-23" />

<b>My answer:</b>

> static Parent<br />static Child<br />instance Parent<br />constructor Parent<br />instance Child<br />constructor Child

<b>Level:</b> 6/10 (Junior+). The output is exactly right, but no "why" and the second-call part was skipped.

<b>Wrong:</b> none.

<b>Missing:</b>

- Why: the class is initialized first (once), then the object; always parent before child.
- Second <code>new Child()</code>: only the 4 instance and constructor lines; static blocks don't run again.
- Before any instance code, all fields of the object get default values (<code>0</code>, <code>null</code>, <code>false</code>).
- The trap: an overridden method called from the parent constructor sees the child's fields as <code>null</code>.

<b>Repo answer:</b>

- The class is initialized first (once, on first active use), then the object. Loading is not initialization. Inside a hierarchy always parent → child.
- Full order for <code>new Child()</code>: (1) <code>Parent</code> static fields and blocks, in code order, once; (2) <code>Child</code> static, the same; (3) memory for the object, all instance fields of both classes get defaults; (4) <code>Parent</code> instance fields and blocks, in code order; (5) <code>Parent</code> constructor; (6) <code>Child</code> instance fields and blocks; (7) <code>Child</code> constructor.
- Second <code>new Child()</code>: only steps 4–7. Reading a compile-time constant (<code>static final String X = \"a\"</code>) doesn't initialize the class (the value is inlined).
- Order matters: a static block can't read a static field declared below it ("illegal forward reference"), but it can assign to it.
- Trap: <code>Parent()</code> calls <code>print()</code>, <code>Child</code> overrides it and prints its <code>name</code> field (<code>new String(\"child\")</code>, not a constant) → prints <code>null</code>, because step 6 hasn't run yet. Rule: from a constructor call only <code>private</code>, <code>final</code> or <code>static</code> methods.

<b>Senior extra:</b>

- Why <code>instance Child</code> comes after <code>constructor Parent</code>: the compiler copies field initializers and instance blocks into every constructor, right after the <code>super(...)</code> call.
- If a static block throws, the first use gets <code>ExceptionInInitializerError</code> and every later use gets <code>NoClassDefFoundError</code>. Class initialization is thread-safe (the JVM locks it), which is why the holder-class singleton works.

---

## 1.23 Overloading and overriding methods

<b>Question:</b> What's the difference between overloading and overriding a method? Who picks which method runs in each case, and when? What are the rules for overriding: return type, access modifier, exceptions? Which methods can't be overridden?

### Lap 1 — <date start="2026-11-23" />

<b>My answer:</b>

> overloading<br />overloading happenns inside the class, when name same and differr with parameter type, number or order<br />overriding<br />happen with inheritance, same parent methed, same parameters and can make return type narrow and ca make modifier wider or can declare alreadt declated checked exceptions<br /><br />overloading runtime<br />overriding compiletime, startup<br /><br />final method cannot be overridden

<b>Level:</b> 4/10 (Junior). Both definitions and most override rules are right, but the key difference (when each one is chosen) is backwards.

<b>Wrong:</b>

- Backwards: overloading is chosen by the <b>compiler</b> at compile time, by the declared types of the arguments; overriding by the <b>JVM</b> at runtime, by the real type of the object. "Startup" is not a phase here.

<b>Missing:</b>

- Who picks: the compiler (overloading) vs the JVM (overriding).
- Exceptions: an override may throw the same, narrower or no checked exceptions, never new or broader ones; unchecked are free.
- Can't be overridden: also <code>private</code> (not visible to the child) and <code>static</code> (a same-signature static method only hides the parent's).
- Overloads can't differ only by return type (compile error). Wording: a <b>covariant</b> return type (a subtype), not "narrow".

<b>Repo answer:</b>

- Two kinds of polymorphism. <b>Overloading</b> is static (compile time): same name, different parameter lists (types, number, order); the <b>compiler</b> picks by the static types of the arguments. Return type, access modifier and <code>throws</code> can be anything; methods that differ only by return type don't compile.
- <b>Overriding</b> is dynamic (runtime): a subclass gives its own implementation with the same signature; the <b>JVM</b> picks by the real type of the object. Rules: (1) same name and parameters; (2) covariant return type, the same or a subtype (<code>Animal findBuddy()</code> → <code>Dog findBuddy()</code>); (3) access only wider (<code>protected</code> → <code>public</code>); (4) checked exceptions only the same or narrower, no new checked ones (unchecked are free); (5) <code>final</code>, <code>private</code> and <code>static</code> methods can't be overridden; a static method with the same signature is <b>hiding</b>, chosen by the reference type.
- Traps: with <code>print(Object)</code> and <code>print(String)</code>, <code>print(null)</code> prints "String" (the most specific type wins); <code>Object obj = \"text\"; print(obj)</code> prints "Object" (overloading goes by the reference type, not the object).

<b>Senior extra:</b>

- Always put <code>@Override</code>: a classic bug is <code>public boolean equals(Person p)</code>, which is an overload, not an override, so <code>HashSet</code> and <code>HashMap</code> never call it. <code>@Override</code> turns that into a compile error.

<b>Follow-ups:</b>

- [ ] <code>print(Object o)</code> and <code>print(String s)</code>; <code>Object obj = \"text\"; print(obj);</code> What prints, and who decides: the compiler or the JVM?
- [ ] <code>A</code> has <code>f(Object)</code> and <code>f(String)</code>; <code>B extends A</code> overrides only <code>f(Object)</code>. <code>A a = new B(); Object x = \"hi\"; a.f(x);</code> Which method runs, and which part is decided at compile time?

---

## 1.34 How does the compiler choose between widening, boxing and varargs in overloading?

<b>Question:</b> What does each line print, and how does the compiler choose between widening, boxing and varargs?

```java
static String pick(long n) { return "long"; }
static String pick(Integer n) { return "Integer"; }
static String pick(int... n) { return "varargs"; }

System.out.println(pick(1));
System.out.println(pick(Integer.valueOf(1)));
System.out.println(pick());
```

### Lap 1 — <date start="2026-11-23" />

<b>My answer:</b>

> First one, like pick one, will be compiler will choose the narrowest type, so it goes to long. Then next one we convert one to integer type, so it goes for integer pick. Second one, then it's pick no argument. This one I'm confused because the third pick is array of n, array of integer n. So is this play like null for array, or it's error? My take is it goes error.

<b>Level:</b> 5/10 (Junior+). The first two outputs are right, but the reason for <code>long</code> isn't the real rule, and <code>pick()</code> was guessed as an error.

<b>Wrong:</b>

- <code>pick()</code> compiles and prints <code>varargs</code>. With no arguments a varargs parameter gets an <b>empty array</b> (<code>new int[0]</code>), not <code>null</code>. And <code>int... n</code> is an <code>int[]</code>, not an <code>Integer[]</code>.
- <code>long</code> wins not because it is "the narrowest type", but because the compiler goes in phases: first without boxing (widening <code>int → long</code> is allowed), then boxing, then varargs. <code>pick(Integer)</code> needs boxing, so it never gets a chance.

<b>Missing:</b>

- The 3 phases by name; inside the first phase that finds a match, the most specific method wins.
- No chains: an <code>int</code> can't be widened to <code>long</code> and then boxed to <code>Long</code> to call <code>accept(Long)</code>.
- A varargs method can match in phase 1 if you pass an array yourself: <code>pick(new int[]{1})</code>.

<b>Repo answer:</b>

- Overloads are chosen in phases, not by "overall closeness". (1) Fixed number of arguments, no boxing/unboxing; widening like <code>int → long</code> is allowed. (2) If nothing fits, boxing and unboxing are allowed. (3) Only then varargs (packing the arguments into an array). Inside the first phase that succeeds, the most specific method is chosen.
- Results: <code>pick(1)</code> → <code>long</code> (widening before boxing); <code>pick(Integer.valueOf(1))</code> → <code>Integer</code> (exact match); <code>pick()</code> → <code>varargs</code>.
- A varargs method can take part in an early phase as a normal method with an array parameter: <code>pick(new int[]{1})</code> needs no new array, so "varargs is always last" is not exactly true.
- Java doesn't chain conversions: <code>int</code> can't widen to <code>long</code> and then box to <code>Long</code> for <code>accept(Long)</code>.
- Common mistake: adding overloads that differ by wrapper vs primitive to a public API; after recompiling, old calls may pick a different method. Different meanings often deserve different names.

<b>Senior extra:</b>

- Why this order: backward compatibility. Boxing and varargs came in Java 5, so code that compiled before with widening had to keep calling the same method. Phase 1 is exactly the old pre-Java-5 rules; phases 2 and 3 only run for calls that wouldn't have compiled before. Example: <code>List<Integer>.remove(1)</code> still calls <code>remove(int index)</code> (removes by index), not <code>remove(Object)</code>; to remove the value 1, write <code>list.remove(Integer.valueOf(1))</code>.
- Inside a varargs method <code>n</code> is <code>null</code> only if a caller passes <code>null</code> explicitly; <code>pick()</code> gives an empty array, so <code>n.length</code> is <code>0</code>.

<b>Follow-ups:</b>

- [ ] <code>static String pick(int... n)</code>: what does <code>pick()</code> print, and what is <code>n</code> inside: <code>null</code> or an empty array?
- [ ] <code>pick(long)</code>, <code>pick(Integer)</code>, <code>pick(int...)</code>: in what order does the compiler try widening, boxing and varargs, and why does <code>pick(1)</code> choose <code>long</code>?

---

## 1.35 Think: why does null cause an ambiguous overload and an unexpected unboxing?

<b>Question:</b> Two separate snippets. Does the first one compile? What does the second one print?

```java
static void show(String s) { }
static void show(Integer n) { }

show(null);
```

```java
Integer value = null;
boolean useDefault = false;
Integer result = useDefault ? 0 : value;
System.out.println(result);
```

### Lap 1 — <date start="2026-11-23" />

<b>My answer:</b>

> So I guess for snippet 1 it doesn't compile. I think Java cannot itself decide which one to go, because both of them are equal candidates. I don't think there is like order when there is equal candidates. I don't think so. So it doesn't compile. So snippet 2 will show null because if you look at result asks if use default is true. We see it's false, so it gets value is null, so null will be printed.

<b>Level:</b> 5/10 (Junior+). Snippet 1 is right with the right idea; snippet 2 fell into the trap the question is about.

<b>Wrong:</b>

- Snippet 2 throws <code>NullPointerException</code> before <code>println</code>, it doesn't print <code>null</code>. <code>0</code> is an <code>int</code> and <code>value</code> is an <code>Integer</code>, so the whole <code>?:</code> has type <code>int</code>: the chosen branch <code>value</code> is unboxed, and unboxing <code>null</code> throws. The <code>Integer</code> on the left doesn't change that.

<b>Missing:</b>

- Snippet 1, the exact reason: <code>null</code> fits both reference types, and neither <code>String</code> nor <code>Integer</code> is a subtype of the other, so there is no most specific method.
- Fix for 1: a cast, <code>show((String) null)</code>. Adding <code>show(Object)</code> doesn't help.
- Fix for 2: <code>useDefault ? Integer.valueOf(0) : value</code> (both branches <code>Integer</code>), or a plain <code>if</code>.
- The branch that isn't chosen is not evaluated, but its type still sets the type of the whole expression.

<b>Repo answer:</b>

- <code>show(null)</code> doesn't compile: <code>null</code> is fine for both reference types, but neither <code>String</code> nor <code>Integer</code> is a subtype of the other, so there is no most specific method. <code>show((String) null)</code> fixes it. Adding <code>show(Object)</code> doesn't help: the two narrower unrelated overloads still compete.
- Snippet 2 throws <code>NullPointerException</code> before <code>println</code>. A conditional with an <code>int</code> branch and an <code>Integer</code> branch follows the numeric typing rules: the chosen branch <code>value</code> is unboxed to <code>int</code>. The result would then be boxed again for the <code>Integer</code> assignment, but execution never gets there. The unused branch isn't evaluated, but its type affects the type of the whole expression.
- To keep <code>null</code>: <code>useDefault ? Integer.valueOf(0) : value</code> (both branches <code>Integer</code>) or a normal <code>if</code>. If <code>null</code> is not allowed by the contract, check it at the boundary and choose an explicit default.
- Dangerous answer: "the left side is <code>Integer</code>, so there's no unboxing". The target variable's type doesn't cancel the rules of a numeric conditional expression.

<b>Senior extra:</b>

- The same trap in real code: <code>Integer count = found ? cache.get(id) : 0;</code> throws NPE when the cache has no entry. For a clean default use <code>Objects.requireNonNullElse(value, 0)</code> or <code>map.getOrDefault(id, 0)</code>.

<b>Follow-ups:</b>

- [ ] <code>Integer value = null; Integer result = false ? 0 : value;</code> What happens and why? How do you fix it so <code>result</code> is <code>null</code>?

---

## 1.26 Primitive types: sizes, widening and narrowing, overflow and precision loss

<b>Question:</b> What primitive types does Java have, and what are their sizes? What are widening and narrowing, and when can you lose data? What happens when an <code>int</code> overflows?

### Lap 1 — <date start="2026-11-23" />

<b>My answer:</b>

> There are a number of primitive types in Java. The smallest one is Boolean. Boolean has only two values, default is false. Then there is short. Short has like from minus 127 to 128. Then there is int. Integer has 2 to the power of 16, and there is long. There is 2 to the power of 32, and there is double. For floating numbers we use double and float. Double is smaller one and float is bigger one. So using when typing, we need to use word F for floating numbers. Then widening means making primitive integer. Widening doesn't happen automatically, and there is narrowing. Narrowing means going from integer to int, it goes automatically. And there is, when we cast long to int, there is a problem because long has numbers and int cannot store, so it overflows. Maybe if you think like when int hits the maximum number it can hold, it returns to its minimum value, the minus version. So our positive long value might be negative integer value. So this is overflowing. And there is caching, like string pool in integer. There is also integer pool from minus 127 to 128. Just like in string pool, it doesn't store additional memory for from minus 128 to minus 127 to 128. So they are the same. So there is also big integer for huge numbers, and yes.

<b>Level:</b> 3/10 (Junior). Overflow wrap-around and the <code>F</code> suffix are right, but most sizes are wrong, two types are missing, and widening/narrowing are backwards.

<b>Wrong:</b>

- There are 8: <code>byte</code>, <code>short</code>, <code>int</code>, <code>long</code>, <code>float</code>, <code>double</code>, <code>char</code>, <code>boolean</code> (<code>byte</code> and <code>char</code> were missing). <code>boolean</code>'s size isn't specified; <code>byte</code> is the smallest number type.
- Sizes: <code>byte</code> 1 byte (-128…127), <code>short</code> 2 bytes (-32768…32767), <code>int</code> 4 bytes (32 bits, about ±2.1 billion), <code>long</code> 8 bytes (64 bits). You gave <code>byte</code>'s range to <code>short</code> and shifted the rest.
- <code>float</code> is 4 bytes (\~7 digits), <code>double</code> is 8 bytes (\~15–16 digits): <code>double</code> is the bigger one.
- Backwards: widening (<code>int → long</code>) is automatic; narrowing (<code>long → int</code>) needs an explicit cast and can lose data.
- The <code>Integer</code> cache is -128…127, not -127…128 (and it is about the wrapper, not primitives).

<b>Missing:</b>

- <code>(int) someLong</code> keeps only the low 32 bits: <code>(int) 3_000_000_000L</code> → <code>-1294967296</code>. <code>double → int</code> rounds toward zero and clamps to <code>MAX</code>/<code>MIN</code>; <code>NaN</code> → <code>0</code>.
- Widening can lose precision too: <code>long → float</code>/<code>double</code>.
- Overflow is silent; <code>Math.addExact()</code> throws <code>ArithmeticException</code>. <code>byte</code>/<code>short</code>/<code>char</code> arithmetic becomes <code>int</code> (<code>b = b + 1</code> doesn't compile, <code>b += 1</code> does).
- Literal traps: <code>24 * 60 * 60 * 1000 * 1000</code> overflows in <code>int</code> before it goes into a <code>long</code>; <code>5 / 2 == 2</code>; <code>0.1 + 0.2 != 0.3</code>.

<b>Repo answer:</b>

- 8 primitive types; sizes are fixed by the spec, not by the platform: <code>byte</code> 1 byte (-128…127), <code>short</code> 2 (-32768…32767), <code>int</code> 4 (\~±2.1 billion), <code>long</code> 8 (\~±9.2×10¹⁸), <code>char</code> 2 (0…65535, unsigned, UTF-16), <code>float</code> 4 (\~7 significant digits, IEEE 754), <code>double</code> 8 (\~15–16 digits), <code>boolean</code> not specified.
- Widening: automatic, no cast: <code>byte → short → int → long → float → double</code>, and <code>char → int</code>.
- Narrowing can lose data and usually needs a cast (except constant assignments like <code>byte b = 127</code>). Integer narrowing keeps only the low bits. <code>float</code>/<code>double</code> → <code>int</code>/<code>long</code> rounds toward zero, out of range gives <code>MIN</code>/<code>MAX</code>, <code>NaN</code> gives <code>0</code>. <code>double → float</code> can give infinity or zero.
- Two subtleties: (1) <code>long → float</code>/<code>double</code> loses precision (<code>float</code> has 24 significant bits, <code>double</code> 53, <code>long</code> 63): wider range, narrower precision. (2) <code>char</code> is unsigned, the other integer types are signed; arithmetic on <code>byte</code>, <code>short</code>, <code>char</code> is promoted to <code>int</code>.
- Overflow is silent and wraps around (two's complement): <code>Integer.MAX_VALUE + 1</code> → <code>-2147483648</code>. <code>Math.addExact</code>, <code>Math.multiplyExact</code> throw <code>ArithmeticException</code>. <code>b = b + 1</code> doesn't compile (<code>int</code>), <code>b += 1</code> does (hidden cast). <code>long l = 2^53 + 1; double d = l;</code> loses the lowest bit.
- Follow-ups: integer literals are <code>int</code> (<code>3_000_000_000</code> needs <code>L</code>); <code>long timeout = 24 * 60 * 60 * 1000 * 1000;</code> overflows in <code>int</code> first; <code>0.1 + 0.2 != 0.3</code>, so use <code>BigDecimal</code> (or <code>long</code> in cents) for money; <code>5 / 2 == 2</code>, cast one operand to <code>double</code> for a fraction.

<b>Senior extra:</b>

- Safe narrowing: <code>Math.toIntExact(long)</code> throws instead of silently cutting bits (useful when a <code>long</code> count or ID must become an <code>int</code>).
- A classic overflow bug: <code>(low + high) / 2</code> in binary search overflows for big arrays (it was in the JDK until 2006); use <code>low + (high - low) / 2</code> or <code>(low + high) >>> 1</code>.

<b>Follow-ups:</b>

- [ ] Name all 8 primitive types with their sizes in bytes. Which is bigger: <code>float</code> or <code>double</code>?
- [ ] Which one is automatic: widening or narrowing? What does <code>int x = (int) 3_000_000_000L;</code> give, and why?

---

## 1.50 Where does an expression with a post-increment index write?

<b>Question:</b> What does this print, and why?

```java
int[] samples = {10, 20};
int i = 0;
samples[i++] = i;
System.out.println(Arrays.toString(samples));
System.out.println(i);
```

### Lap 1 — <date start="2026-11-24" />

<b>My answer:</b>

> Register is 0.20 and 1 because also it will not first return the value, then it goes.

(Voice typing: read as "The result is <code>[0, 20]</code> and <code>1</code>, because <code>i++</code> first returns the value, then increments.")

<b>Level:</b> 5/10 (Junior+). <code>i</code> = 1 and the meaning of <code>i++</code> are right, but the array is wrong: the evaluation order was missed.

<b>Wrong:</b>

- The array is <code>[1, 20]</code>, not <code>[0, 20]</code>. Java evaluates left to right: first the array and the index (<code>i++</code> gives <code>0</code> and makes <code>i</code> = 1), then the right side, which already reads <code>i</code> as <code>1</code>. So <code>samples[0] = 1</code>.

<b>Missing:</b>

- The rule: in an assignment the left side (array reference, then index) is evaluated before the right side; operands always go left to right.
- With <code>++i</code>: index <code>1</code>, so the array is <code>[10, 1]</code>.
- Code review fix: write it in clear steps.

<b>Repo answer:</b>

- For the assignment, the array reference and the index are evaluated first. <code>i++</code> gives index <code>0</code> and increases <code>i</code> to <code>1</code>. The right side then reads <code>1</code>. Output: <code>[1, 20]</code> and <code>1</code>.
- With <code>++i</code> the index is <code>1</code> and the array is <code>[10, 1]</code>. Tracing the evaluation order in one thread is enough.
- In code review, rewrite it as <code>int slot = i; i++; samples[slot] = i;</code>. The extra name shows which index is kept for the write, so it is easier to check that the last free slot is addressed correctly.

<b>Senior extra:</b>

- Unlike C/C++, where <code>a[i++] = i</code> is undefined behaviour, Java fixes the order: always left to right.
- A classic cousin: <code>int i = 0; i = i++;</code> leaves <code>i</code> at <code>0</code>. The old value is saved, <code>i</code> becomes 1, then the old value is assigned back.

<b>Follow-ups:</b>

- [ ] <code>int i = 0; samples[i++] = i;</code> Which side is evaluated first, and what goes into <code>samples[0]</code>? What changes with <code>++i</code>?

---

## 1.36 Money with BigDecimal: scale, precision and rounding

<b>Question:</b> How do you calculate money correctly with <code>BigDecimal</code>? What are scale and precision, and how are they different? How do you control rounding, and what traps should you watch out for?

### Lap 1 — <date start="2026-11-24" />

<b>My answer:</b>

> big decimal store big numbers and we can do with 2 or 3 digit exact number like if price is 12.44 we store 1244 and when we show use we /10 and when calculating we make them 12.44 and 55.33 then we multiply to 100

<b>Level:</b> 3/10 (Junior). Described a different approach (cents in a <code>long</code>), not how <code>BigDecimal</code> is used; scale, precision and rounding weren't answered.

<b>Wrong:</b>

- <code>BigDecimal</code>'s main job is exact <b>decimal</b> math (no binary error like <code>0.1 + 0.2</code>), not just big numbers.
- Storing <code>1244</code> and converting by hand is the "money in a <code>long</code> as cents" approach. With <code>BigDecimal</code> you keep <code>12.44</code> as it is. And cents → amount is <code>/100</code>, not <code>/10</code>.

<b>Missing:</b>

- Scale = digits after the decimal point; precision = all significant digits. <code>123.45</code>: scale 2, precision 5.
- Rounding is set explicitly: <code>setScale(2, RoundingMode.HALF_UP)</code>, <code>divide(x, 2, RoundingMode.HALF_EVEN)</code>.
- Traps: <code>new BigDecimal(0.1)</code>, <code>divide</code> without rounding throws, results must be assigned (immutable), <code>equals</code> vs <code>compareTo</code>.

<b>Repo answer:</b>

- <code>BigDecimal</code> keeps a decimal number without binary representation error, but rounding rules still have to be given. Scale is where the decimal point is; precision is the number of significant digits. Two places after the point is not the same as two significant digits.
- <code>new BigDecimal("19.90")</code> × <code>new BigDecimal("0.20")</code>, add, then <code>setScale(2, RoundingMode.HALF_UP)</code> → <code>23.88</code>. <code>BigDecimal.ONE.divide(BigDecimal.valueOf(3), 2, RoundingMode.HALF_EVEN)</code> → <code>0.33</code>.
- <code>new BigDecimal(0.1)</code> captures the already inexact <code>double</code>; the <code>String</code> constructor keeps the written decimal, and <code>BigDecimal.valueOf(0.1)</code> uses the double's string form. <code>divide</code> without rounding throws <code>ArithmeticException</code> when the exact result never ends (1/3). Methods return a new object: ignoring the result of <code>amount.setScale(...)</code> is a bug.
- <code>1.0</code> and <code>1.00</code> are equal by <code>compareTo</code> but not by <code>equals</code> (it checks the scale), which matters for <code>HashSet</code> and <code>HashMap</code> keys; normalising must be part of the business contract. Rounding after every step or only the total is a business decision too, and can change the sum.

<b>Senior extra:</b>

- Your idea is how <code>BigDecimal</code> works inside: an unscaled integer plus a scale (<code>12.44</code> = <code>1244</code> × 10⁻²). That's why you don't multiply by 100 yourself.
- Cents in a <code>long</code> is a real alternative (fast, common in payments), but then minor units per currency are your job: JPY has 0 decimals, KWD has 3. In the DB: <code>NUMERIC(19, 4)</code> in PostgreSQL ↔ <code>BigDecimal</code> with <code>@Column(precision = 19, scale = 4)</code>.

<b>Follow-ups:</b>

- [ ] <code>123.45</code>: what are its scale and precision? What happens with <code>BigDecimal.ONE.divide(BigDecimal.valueOf(3))</code>, and how do you fix it?
- [ ] <code>new BigDecimal("1.0").equals(new BigDecimal("1.00"))</code> vs <code>compareTo</code>: what does each give, and why does it matter for a <code>HashSet</code>?

---

## 1.11 Autoboxing and unboxing: wrapper classes and their traps

<b>Question:</b> What are autoboxing and unboxing, and what does the compiler turn them into? What is the <code>Integer</code> cache? What are the common traps with wrapper classes?

### Lap 1 — <date start="2026-11-24" />

<b>My answer:</b>

> autoboxing - int->long making bigger type<br />unboxing -> long->int needs explicit casting to type, will raise compile time error, loss value might be<br /><br />Integer has cache just like StringPool. it has from -128 to 127, all the object with this value other than new keyword will be cached

<b>Level:</b> 3/10 (Junior). The cache range is right this time (in 1.26 it was -127…128), but autoboxing and unboxing were mixed up with widening and narrowing, and the traps weren't answered.

<b>Wrong:</b>

- <code>int → long</code> is <b>widening</b>, <code>long → int</code> is <b>narrowing</b> (see 1.26). Autoboxing is primitive → wrapper (<code>int → Integer</code>); unboxing is wrapper → primitive (<code>Integer → int</code>). Neither needs a cast.

<b>Missing:</b>

- What the compiler writes: <code>Integer a = 10;</code> → <code>Integer.valueOf(10)</code>; <code>int b = a;</code> → <code>a.intValue()</code>.
- Traps: <code>==</code> compares references (<code>true</code> inside the cache, usually <code>false</code> outside), NPE when unboxing <code>null</code>, hidden objects in loops.
- Other wrappers have caches too: <code>Byte</code>, <code>Short</code>, <code>Character</code>, <code>Long</code>, <code>Boolean</code>.

<b>Repo answer:</b>

- Each primitive has a wrapper class: <code>int</code> → <code>Integer</code>, <code>long</code> → <code>Long</code>, <code>boolean</code> → <code>Boolean</code>, and so on. Since Java 5 the compiler converts automatically.
- Autoboxing: primitive → object, <code>Integer a = 10;</code> compiles to <code>Integer.valueOf(10)</code>. Unboxing: object → primitive, <code>int b = a;</code> compiles to <code>a.intValue()</code>.
- <code>Integer.valueOf()</code> caches objects from -128 to 127 (the upper bound can be raised with a JVM option). <code>Byte</code>, <code>Short</code>, <code>Character</code>, <code>Long</code> and <code>Boolean</code> have caches too. So <code>==</code> on wrappers can be <code>true</code> inside the cache and <code>false</code> outside it.
- Traps: (1) <code>==</code> compares references, not values: use <code>equals()</code> or compare primitives; (2) unboxing <code>null</code> throws <code>NullPointerException</code>; (3) hidden allocations in loops add GC load: use primitives in hot code.
- <code>Integer a = 100, b = 100;</code> → <code>a == b</code> is <code>true</code> (both from the cache). <code>Integer c = 200, d = 200;</code> → <code>c == d</code> is usually <code>false</code> (outside the required cache it isn't guaranteed). <code>Integer e = null; int f = e;</code> → NPE.

<b>Senior extra:</b>

- Effective Java item 6: <code>Long sum = 0L; for (long i = 0; i < n; i++) sum += i;</code> creates a new <code>Long</code> on almost every step; <code>long sum</code> is many times faster.
- <code>new Integer(5)</code> is deprecated since Java 9 and marked for removal since Java 16: wrappers are value-based classes, so don't rely on their identity (<code>==</code>, <code>synchronized</code> on them).

<b>Follow-ups:</b>

- [ ] What does the compiler turn <code>Integer a = 10;</code> and <code>int b = a;</code> into? How is that different from widening <code>int → long</code>?
- [ ] <code>Integer c = 200, d = 200;</code> What does <code>c == d</code> print, and why? What happens with <code>Integer e = null; int f = e;</code>?

---

## 1.25 StringBuilder, StringBuffer and string concatenation

<b>Question:</b> What's the difference between <code>StringBuilder</code> and <code>StringBuffer</code>? When is <code>+</code> fine, and when should you use <code>StringBuilder</code> instead? Why is <code>result += part</code> inside a loop a problem?

### Lap 1 — <date start="2026-11-24" />

<b>My answer:</b>

> StringBuilder-is used as mutable string. it by default preferred to be used<br />StringBuffer- is thread safe verstion of StringBuilder, i sused when we need thread safety, but is has its costs with adding thread safety, it uses more memory and cpu usage<br />when we do result += part in loop is type of result is String new String is created every time, so unnecessary garbage, so StringBuilder preferred

<b>Level:</b> 6/10 (Junior+). All three main points are right; when <code>+</code> is fine and the real cost of the loop were missing.

<b>Wrong:</b>

- The cost of <code>StringBuffer</code> is locking (every method is <code>synchronized</code>), not extra memory.

<b>Missing:</b>

- When <code>+</code> is fine: inside one expression the compiler builds the string efficiently (since Java 9 through <code>invokedynamic</code> and <code>StringConcatFactory</code>).
- The loop cost is time, not only garbage: each step copies the whole string so far, so it is O(n²).
- <code>StringBuffer</code> exists since Java 1.0; <code>StringBuilder</code> came in Java 5 as its non-synchronized replacement. Sharing one buffer between threads is rarely good design.

<b>Repo answer:</b>

- <code>String</code> is immutable, so every concatenation makes a new object.
- <code>+</code> inside one expression: the compiler turns it into efficient building (since Java 9 via <code>invokedynamic</code> and <code>StringConcatFactory</code>); readable and not slower. The problem is <code>+</code> in a loop: every iteration makes a new intermediate object and copies the string again, O(n²) in total. In a loop use only <code>StringBuilder</code>.
- <code>StringBuilder</code>: a mutable character buffer; <code>append</code>, <code>insert</code>, <code>delete</code> work in place, no copies. Not synchronized: the standard choice for single-threaded code (99% of cases).
- <code>StringBuffer</code>: the same API, but all methods are <code>synchronized</code>. Thread-safe, but pays with locks. Rarely needed: sharing one text buffer between threads is almost always a doubtful idea. It exists since Java 1.0; <code>StringBuilder</code> came in Java 5 as its non-synchronized replacement.
- JIT follow-up: the JIT can optimise concatenation (escape analysis may remove allocations), but don't rely on it. Interview rule: one expression → <code>+</code>; a loop or conditional building → <code>StringBuilder</code>; <code>StringBuffer</code> only if the buffer is shared between threads on purpose.

<b>Senior extra:</b>

- <code>new StringBuilder()</code> starts with capacity 16 and grows by copying its array; pass the expected size when you know it. For joining with a separator use <code>String.join</code>, <code>StringJoiner</code> or <code>Collectors.joining()</code>.
- Logging: <code>log.debug("user=" + user)</code> builds the string even when debug is off; use placeholders: <code>log.debug("user={}", user)</code>.

<b>Follow-ups:</b>

- [ ] Why is <code>result += part</code> in a loop O(n²), not just extra garbage? When is <code>+</code> completely fine?
- [ ] What exactly does <code>StringBuffer</code> pay for its thread safety, and why is it rarely needed?

---

## 1.37 Why isn't String.length() always the number of characters on screen?

<b>Question:</b> What does <code>"A😀".length()</code> return? Why isn't <code>String.length()</code> always the number of characters the user sees on the screen?

### Lap 1 — <date start="2026-11-24" />

<b>My answer:</b>

> 1<br /><br />because in ascii there is no momory  for emojies

<b>Level:</b> 1/10 (not there yet). Felt that the emoji is special, but the number and the reason are wrong.

<b>Wrong:</b>

- <code>"A😀".length()</code> is <code>3</code>, not <code>1</code>.
- Java strings aren't ASCII. A <code>String</code> is a sequence of UTF-16 <code>char</code>s. The emoji is outside the Basic Multilingual Plane, so it takes two <code>char</code>s (a surrogate pair). Emojis are fully supported; they just count as 2.

<b>Missing:</b>

- Three different counts: <code>char</code>s (<code>length()</code> = 3), code points (<code>codePointCount()</code> = 2), and what the user sees (graphemes: one visible symbol can be several code points).
- Tools: <code>codePointCount()</code>, <code>codePoints()</code>, <code>offsetByCodePoints()</code>; <code>substring()</code> can cut a surrogate pair in half.
- Bytes are yet another count: UTF-8 is not <code>char</code>s; always pass <code>StandardCharsets.UTF_8</code>.

<b>Repo answer:</b>

- <code>String</code> uses UTF-16: <code>length()</code> counts <code>char</code> code units, not user-visible characters. A character outside the Basic Multilingual Plane takes a surrogate pair, two <code>char</code>s. One more level is graphemes: a letter with a combining mark or an emoji sequence can contain several code points, but the user sees one character.
- <code>"A😀"</code> (A and an emoji): <code>length()</code> → <code>3</code>, <code>codePointCount(0, s.length())</code> → <code>2</code>; <code>codePoints()</code> walks real code points.
- <code>substring(1, 2)</code> here cuts half of the surrogate pair. <code>offsetByCodePoints</code> moves by code points; for user-visible boundaries use text segmentation tools (their behaviour depends on the Unicode version and product rules). <code>chars()</code> is a stream of code units, <code>codePoints()</code> a stream of code points.
- File or HTTP encoding is a separate task: UTF-8 bytes are neither <code>char</code>s nor code points. Pass <code>StandardCharsets.UTF_8</code> when converting <code>String ↔ byte[]</code>. A common mistake: limiting a field to "20 characters" with <code>length()</code> without agreeing what the UI, server and DB count. Strings that look the same can be different Unicode sequences, so comparing them needs an explicit normalisation.

<b>Senior extra:</b>

- <code>"A😀"</code> in UTF-8 is 5 bytes (A = 1, the emoji = 4). The family emoji 👨‍👩‍👧 is one visible symbol, 5 code points (3 people + 2 joiners) and 8 <code>char</code>s.
- Your stack: <code>@Size(max = 20)</code> counts <code>length()</code> (<code>char</code>s), while PostgreSQL <code>VARCHAR(20)</code> counts characters (code points), so the same text can pass one check and fail the other. In MySQL, the old <code>utf8</code> can't store emojis at all; you need <code>utf8mb4</code>.
- Since Java 9 a <code>String</code> may be stored as Latin-1 bytes inside (compact strings), but <code>length()</code> still counts UTF-16 <code>char</code>s.

<b>Follow-ups:</b>

- [ ] <code>"A😀"</code>: what do <code>length()</code>, <code>codePointCount()</code> and the UTF-8 byte count give, and why are they different?
- [ ] A form says "max 20 characters". Why can <code>length()</code>, the DB and the UI disagree, and what do you agree on?

---

## 1.21 Comparable and Comparator

<b>Question:</b> What's the difference between <code>Comparable</code> and <code>Comparator</code>? When would you use each one? What rules must <code>compareTo</code> follow, and what are the common mistakes when writing it?

### Lap 1 — <date start="2026-11-24" />

<b>My answer:</b>

> So what is the difference between comparable and comparator? So comparable is interface, comparator is class, and by default it's suggested to use comparable interface because and implementing comparator method, and it tells comparator, like when using iterator, its comparator can work according to your rules and plan. Comparator can be used for specific cases. Maybe you want this specific part to be compared like this, and compared to rules, I don't know what rules it has, and common mistakes, I don't know what common mistakes

<b>Level:</b> 2/10 (not there yet). Right feeling that <code>Comparable</code> is the default and <code>Comparator</code> is for special cases, but <code>Comparator</code> is called a class, and the rules and mistakes weren't answered.

<b>Wrong:</b>

- <code>Comparator</code> is an interface too (<code>java.util</code>, a functional interface), not a class. <code>Comparable</code> is in <code>java.lang</code>.
- It has nothing to do with <code>Iterator</code>.

<b>Missing:</b>

- Where the logic lives: <code>Comparable</code> = one natural order inside the class (<code>compareTo(T o)</code>); <code>Comparator</code> = an outside strategy, as many as you want (<code>compare(T a, T b)</code>). Both return negative, zero or positive.
- Where they are used: <code>sort</code>, <code>TreeSet</code>, <code>TreeMap</code>, <code>stream().sorted()</code>; factories <code>comparing</code>, <code>comparingInt</code>, <code>thenComparing</code>, <code>reversed</code>.
- The contract (antisymmetric, transitive, consistent with <code>equals</code>) and the mistakes (<code>a.age - b.age</code> overflow, <code>TreeSet</code> losing elements).

<b>Repo answer:</b>

- Both interfaces define an order; the difference is where the comparison logic lives.
- <code>Comparable<T></code>: the natural order, built into the class. One <code>compareTo</code> method, so one order: <code>String</code> sorts alphabetically, <code>Integer</code> ascending. <code>Collections.sort(list)</code> without a comparator needs the elements to implement <code>Comparable</code>.
- <code>Comparator<T></code>: an external comparison strategy; you can have as many as you like (by name, by date, by length). Passed to <code>sort</code>, <code>TreeMap</code>, <code>TreeSet</code>, <code>stream().sorted()</code>. Factories: <code>Comparator.comparing</code>, <code>comparingInt</code>, <code>thenComparing</code>, <code>reversed</code>. E.g. <code>users.sort(Comparator.comparing(User::name).thenComparingInt(User::age))</code>; <code>users.sort(Comparator.comparingInt(User::age).reversed())</code>.
- <code>compareTo</code> contract: (1) antisymmetry: the sign of <code>a.compareTo(b)</code> is the opposite of <code>b.compareTo(a)</code>; (2) transitivity: <code>a < b</code> and <code>b < c</code> means <code>a < c</code>; (3) if <code>a.compareTo(b) == 0</code>, <code>a</code> and <code>b</code> compare the same way with any third element; (4) consistency with <code>equals</code> (recommended): <code>compareTo == 0</code> exactly when <code>equals</code> is true.
- Mistakes: <code>return a.age - b.age;</code> overflows for big differences, use <code>Integer.compare</code> or <code>comparingInt</code>. Not consistent with <code>equals</code>: <code>TreeSet</code>/<code>TreeMap</code> use only <code>compareTo</code> and treat a zero result as the same element, so one of two non-equal objects silently disappears. Broken transitivity gives unpredictable sorting and even <code>IllegalArgumentException: Comparison method violates its general contract</code> in <code>Arrays.sort</code>.

<b>Senior extra:</b>

- A link to 1.36: <code>BigDecimal</code>'s <code>compareTo</code> isn't consistent with <code>equals</code>. Add <code>1.0</code> and <code>1.00</code>: a <code>TreeSet</code> keeps one, a <code>HashSet</code> keeps both.
- Use a <code>Comparator</code> when you can't change the class (a library type) or need several orders. <code>Comparator.comparing(User::name)</code> throws NPE on a <code>null</code> name; use <code>Comparator.comparing(User::name, Comparator.nullsLast(Comparator.naturalOrder()))</code>.

<b>Follow-ups:</b>

- [ ] Are <code>Comparable</code> and <code>Comparator</code> classes or interfaces? Which method does each have, and where does the comparison logic live?
- [ ] Why is <code>return a.age - b.age;</code> a bug? What happens in a <code>TreeSet</code> if <code>compareTo</code> returns 0 for two objects that aren't equal?

---

## 1.33 Date/Time API (java.time): LocalDateTime, Instant, Duration and Period

<b>Question:</b> Which classes in <code>java.time</code> would you use for a birthday, a meeting in a specific city, and a timestamp you store in the database? What's the difference between <code>Duration</code> and <code>Period</code>? Why don't we use <code>Date</code> and <code>SimpleDateFormat</code> in new code?

### Lap 1 — <date start="2026-11-24" />

<b>My answer:</b>

> For birthday, I would use datetime class, and for specificity, datetime with local like time zone, maybe local time zone. Timestamp you store in the database. I would use local date time. What's the difference between duration and period? Duration is like, maybe we can say 1 hour or 1 week. This operation happens for 1 hour or 1 week. And period, we can say I don't know, they look the same. So why don't we use date? Date is very overall type, so use specific types.

<b>Level:</b> 2/10 (not there yet). The meeting needs a time zone (right idea), but the birthday and DB types are wrong, <code>Duration</code>/<code>Period</code> weren't told apart, and the <code>Date</code> problems weren't named.

<b>Wrong:</b>

- Birthday: <code>LocalDate</code> (date only, no time, no zone), not a date-time.
- DB timestamp: <code>Instant</code> or <code>OffsetDateTime</code> in UTC, not <code>LocalDateTime</code>. <code>LocalDateTime</code> has no zone, so it is not a moment in time. "Local" in <code>java.time</code> means "no zone", not "my local zone".
- <code>Duration</code> and <code>Period</code> are different: <code>Duration</code> is machine time in seconds and nanoseconds (1 hour, 250 ms); <code>Period</code> is calendar time in years, months and days, used with <code>LocalDate</code>. "+1 month" is not "+30 days".

<b>Missing:</b>

- Meeting in a city: <code>ZonedDateTime</code> with <code>ZoneId.of("Europe/Berlin")</code> (handles daylight saving).
- Why not <code>Date</code>: mutable (<code>setTime</code>), awkward API (year from 1900, months from 0). <code>SimpleDateFormat</code> isn't thread-safe; <code>DateTimeFormatter</code> is.
- All <code>java.time</code> value types are immutable and thread-safe.

<b>Repo answer:</b>

- <code>java.time</code> (Java 8, JSR-310): the main value types (<code>Instant</code>, <code>LocalDate</code>, <code>Duration</code>, …) are immutable and thread-safe, and method names are consistent (<code>plus</code>, <code>minus</code>, <code>of</code>, <code>parse</code>, <code>format</code>).
- Pick by what you model: <code>LocalDate</code> = date without time or zone (birthday, deadline); <code>LocalTime</code> = time without date or zone (alarm at 7:30); <code>LocalDateTime</code> = date and time without zone ("meeting on 1 Aug at 15:00", but without a place it isn't a moment); <code>ZonedDateTime</code> = date, time and time zone with DST rules, a full moment in a zone; <code>OffsetDateTime</code> = the same with a fixed offset (<code>+03:00</code>) and no DST rules, a typical choice for the DB; <code>Instant</code> = machine timestamp, seconds and nanoseconds from the UTC epoch, the best format to store and compare moments.
- <code>Duration</code>: machine interval in seconds and nanoseconds, for <code>Instant</code>, <code>LocalDateTime</code>, <code>ZonedDateTime</code>. <code>Period</code>: human interval in years, months and days, for <code>LocalDate</code>, follows the calendar.
- E.g. <code>Period.between(birthday, today)</code> for age; <code>ZonedDateTime.of(LocalDateTime.of(2026, 8, 1, 15, 0), ZoneId.of("Europe/Berlin"))</code>; <code>Duration.between(Instant.now(), meeting.toInstant())</code>; <code>DateTimeFormatter.ofPattern("dd.MM.yyyy")</code> is immutable and thread-safe.
- Why not old types: only some <code>Date</code> constructors and methods are formally deprecated, but new code doesn't use them. <code>Date</code> is mutable (<code>setTime</code>), awkward (year counted from 1900, months from 0) and basically an <code>Instant</code> with a terrible API. <code>SimpleDateFormat</code> is <b>not thread-safe</b>: it holds a mutable <code>Calendar</code>, so concurrent <code>parse()</code> gives <code>NumberFormatException</code>, strange dates or silently broken data. Classic production bug: <code>private static final SimpleDateFormat FMT</code> in a multi-threaded service (once fixed with <code>ThreadLocal</code>, now with <code>DateTimeFormatter</code>). <code>Calendar</code> is bulky, mutable, with the same zero-based months.
- Follow-ups: store and pass between systems as <code>Instant</code>/<code>OffsetDateTime</code> (UTC), convert to the user's zone at the edge. Legacy bridge: <code>date.toInstant()</code>, <code>Date.from(instant)</code>, <code>calendar.toInstant()</code>, then <code>LocalDateTime.ofInstant(instant, zoneId)</code>. <code>LocalDateTime</code> can't be compared with <code>Instant</code> directly: without a zone it isn't a moment.

<b>Senior extra:</b>

- PostgreSQL: <code>timestamptz</code> ↔ <code>Instant</code>/<code>OffsetDateTime</code> (it stores UTC, not the zone itself); <code>timestamp</code> without time zone ↔ <code>LocalDateTime</code>. With Hibernate, set <code>hibernate.jdbc.time_zone=UTC</code>.
- Don't call <code>Instant.now()</code> or <code>LocalDate.now()</code> directly in services: inject a <code>Clock</code>, so tests can use <code>Clock.fixed(...)</code>.

<b>Follow-ups:</b>

- [ ] Which <code>java.time</code> type for a birthday, a meeting in Berlin, and a timestamp in the DB? Why is <code>LocalDateTime</code> wrong for the timestamp?
- [ ] <code>Duration</code> or <code>Period</code> for "+1 month on a <code>LocalDate</code>" and for "the request took 250 ms"? Why is a <code>static</code> <code>SimpleDateFormat</code> dangerous?

---

## 1.51 Can you shift elements inside the same array with System.arraycopy?

<b>Question:</b> What does this print, and why?

```java
int[] ids = {2, 4, 6, 8};
System.arraycopy(ids, 0, ids, 1, 3);
System.out.println(Arrays.toString(ids));
```

### Lap 1 — <date start="2026-11-24" />

<b>My answer:</b>

> It will be 4 and 6 because it will copy these two IDs, so IDs itself will change. 0 means start new array 0's index, and 1-3 means old arrays from 1 including to 3 excluding items.

<b>Level:</b> 1/10 (not there yet). Right that <code>ids</code> itself changes, but the parameters were misread, so the output is wrong.

<b>Wrong:</b>

- The output is <code>[2, 2, 4, 6]</code>.
- The signature is <code>arraycopy(src, srcPos, dest, destPos, length)</code>: copy <b>3</b> elements from <code>ids</code> starting at index <b>0</b> into <code>ids</code> starting at index <b>1</b>. The last two numbers are a position and a length, not a <code>[from, to)</code> range like <code>substring</code>.

<b>Missing:</b>

- Overlap is safe: <code>arraycopy</code> works as if the values were first copied to a temporary array, so it reads <code>2, 4, 6</code> before overwriting.
- A simple left-to-right loop would give <code>[2, 2, 2, 2]</code>; to shift right by hand, copy from the end.
- Arrays of references: copying <code>Object[] {"ok", 7}</code> into a <code>String[2]</code> throws <code>ArrayStoreException</code> halfway and leaves a half-changed array.

<b>Repo answer:</b>

- <code>System.arraycopy(ids, 0, ids, 1, 3)</code> on <code>{2, 4, 6, 8}</code> gives <code>[2, 2, 4, 6]</code>.
- When the ranges overlap, the result is as if the values were first saved to a temporary copy. A simple left-to-right loop would read cells it has already overwritten and leave four twos. When shifting right by hand, copy from the end. With <code>arraycopy</code> you don't need to choose the direction.
- Reference arrays have a separate trap: copy <code>Object[] {"ok", 7}</code> into <code>String[2]</code>, and the first element is written but the second throws <code>ArrayStoreException</code>. The caller already sees a partly changed array. If the update must succeed as a whole, prepare a separate array and hand it over only after the copy succeeded.

<b>Senior extra:</b>

- This is how <code>ArrayList.add(index, e)</code> and <code>remove(index)</code> shift elements inside (<code>System.arraycopy</code>), which is why inserting or removing in the middle is O(n).
- <code>arraycopy</code> is a shallow copy (see 1.30): for an object array it copies references, not the objects. To get a new array, use <code>Arrays.copyOf</code> or <code>Arrays.copyOfRange</code>.

<b>Follow-ups:</b>

- [ ] What are the five parameters of <code>System.arraycopy</code>, in order? What does <code>arraycopy(ids, 0, ids, 1, 3)</code> give for <code>{2, 4, 6, 8}</code>?
- [ ] Why would a simple left-to-right loop give <code>[2, 2, 2, 2]</code>, and how do you shift right by hand?

---

## 1.12 Generics: type erasure and wildcards (PECS)

<b>Question:</b> What is type erasure, and what can't you do because of it? Why isn't <code>List<String></code> a subtype of <code>List<Object></code>? What do <code>? extends T</code> and <code>? super T</code> mean, and what is the PECS rule?

### Lap 1 — <date start="2026-11-24" />

<b>My answer:</b>

> it is backward compatability, old java codes did not have generics and only had Object as parameter<br />then new java introduced generics so list and collections can work with paramenter types as pecs rule not broken.<br />beasuse if List\<String> can work as List\<Object> list might accept idk<br />? extends T mean collection can work with all the subtypes of T and be only read mean only get<br />and ? super T mean all the supertypes of T, can only write to collection type of T

<b>Level:</b> 4/10 (Junior). The reason for erasure (backward compatibility) and the basic meaning of both wildcards are right, but what erasure does, its limits and the PECS name are missing.

<b>Wrong:</b>

- <code>? extends T</code> isn't fully read-only: you can't add (except <code>null</code>), but <code>clear()</code> and <code>remove()</code> still work.
- PECS has nothing to do with erasure. Erasure is for compatibility with pre-Java 5 code; PECS is a rule for choosing wildcards.

<b>Missing:</b>

- What erasure does: the compiler checks the type arguments, then replaces them with <code>Object</code> (or the bound) and inserts casts. At runtime an <code>ArrayList</code> doesn't know its <code><String></code>.
- Limits: <code>List<String></code> and <code>List<Integer></code> are one class at runtime; no <code>instanceof List<String></code>, no <code>new T()</code>, no <code>new T[10]</code>, no <code>List<int></code>.
- Invariance, finished: otherwise you could put an <code>Integer</code> into a list of strings through the <code>List<Object></code> reference. Arrays are covariant and pay with <code>ArrayStoreException</code> (see 1.51).
- <code>? super T</code>: you can read only as <code>Object</code>. PECS = Producer Extends, Consumer Super.

<b>Repo answer:</b>

- Generics let you parameterise classes, interfaces and methods with types: type safety at compile time and no explicit casts (<code>List<String></code> instead of a raw <code>List</code>).
- Type erasure: type parameters are checked mostly at compile time. In JVM descriptors they are replaced by their erasure (<code>Object</code> or the leftmost upper bound), casts and, if needed, bridge methods are inserted. <code>Signature</code> metadata may keep declared generic types for reflection, but an <code>ArrayList</code> object doesn't store its own <code>String</code> argument. So: at runtime <code>List<String></code> and <code>List<Integer></code> are the same class, <code>instanceof List<String></code> is impossible; you can't create instances or arrays of a type parameter (<code>new T()</code>, <code>new T[10]</code>); primitives can't be type arguments (<code>List<int></code>).
- Invariance: <code>List<String></code> is <b>not</b> a subtype of <code>List<Object></code>, even though <code>String</code> is a subtype of <code>Object</code>. Otherwise you could add an <code>Integer</code> to a list of strings through a <code>List<Object></code> reference. That's what wildcards are for. Arrays are covariant (<code>String[]</code> is an <code>Object[]</code>) and pay with <code>ArrayStoreException</code> at runtime.
- Bounded types: <code><T extends Comparable<T>></code> requires <code>T</code> to implement the interface; <code>Collections.sort</code> uses the more flexible <code><T extends Comparable<? super T>></code>, so a type can inherit comparison from a common parent. Several bounds: <code><T extends Number & Comparable<T>></code>.
- <code>? extends T</code>: <code>T</code> or a subtype. You read elements as <code>T</code>, but can't safely add a <code>T</code> (except <code>null</code>, if the implementation allows). Not a read-only type: <code>clear()</code> and removal may still work. <code>? super T</code>: <code>T</code> or a supertype. You can add <code>T</code> elements, but read only as <code>Object</code>.
- PECS (Producer Extends, Consumer Super): a parameter you read from (producer) uses <code>extends</code>; one you write to (consumer) uses <code>super</code>. E.g. <code>copy(List<? super Number> dest, List<? extends Number> src)</code>; JDK: <code>Collections.copy(List<? super T> dest, List<? extends T> src)</code>.

<b>Senior extra:</b>

- Erasure in your stack: <code>objectMapper.readValue(json, List.class)</code> gives a <code>List<LinkedHashMap></code>, not <code>List<User></code>. Use <code>new TypeReference<List<User>>() {}</code> (Jackson) or <code>ParameterizedTypeReference</code> (Spring <code>RestTemplate</code>/<code>WebClient</code>): the anonymous subclass keeps the full generic type in its class signature.

<b>Follow-ups:</b>

- [ ] What does the compiler do to <code>List<String></code> during erasure? Name three things you can't do because of it.
- [ ] Why would <code>List<Object> objs = strings;</code> break type safety? What does PECS stand for, and which wildcard goes on <code>src</code> and <code>dest</code> in <code>Collections.copy</code>?

---

## 1.38 Generic method or wildcard, and capture conversion

<b>Question:</b> When do you need a generic method <code><T></code>, and when is a wildcard like <code>List<?></code> enough? Why doesn't this compile, and how do you fix it without changing the method's signature?

```java
static void swapFirstTwo(List<?> list) {
    Object first = list.get(0);
    list.set(0, list.get(1));
    list.set(1, first);
}
```

### Lap 1 — <date start="2026-11-24" />

<b>My answer:</b>

> idk

<b>Level:</b> 0/10 (not there yet). No answer.

<b>Wrong:</b> no answer given.

<b>Missing:</b>

- A wildcard is "some unknown type" in one place; <code><T></code> gives the type a name, so you can link several places (source and target, a parameter and the return type).
- Why it doesn't compile: <code>List<?></code> is not <code>List<Object></code>. You can't put an <code>Object</code> into a list of an unknown type, and the compiler doesn't even know that <code>list.get(1)</code> and <code>list.set(0, ...)</code> use the same unknown type.
- The fix: a private helper <code><T> void swapCaptured(List<T> list)</code>; the public method keeps <code>List<?></code> and just calls it (capture conversion).

<b>Repo answer:</b>

- A wildcard describes an unknown type; a type parameter lets you link several positions of one signature. A method that only prints a collection needs just <code>Collection<?></code>. For copying, the source and the target must agree through one <code>T</code>: <code>static <T> void appendAll(List<? super T> target, List<? extends T> source)</code>.
- <code>List<?></code> doesn't mean <code>List<Object></code>: you can't add an arbitrary object to a list of an unknown type. But the compiler can give the unknown type a temporary name: it captures the wildcard. So the swap is delegated to a helper: <code>swapFirstTwo(List<?> list) { swapCaptured(list); }</code> and <code>private static <T> void swapCaptured(List<T> list) { T first = list.get(0); list.set(0, list.get(1)); list.set(1, first); }</code>.
- The helper keeps the same unknown type for reading and writing. <code>List<?></code> doesn't forbid changing the list; it forbids putting in a value of the unknown type from outside. The list can still throw <code>UnsupportedOperationException</code>, and a short list needs index checks: generics don't check the collection's state or mutability.
- Common mistake: replacing every wildcard with <code>Object</code> or adding <code>@SuppressWarnings</code> without understanding how the types are linked. If a type is used in only one position and isn't part of the return value, a wildcard is often simpler.

<b>Senior extra:</b>

- Effective Java item 31: if a type parameter appears only once in a method declaration, replace it with a wildcard. The public API stays simple, and the private <code><T></code> helper does the work.
- The compiler error shows <code>capture#1 of ?</code>: that is the name capture conversion gives the unknown type.
- The JDK's own <code>Collections.swap(List<?> list, int i, int j)</code> has the same public signature (inside it uses a raw <code>List</code> with <code>@SuppressWarnings</code>).

<b>Follow-ups:</b>

- [ ] Why can't you call <code>list.set(1, first)</code> on a <code>List<?></code>, and how does a private <code><T></code> helper fix <code>swapFirstTwo</code>?
- [ ] A type appears in only one place in a method signature: wildcard or <code><T></code>? When do you really need <code><T></code>?

---

## ⏸ Paused — <date start="2026-11-24" />

Lap 1 paused after 1.38 to move on to chapter 2 (Collections). 30 of 54 done; 24 not asked yet. Next in file order: 1.39 (heap pollution and raw types), then the rest of generics, exceptions, functional Java and streams, and platform topics. The end-of-chapter review (all mistakes and open follow-ups above) runs after the last question.
