36 questions. Source: <code>collections.md</code>. Heading numbers are the repo's question IDs; questions are asked in file order. Every entry uses the short style: Level (a score: 0–2 not there yet, 3–4 Junior, 5–6 Junior+, 7 Middle, 8 Middle+, 9–10 Senior), Wrong, Missing, Repo answer, Senior extra, at most 2 follow-ups. Mistakes and follow-ups are reviewed at the end of the chapter.

---

## 2.4 The Java Collections Framework hierarchy

<b>Question:</b> What does the Collections Framework hierarchy look like? What are the main interfaces, what is each one for, and where does <code>Map</code> fit in?

### Lap 1 — <date start="2026-11-24" />

<b>My answer:</b>

> intelligence hierarchy that is iterable. There is map, there is set, and there is queue. Yes, I don't know, there is queue. And I have the map, but map doesn't in sometimes leaving conditions hierarchy because it doesn't implement iterable. The idea of conditions is they work on one item by one item. What map is clearly here. So the map lives in its own world. And we must use list for dynamic arrays and set for the unique items of list, and we use queue outside for FIFO or LIFO nodes. And yes.

<b>Level:</b> 4/10 (Junior). <code>Iterable</code> on top and <code>Map</code> as a separate branch are right, and so is the reason (one element at a time vs. key-value pairs). But <code>Collection</code>, every implementation and the sub-interfaces were missing.

<b>Wrong:</b>

- The three branches are <code>List</code>, <code>Set</code> and <code>Queue</code> (you said "map, set, queue" first). Likely a slip, since you put <code>Map</code> in its own world later.
- <code>List</code> isn't "dynamic arrays". It's any ordered collection with index access that allows duplicates. <code>ArrayList</code> is the dynamic array, and <code>LinkedList</code> is a <code>List</code> too.
- <code>Queue</code> is FIFO (or by priority in <code>PriorityQueue</code>). LIFO and work at both ends are <code>Deque</code> (<code>ArrayDeque</code>).

<b>Missing:</b>

- <code>Collection</code>: the interface between <code>Iterable</code> and <code>List</code>/<code>Set</code>/<code>Queue</code>.
- Implementations: <code>ArrayList</code>, <code>LinkedList</code> · <code>HashSet</code>, <code>LinkedHashSet</code>, <code>TreeSet</code> · <code>ArrayDeque</code>, <code>PriorityQueue</code> · <code>HashMap</code>, <code>LinkedHashMap</code>, <code>TreeMap</code>, <code>ConcurrentHashMap</code>.
- How to loop over a <code>Map</code>: <code>keySet()</code>, <code>values()</code> and <code>entrySet()</code> return a <code>Set</code>/<code>Collection</code>, so for-each works on them.
- Sub-interfaces: <code>Deque</code> and <code>BlockingQueue</code> under <code>Queue</code>; <code>SortedMap</code>/<code>NavigableMap</code> and <code>ConcurrentMap</code> under <code>Map</code>.

<b>Repo answer:</b>

- Two roots: <code>Collection</code> (which extends <code>Iterable</code>, so every collection works in for-each) and <code>Map</code>.
- <code>List</code>: ordered, index access, duplicates allowed. <code>ArrayList</code>, <code>LinkedList</code>, <code>Vector</code>.
- <code>Set</code>: unique elements. <code>HashSet</code> (built on <code>HashMap</code>), <code>TreeSet</code> (red-black tree), <code>LinkedHashSet</code>.
- <code>Queue</code>/<code>Deque</code>: FIFO/LIFO. <code>ArrayDeque</code>, <code>LinkedList</code>, <code>PriorityQueue</code>.
- <code>Map</code>: key-value, unique keys. <code>HashMap</code>, <code>TreeMap</code>, <code>LinkedHashMap</code>, <code>ConcurrentHashMap</code>.
- <code>Map</code> does not extend <code>Collection</code>, but its views (<code>keySet()</code>, <code>values()</code>, <code>entrySet()</code>) let you loop over it.
- Extensions: <code>SortedMap</code>/<code>NavigableMap</code> (<code>TreeMap</code>), <code>ConcurrentMap</code> (<code>ConcurrentHashMap</code>), <code>Deque</code>, <code>BlockingQueue</code> (producer-consumer). Abstract classes such as <code>AbstractList</code> and <code>AbstractMap</code> sit between interfaces and classes. Just mention them.

<b>Senior extra:</b>

- Why <code>Map</code> isn't a <code>Collection</code>: <code>add(E)</code> has no meaning for a pair, and lookup by key doesn't fit the <code>Collection</code> contract. The designers kept it separate on purpose.
- Java 21 added <code>SequencedCollection</code>/<code>SequencedMap</code> in the middle of the hierarchy (question 2.29).

<b>Reviews:</b>

- <date start="2026-12-02" /> end-of-chapter re-ask: 5/10 (Junior+). The three old mistakes are gone (List/Set/Queue as the three branches, <code>ArrayList</code> as the dynamic array, <code>Queue</code> = FIFO), and <code>Collection</code> was named. New mistakes: said <code>Map</code> is not part of the Collections Framework (it is, it just doesn't extend <code>Collection</code>), that you can't loop over a <code>Map</code> (you can, through <code>keySet()</code>/<code>values()</code>/<code>entrySet()</code>), and called <code>Set</code> "a list". Still missing: <code>Deque</code>, and implementations of <code>Set</code>/<code>Queue</code>/<code>Map</code>. Follow-ups stay open.

<b>Follow-ups:</b>

- [ ] What's the difference between <code>Queue</code> and <code>Deque</code>, and which class do you use for a stack?
- [ ] What interface sits between <code>Iterable</code> and <code>List</code>? Name one implementation each for <code>List</code>, <code>Set</code>, <code>Queue</code> and <code>Map</code>.

---

## 2.20 Choosing a collection for the job

<b>Question:</b> What would you use by default for a list, a map, a set and a queue? And what would you pick instead if you need: insertion order in a map, sorted keys with range queries, many threads, a stack or a queue in one thread? (He found the first version unclear, so Claude split it into 7 one-line items: default list / map / set, map with insertion order, map with sorted keys, map for many threads, stack or queue in one thread.)

### Lap 1 — <date start="2026-11-24" />

<b>My answer:</b>

> First one insertion order. So in a map, so we can split first one. Linked list by default has order. So first one we use linked first one or ordering. And change sorted is range queries. So tree map, I will use tree map. Oh. I don't know which one to use. Many strings. I will use format is control password. And copy and write. No, concurrent list. Like all the collections have concurrent levels. So let's say state and two in one set. Infinite. F1 thread. There is one thread. I don't understand. Like, is this like for us are different questions or? I don't understand this question.

After the question was split into 7 lines:

> Повторялись. Hash-mark. Hash set. For link. Hash-mark. 6. Concurrent hash-mark 7. Stack.

(Read as: ArrayList, HashMap, HashSet, LinkedHashMap, TreeMap, ConcurrentHashMap, Stack. Voice typing.)

<b>Level:</b> 6/10 (Junior+). After the split, 6 of 7 were right. But no reasons were given, <code>Stack</code> is the classic trap, and the first try mixed up <code>LinkedList</code> and <code>CopyOnWrite</code>.

<b>Wrong:</b>

- Stack or queue in one thread: <code>ArrayDeque</code>, not <code>Stack</code>. <code>Stack</code> is legacy. It extends <code>Vector</code>, every method is <code>synchronized</code>, and since it's a <code>List</code> you can insert into the middle of it. Write <code>Deque&lt;Integer&gt; stack = new ArrayDeque&lt;&gt;()</code> and use <code>push</code>/<code>pop</code>/<code>peek</code>.
- First try: "linked list" for an ordered map. <code>LinkedList</code> is a <code>List</code>; the map is <code>LinkedHashMap</code>. Fixed in the second try.

<b>Missing:</b>

- Reasons. For example, <code>ArrayList</code> by default because of fast index access and compact memory; <code>LinkedList</code> almost never.
- Queues: <code>PriorityQueue</code> (by priority), <code>LinkedBlockingQueue</code> with a capacity (producer-consumer), <code>SynchronousQueue</code> (direct hand-off), <code>DelayQueue</code> (delayed tasks).
- Sets: <code>LinkedHashSet</code> (insertion order), <code>TreeSet</code> (sorted).
- Special cases: <code>CopyOnWriteArrayList</code> (many reads, rare writes), <code>EnumMap</code> (enum keys), <code>LinkedHashMap</code> also for an LRU cache.

<b>Repo answer:</b>

- List: <code>ArrayList</code> by default. For work at both ends without index access, <code>ArrayDeque</code> (a <code>Deque</code>, not a <code>List</code>). <code>LinkedList</code> almost never. Many reader threads with rare writes: <code>CopyOnWriteArrayList</code>.
- Map: <code>HashMap</code> by default. Insertion order or LRU: <code>LinkedHashMap</code>. Sorted keys or range queries: <code>TreeMap</code>. Many threads: <code>ConcurrentHashMap</code>. Enum keys: <code>EnumMap</code>. Metadata that lives as long as the key: <code>WeakHashMap</code>. A cache limited by size or time needs its own mechanism.
- Set: <code>HashSet</code> by default, <code>LinkedHashSet</code> for insertion order, <code>TreeSet</code> for sorting.
- Queue: <code>ArrayDeque</code> for a single-thread FIFO or stack, <code>PriorityQueue</code> for priority, <code>LinkedBlockingQueue</code> with an explicit capacity for producer-consumer, <code>SynchronousQueue</code> for direct hand-off, <code>DelayQueue</code> for delayed tasks.
- The interviewer checks your choice with three questions: what's the complexity of the main operations? What happens with many threads? What if order matters? If you can answer all three without a pause, the topic is closed.

<b>Senior extra:</b>

- Why "explicit capacity": by default <code>LinkedBlockingQueue</code> is bounded at <code>Integer.MAX_VALUE</code>. If producers are faster than consumers, it grows until <code>OutOfMemoryError</code>. A bounded queue blocks producers instead (backpressure).
- If you know the size, set it up front: <code>new ArrayList&lt;&gt;(n)</code>, and <code>HashMap.newHashMap(n)</code> (Java 19+) for a map, which also takes the load factor into account.

<b>Reviews:</b>

- <date start="2026-12-03" /> end-of-chapter re-ask: 6/10 (Junior+). Defaults right (<code>ArrayList</code>, <code>HashMap</code>, <code>HashSet</code>), and <code>LinkedHashMap</code> / <code>TreeMap</code> / <code>ConcurrentHashMap</code> right, with reasons this time. The old "linked list for an ordered map" mistake is gone. The old <code>Stack</code> mistake wasn't repeated, but there was no answer for a stack/queue in one thread (didn't get the question). New mistakes: <code>ConcurrentHashMap</code> and <code>synchronizedMap</code> swapped (CHM has no lock for the whole map; <code>synchronizedMap</code> is the one with one lock for everything), and "<code>LinkedList</code> for many adds and deletes" (still O(n) to reach the spot; <code>LinkedList</code> almost never). Follow-up stays open.

<b>Follow-ups:</b>

- [ ] Why is <code>Stack</code> legacy, and how do you write a stack with <code>ArrayDeque</code> (which methods)?

---

## 2.25 equals() and hashCode() of List, Set and Map

<b>Question:</b> What does each line print, and why?

```java
new ArrayList<>(List.of(1, 2)).equals(new LinkedList<>(List.of(1, 2)));
Set.of(1, 2).equals(new LinkedHashSet<>(List.of(2, 1)));
List.of(1, 2).equals(List.of(2, 1));
List.of(1, 2).equals(Set.of(1, 2));
```

### Lap 1 — <date start="2026-11-24" />

<b>My answer:</b>

> is everything false because everything is different object. And this collection equals, I don't know how it's implemented. Maybe item by item, like really. But I guess everything is false. It checks object reference. Every single object reference is different.

<b>Level:</b> 2/10 (not there yet). Thinks collections compare references. Lines 3 and 4 are right by accident, for the wrong reason. The "item by item" guess was the right idea, but he dropped it.

<b>Wrong:</b>

- Collections override <code>equals()</code> and compare contents, not references. Only <code>==</code> (and <code>Object.equals()</code> when it isn't overridden) compares references.
- Line 1 is <code>true</code>. The <code>List</code> contract is the same size, equal elements and the same order. The class (<code>ArrayList</code> vs <code>LinkedList</code>) doesn't matter.
- Line 2 is <code>true</code>. The <code>Set</code> contract is the same elements; order doesn't matter.
- Lines 3 and 4 are <code>false</code>, but because the order differs (line 3) and a <code>List</code> is never equal to a <code>Set</code> (line 4), not because of references.

<b>Missing:</b>

- Equality is defined by the interface (<code>List</code>/<code>Set</code>/<code>Map</code>), not by the class.
- <code>Map</code>: equal if the key→value mappings are the same; insertion order is ignored.
- <code>hashCode()</code> follows the same rules, so equal sets have equal hashes in any order.
- Changing an element changes the hash of the whole collection, so a mutable list as a <code>HashMap</code> key is dangerous.

<b>Repo answer:</b>

- Equality comes from the interface contract, not the implementation. <code>List</code>: same size, equal elements, same order. <code>Set</code>: same elements; iteration order doesn't count. <code>Map</code>: same key→value mappings; insertion order doesn't count.
- Output: <code>true</code>, <code>true</code>, <code>false</code>, <code>false</code>.
- Compatible implementations must have a matching <code>hashCode()</code>, so a <code>HashSet</code> and a <code>LinkedHashSet</code> with the same elements have the same hash whatever the order. But changing an element that affects equality changes the hash of the whole collection. Using a mutable list as a <code>HashMap</code> key is dangerous even if the reference stays the same.
- Special cases: <code>IdentityHashMap</code> uses reference identity on purpose. A <code>TreeSet</code> with a comparator that disagrees with <code>equals()</code> can break the <code>Set</code> contract, and even symmetry when compared with a <code>HashSet</code>. "Both have size 2" doesn't prove they're equal.
- Common mistake: comparing collections with <code>toString()</code> or <code>hashCode()</code>. The string isn't the equality contract, and hash collisions are legal.

<b>Senior extra:</b>

- How the hashes stay consistent: <code>List.hashCode()</code> is <code>31 * h + e.hashCode()</code> for each element, so order matters. <code>Set.hashCode()</code> is the sum of the element hashes, so order doesn't matter. For <code>Map.hashCode()</code>, each entry's hash is <code>key.hashCode() ^ value.hashCode()</code>, and the map adds those up.
- Arrays are where "reference" is true: <code>array.equals()</code> is <code>Object.equals()</code>. To compare by contents, use <code>Arrays.equals()</code> or <code>Arrays.deepEquals()</code> for nested arrays.

<b>Follow-ups:</b>

- [ ] When does <code>equals()</code> compare references and when contents? What does <code>new int[]{1, 2}.equals(new int[]{1, 2})</code> print, and how do you compare arrays by contents?
- [ ] Why is a mutable <code>List</code> as a <code>HashMap</code> key dangerous?

---

## 2.31 Subtracting one collection from another with duplicates

<b>Question:</b> You have purchases <code>[A, A, B]</code> and refunds <code>[A]</code>. Each refund cancels one purchase. What's left? What would <code>purchases.removeAll(refunds)</code> give you instead? How would you write it correctly, and what's the Big O?

### Lap 1 — <date start="2026-11-24" />

<b>My answer:</b>

First he asked to clarify:

> I don't understand. So there are 3 purchases, A, A, and B. So A is duplicate. So user wants to remove A, right? Just remove A. The user wants to remove both A or one A. Like

(Claude: one A. One refund cancels exactly one purchase.)

> So by rule, we should have A and B. So remove all refunds. This method looks very bad, and naming just says it's going to remove those days, and we will have single B. So it's bad, so we will change the method. So we will have one remove and refunds. So make sure refunds are unique. So there is another question. Maybe do we just remove the first one we see, or is there any rule like the second one, or maybe the latest one, the latest purchase? Maybe it's probably the right one. So we need to have always ordered list. Maybe use heap or linked list. Linked list will have array list. Array list will have order of insertion. So if you remove, maybe we use Q, right? If you use Q, it's first in, first out, so it's good. We use Q and for storing our purchases, and we will remove the first element we see in the queue.

<b>Level:</b> 4/10 (Junior). <code>[A, B]</code> and "<code>removeAll</code> leaves only <code>[B]</code>" are right, and asking which A to cancel is a good question. But there's no working algorithm and no Big O, and making refunds unique would lose refunds.

<b>Wrong:</b>

- "Make sure refunds are unique": no. Refunds can repeat, and two refunds of A cancel two A's. Making them unique throws one away.
- A queue doesn't solve it. You can only take from the head, so a refund for B while A is at the head doesn't fit, and removing from the middle is O(n) just like in a list.

<b>Missing:</b>

- The algorithm: count the refunds in a <code>HashMap&lt;String, Integer&gt;</code>. Then walk the purchases: keep an item if its count is 0, otherwise decrease the count and skip it.
- Big O: O(n + m) time, and extra memory for the number of different refund values. The naive way, <code>list.remove(Object)</code> once per refund, is O(n · m).
- <code>List.remove(Object)</code> already removes only the first match. It's the simplest correct version, just slower.
- Edge cases: two refunds for one purchase (the second cancels nothing), and a refund for something never bought (removes nothing).

<b>Repo answer:</b>

- <code>[A, A, B]</code> minus <code>[A]</code> has two possible answers. If the right side is a list of banned values, <code>removeAll</code> on a copy of the left removes every A and gives <code>[B]</code>. If each right entry cancels exactly one left entry, the answer is <code>[A, B]</code>. This is a multiset difference, so you count the available cancellations.

```java
var remaining = new HashMap<String, Integer>();
for (String value : right) remaining.merge(value, 1, Integer::sum);
var result = new ArrayList<String>();
for (String value : left) {
    int count = remaining.getOrDefault(value, 0);
    if (count == 0) result.add(value);
    else remaining.put(value, count - 1);
}
```

- The result keeps the order of the remaining items from <code>left</code>. A value that is only on the right removes nothing. Expected time is O(n + m) with normal hashing. Extra memory, beyond the result, grows with the number of different values on the right.
- The control case for the interview: two identical refunds for one purchase.

<b>Senior extra:</b>

- His "which A?" question is worth asking the interviewer. The counting version cancels the earliest A. To cancel the latest, walk the purchases from the end. It's still O(n + m).
- In a real system a refund points to a purchase ID, so you remove by ID and the "which A" problem disappears. Modelling the data well beats a clever algorithm.

<b>Follow-ups:</b>

- [ ] Purchases <code>[A, B]</code>, refunds <code>[A, A]</code>. What's left, and what does the counting code do with the second refund?
- [ ] Write the counting version with a <code>HashMap</code>. What goes into the map, and what's the Big O compared with calling <code>remove(Object)</code> once per refund?

---

## 2.12 Immutable collections: List.of vs Arrays.asList vs Collections.unmodifiableList

<b>Question:</b> Java gives you three ways to get a list you "can't change": <code>Arrays.asList(...)</code>, <code>Collections.unmodifiableList(list)</code> and <code>List.of(...)</code>. How are they different? For each: can you <code>set()</code> an element, can you <code>add()</code>/<code>remove()</code>, is <code>null</code> allowed, and if the original array or list changes, does this list see it?

### Lap 1 — <date start="2026-11-25" />

<b>My answer:</b>

> i think they are all immutable list, meaning final, but it dont mean we cannot modify the elements, the reference cannot be changed<br />i think we can do set but cannot do add or remove<br />null is allowed<br />wdym original list<br />Arrays.asList(...) it converts array to list<br />Collections.unmodifiableList(list) idk difference between <code>List.of(...)</code> both make immutable list

<b>Level:</b> 3/10 (Junior). "No add/remove" is right for all three, and "null allowed" is right for two of them. "We can still modify the elements" is the right idea if it means the element objects (immutability is shallow). But immutable was mixed up with <code>final</code>, <code>set()</code> is right only for <code>Arrays.asList</code>, the link to the source was unknown, and there was no difference between <code>unmodifiableList</code> and <code>List.of</code>.

<b>Wrong:</b>

- "Immutable means final": no. <code>final</code> is about the variable: you can't point it to another list, but you can still <code>add()</code> to a <code>final List&lt;String&gt; list = new ArrayList&lt;&gt;()</code>. Unmodifiable is about the object: its change methods throw <code>UnsupportedOperationException</code>.
- <code>set()</code> works only on <code>Arrays.asList</code>. On <code>unmodifiableList</code> and <code>List.of</code> it throws <code>UnsupportedOperationException</code>.
- <code>List.of</code> doesn't allow <code>null</code>: <code>List.of("a", null)</code> throws <code>NullPointerException</code> at creation. The other two allow it.
- <code>Arrays.asList</code> doesn't copy the array into a list, it wraps it. A change on one side shows on the other.

<b>Missing:</b>

- The link to the source: <code>Arrays.asList</code> is a live view over the array; <code>unmodifiableList</code> is a read-only view over the original list, so <code>original.add("b")</code> shows up through it; <code>List.of</code> is its own independent list.
- So the real difference between <code>unmodifiableList</code> and <code>List.of</code>: view vs. own copy, and <code>null</code>.
- Immutable copy of an existing list: <code>List.copyOf(list)</code> (Java 10+); the old way is <code>Collections.unmodifiableList(new ArrayList&lt;&gt;(list))</code>.
- Traps: <code>Set.of("a", "a")</code> throws <code>IllegalArgumentException</code>; <code>Map.of</code> takes up to 10 pairs, for more use <code>Map.ofEntries(Map.entry(k, v), ...)</code>.

<b>Repo answer:</b>

- <code>Arrays.asList</code>: <code>set</code> yes · <code>add</code>/<code>remove</code> → <code>UnsupportedOperationException</code> · <code>null</code> yes · live wrapper over the array. A fixed-size list on top of the array: <code>set(0, x)</code> changes the array, and changing the array changes the list. It's a way to look at an array as a list, not an immutable collection.
- <code>Collections.unmodifiableList</code>: <code>set</code> no · <code>add</code>/<code>remove</code> no · <code>null</code> yes · live wrapper over the original list. A read-only decorator, not a copy: changes to the original show through it. It only protects if nobody else keeps a reference to the original.
- <code>List.of</code>/<code>Set.of</code>/<code>Map.of</code> (Java 9+): <code>set</code> no · <code>add</code>/<code>remove</code> no · <code>null</code> no (NPE at creation) · independent copy. Structurally immutable, any change throws <code>UnsupportedOperationException</code>, compact storage inside. Immutability is shallow: a mutable element can still change its own state. <code>copyOf</code> separates the structure from the source, but may return the same instance if the source is already immutable. <code>Set.of("a", "a")</code> throws <code>IllegalArgumentException</code> (no silent merge). Factories have overloads up to 10 arguments (<code>Map.of</code> up to 10 pairs), then varargs, and <code>Map.ofEntries</code> for any number of pairs.
- Common follow-up: "How do you make an immutable copy of an existing list?" <code>List.copyOf(list)</code> (Java 10+); old way <code>Collections.unmodifiableList(new ArrayList&lt;&gt;(list))</code>.

<b>Senior extra:</b>

- <code>List.of(...)</code> rejects <code>null</code> even in queries: <code>List.of(1, 2).contains(null)</code> throws <code>NullPointerException</code>. This can surprise code that receives "some <code>List</code>" and checks for <code>null</code>.
- Streams: <code>stream.toList()</code> (Java 16+) is unmodifiable but allows <code>null</code>; <code>Collectors.toUnmodifiableList()</code> forbids <code>null</code>; <code>Collectors.toList()</code> promises nothing (an <code>ArrayList</code> in practice).

<b>Follow-ups:</b>

- [ ] What's the difference between <code>final</code> and an unmodifiable list? Can you call <code>add()</code> on <code>final List&lt;String&gt; list = new ArrayList&lt;&gt;()</code>?
- [ ] <code>view = Collections.unmodifiableList(original)</code>, then <code>original.add("b")</code>. What does <code>view</code> show? What would <code>List.copyOf(original)</code> show instead?

---

## 2.21 What subList returns and why changing the original list breaks the view

<b>Question:</b> What does <code>list.subList(from, to)</code> return: a copy, or something else? What do the two prints show? And what happens if you <code>add()</code> something to <code>all</code> and then use <code>middle</code> again?

```java
List<String> all = new ArrayList<>(List.of("a", "b", "c", "d"));
List<String> middle = all.subList(1, 3);
middle.set(0, "B");
System.out.println(all);
middle.clear();
System.out.println(all);
```

### Lap 1 — <date start="2026-11-26" />

<b>My answer:</b>

> subList will return new list<br />B, c<br />a, b, c, d

<b>Level:</b> 1/10 (not there yet). Thinks <code>subList</code> is a copy, so both prints are wrong. <code>[B, c]</code> is what <code>middle</code> holds after <code>set</code>, so the range <code>[1, 3)</code> was read right, but the line prints <code>all</code>. The last part (adding to <code>all</code>) wasn't answered.

<b>Wrong:</b>

- <code>subList</code> doesn't return a new list. It returns a view of the range <code>[from, to)</code> of the original list. Changes go both ways.
- First print is <code>[a, B, c, d]</code>: <code>middle.set(0, "B")</code> writes into <code>all</code> at index 1. (<code>middle</code> itself would print <code>[B, c]</code>.)
- Second print is <code>[a, d]</code>: <code>middle.clear()</code> removes <code>b</code> and <code>c</code> from <code>all</code>.

<b>Missing:</b>

- Adding to or removing from <code>all</code> directly (not through <code>middle</code>) breaks the view: with <code>ArrayList</code> the next use of <code>middle</code> throws <code>ConcurrentModificationException</code>, even in one thread.
- An independent range: <code>new ArrayList&lt;&gt;(all.subList(from, to))</code>, or <code>List.copyOf(...)</code> for an immutable one.
- Memory: a small long-lived <code>subList</code> keeps the whole big list alive.

<b>Repo answer:</b>

- <code>subList(from, to)</code> returns a view of <code>[from, to)</code> tied to the original list, not a separate copy. <code>set</code> through the view changes the original, and allowed removes through the view remove those elements from the original. Output: <code>[a, B, c, d]</code>, then <code>[a, d]</code>.
- A structural change (size change) of the original through another reference makes the old view's behaviour undefined by the contract. With <code>ArrayList</code> the next operation on the view usually throws CME. No threads needed for this. A non-structural <code>set</code> on the original is usually visible through the view; a size change from outside is a different case.
- For an independent range: <code>new ArrayList&lt;&gt;(all.subList(from, to))</code>, or <code>List.copyOf(...)</code> if you want an immutable structure with no <code>null</code>. It's a shallow copy: nested mutable objects are still shared.
- Practical danger: a small long-lived <code>subList</code> can keep the whole original list in memory. Common mistake: returning a <code>subList</code> from a service as a "ready page" while still changing the original.

<b>Senior extra:</b>

- Because it's a view, <code>list.subList(from, to).clear()</code> is the standard way to remove a range from a list: one shift of the tail instead of a loop of <code>remove(i)</code>.
- Same pattern as 2.12: <code>Arrays.asList</code>, <code>unmodifiableList</code>, <code>subList</code> and the <code>Map</code> views (<code>keySet()</code>, <code>values()</code>, <code>entrySet()</code>) are all views, not copies. When in doubt, ask "view or copy?"

<b>Follow-ups:</b>

- [ ] Is <code>subList</code> a copy or a view? With <code>all = [a, b, c, d]</code> and <code>middle = all.subList(1, 3)</code>, what is <code>all</code> after <code>middle.set(0, "B")</code>, and after <code>middle.clear()</code>?
- [ ] You call <code>all.add("e")</code>, then <code>middle.size()</code>. What happens, and how do you get a range that doesn't depend on <code>all</code>?

---

## 2.22 Changing a Map through keySet, values and entrySet

<b>Question:</b> <code>keySet()</code>, <code>values()</code> and <code>entrySet()</code> look like plain collections. Can you change the map through them? What does this print, and which entry gets removed by the <code>values()</code> line? Bonus: can you call <code>scores.keySet().add("d")</code>? How would you remove all entries with the value 10?

```java
Map<String, Integer> scores = new HashMap<>();
scores.put("a", 10);
scores.put("b", 20);
scores.put("c", 10);
scores.keySet().remove("b");
scores.values().remove(10);
System.out.println(scores.size());
```

### Lap 1 — <date start="2026-11-26" />

<b>My answer:</b>

> yes, they are all view<br />scores.keySet().remove("b"); it removes item with key b<br />scores.values().remove(10); it tries to remove value with 10, and it will remove first one it sees<br />and size is 2<br />scores.keySet().add("d") i dotn think so, because it needs value. or maybe it sets value as null<br />maybe scores.values().removeAll(10);

<b>Level:</b> 6/10 (Junior+). Views, <code>keySet().remove</code>, "<code>values().remove</code> removes only one" and "<code>add</code> needs a value" are all right. But the printed size is wrong, the <code>null</code> guess is wrong, and <code>removeAll(10)</code> doesn't compile.

<b>Wrong:</b>

- Size is 1, not 2: 3 entries, minus <code>b</code> = 2, minus one entry with value 10 = 1.
- <code>keySet().add("d")</code> throws <code>UnsupportedOperationException</code>. It doesn't put <code>d=null</code>. The first reason (no value) was the right one.
- <code>values().removeAll(10)</code> doesn't compile: <code>removeAll</code> takes a <code>Collection</code>. <code>values().removeAll(Set.of(10))</code> works, and so do <code>entrySet().removeIf(e -&gt; e.getValue() == 10)</code> and <code>values().removeIf(v -&gt; v == 10)</code>.

<b>Missing:</b>

- Which entry with 10 is removed (<code>a</code> or <code>c</code>) is not defined: <code>HashMap</code> iteration order isn't guaranteed.
- <code>Map.Entry.setValue()</code> changes the value in the map, if the map supports it.
- Removing through views works only on a mutable map. On <code>Map.of</code> it throws <code>UnsupportedOperationException</code>.
- A view is not a snapshot: a saved <code>keySet()</code> changes after a new <code>put</code>. For a snapshot, copy it: <code>new HashSet&lt;&gt;(map.keySet())</code>.

<b>Repo answer:</b>

- These methods return views tied to the map. Removing from a view that supports changes removes the matching map entry. Adding a random key to <code>keySet</code> is usually not supported, because there's no value for it. Changing an entry with <code>Map.Entry.setValue</code> works if that map and its entries support it.
- In the example, <code>keySet().remove("b")</code> removes <code>b=20</code>, <code>values().remove(10)</code> removes one entry with that value, and <code>size()</code> prints 1.
- You can't rely on which key <code>values().remove(10)</code> removes from a <code>HashMap</code>: iteration order isn't guaranteed. To remove all matching entries, use <code>entrySet().removeIf(e -&gt; e.getValue() == 10)</code>. Removal depends on the map being mutable: <code>Map.of</code> doesn't allow it.
- A live view is not a snapshot to hand to another thread. <code>new HashSet&lt;&gt;(map.keySet())</code> separates the keys, but for a normal map the copying itself needs no concurrent changes or external synchronization. With <code>ConcurrentHashMap</code> iteration is safe by contract, but it's not an atomic snapshot of all entries.
- Common mistake: saving <code>keySet</code> as the state "at the time of the call" and being surprised it changed after a new <code>put</code>.

<b>Senior extra:</b>

- Don't call <code>map.remove(key)</code> inside a for-each over the map or its views: the next step throws <code>ConcurrentModificationException</code>. Use <code>removeIf</code> or <code>iterator.remove()</code>.
- Handy trick: <code>map.keySet().retainAll(allowedKeys)</code> keeps only the allowed keys in one line.

<b>Follow-ups:</b>

- [ ] Map <code>a=10, b=20, c=10</code>. After <code>keySet().remove("b")</code> and <code>values().remove(10)</code>, what is <code>size()</code>, and which entry with 10 is gone?
- [ ] How do you remove all entries with value 10 in one line? Why doesn't <code>values().removeAll(10)</code> compile, and what does <code>keySet().add("d")</code> do?

---

## 2.26 Traps of Arrays.asList with primitives and Collection.toArray

<b>Question:</b> What do the two prints show? What happens on the last line, and how do you get a <code>String[]</code> the right way?

```java
int[] raw = {1, 2};
System.out.println(Arrays.asList(raw).size());

Integer[] boxed = {1, 2};
System.out.println(Arrays.asList(boxed).size());

List<String> names = List.of("a", "b");
String[] strings = (String[]) names.toArray();
```

### Lap 1 — <date start="2026-11-26" />

<b>My answer:</b>

<quote>
<p />

1. 2, it is simple primitive int array, it should work with no problem
2. 2, this one is what makes me thinking, like can we do Integer array, i think yes, like we can do Animal\[\], so this one should be ok too
3. this should be ok too,  names.toArray() makes  Object\[\] and we cast by hand
</quote>

<b>Level:</b> 3/10 (Junior). Line 2 is right, with the right reason (an array of a reference type, like <code>Animal[]</code>), and he knows <code>toArray()</code> returns <code>Object[]</code>. But he fell into both traps: the <code>int[]</code> size and the cast.

<b>Wrong:</b>

- Line 1 prints 1, not 2. Generics can't hold primitives, so in <code>Arrays.asList(T... a)</code> the type <code>T</code> becomes <code>int[]</code>. You get a <code>List&lt;int[]&gt;</code> with one element: the whole array.
- Line 3 throws <code>ClassCastException</code> at runtime. <code>toArray()</code> creates a real <code>Object[]</code>, and a cast doesn't change the actual type of the array. Use <code>names.toArray(String[]::new)</code> (Java 11+) or <code>names.toArray(new String[0])</code>.

<b>Missing:</b>

- <code>int[]</code> to <code>List&lt;Integer&gt;</code>: <code>Arrays.stream(raw).boxed().toList()</code> (Java 16+, unmodifiable).
- <code>Arrays.asList(boxed)</code> is a view over the <code>boxed</code> array (as in 2.12).
- <code>ArrayStoreException</code>: a <code>List&lt;Object&gt;</code> with a number can't go into a <code>String[]</code>.
- <code>toArray(T[])</code> with a bigger array: fills the start and puts <code>null</code> right after the last element.

<b>Repo answer:</b>

- Generics don't accept a primitive type parameter. So <code>Arrays.asList(new int[]{1, 2})</code> creates a <code>List&lt;int[]&gt;</code> with one array element, not a list of two <code>Integer</code>. With an array of a reference type, varargs works differently: <code>Arrays.asList(new Integer[]{1, 2})</code> has two elements and is tied to the original array.
- <code>Arrays.stream(raw).boxed().toList()</code> (Java 16+) gives an unmodifiable <code>List&lt;Integer&gt;</code>. <code>names.toArray()</code> gives <code>Object[]</code>; <code>names.toArray(String[]::new)</code> (Java 11+) gives <code>String[]</code>.
- <code>toArray()</code> returns <code>Object[]</code>. The cast <code>(String[]) names.toArray()</code> doesn't change the real array type and usually leads to <code>ClassCastException</code>. The typed overload creates an array of the right type. A source with incompatible elements, e.g. a <code>List&lt;Object&gt;</code> with a number when you ask for <code>String[]</code>, can throw <code>ArrayStoreException</code>.
- If you pass a bigger array to <code>toArray(T[])</code>, the collection fills the start and sets <code>null</code> right after the last element. The rest of the tail isn't cleared. This matters when you reuse a buffer and the collection itself has <code>null</code>s.
- Common mistake: thinking <code>.boxed()</code> is free. Wrapper objects and a list of references cost memory. For number crunching, staying with <code>IntStream</code> or <code>int[]</code> is often simpler.

<b>Senior extra:</b>

- <code>List.of(raw)</code> and <code>Stream.of(raw)</code> have the same trap: one element of type <code>int[]</code>. For primitives use <code>IntStream.of(raw)</code> / <code>Arrays.stream(raw)</code>.
- <code>toArray(new String[0])</code> vs <code>new String[size]</code>: on modern JVMs the empty array is as fast or faster, and it's safe if the collection size changes in between (concurrent collections). So <code>new String[0]</code> or <code>String[]::new</code> is the default.

<b>Follow-ups:</b>

- [ ] Why does <code>Arrays.asList(new int[]{1, 2}).size()</code> return 1, and how do you turn an <code>int[]</code> into a <code>List&lt;Integer&gt;</code>?
- [ ] What happens with <code>(String[]) names.toArray()</code>, and what are two correct ways to get a <code>String[]</code>?

---

## 2.29 SequencedCollection, SequencedSet and SequencedMap in Java 21

<b>Question:</b> Java 21 added <code>SequencedCollection</code>, <code>SequencedSet</code> and <code>SequencedMap</code>. What problem do they solve, and what methods do they add? Which classes implement them — does <code>HashMap</code> become ordered now? What does this print?

```java
SequencedMap<String, Integer> map = new LinkedHashMap<>();
map.put("a", 1);
map.put("b", 2);
System.out.println(map.firstEntry());
System.out.println(map.reversed());
```

### Lap 1 — <date start="2026-11-26" />

<b>My answer:</b>

> no idea about Sequenced collections

<b>Level:</b> 0/10 (not there yet). Didn't know the topic.

<b>Wrong:</b> none (no answer).

<b>Missing:</b>

- What it solves: one common API for "first / last / reverse order". Before, <code>List</code> had <code>get(0)</code> and <code>get(size() - 1)</code>, <code>Deque</code> had <code>getFirst()</code>, and for the last element of a <code>LinkedHashSet</code> or <code>LinkedHashMap</code> you had to loop to the end.
- Methods: <code>getFirst</code>/<code>getLast</code>, <code>addFirst</code>/<code>addLast</code>, <code>removeFirst</code>/<code>removeLast</code>, <code>reversed()</code>. Maps: <code>firstEntry</code>/<code>lastEntry</code>, <code>pollFirstEntry</code>/<code>pollLastEntry</code>, <code>putFirst</code>/<code>putLast</code>, <code>reversed()</code>.
- Who: <code>List</code>, <code>Deque</code>, <code>LinkedHashSet</code>, <code>TreeSet</code>, <code>LinkedHashMap</code>, <code>TreeMap</code>. Not <code>HashSet</code>/<code>HashMap</code>: they still have no order.
- Output: <code>a=1</code>, then <code>{b=2, a=1}</code> (a live view, not a copy).

<b>Repo answer:</b>

- A stable Java 21 feature: a common contract for collections with a defined encounter order — get the first and last element, operations at both ends, and a reversed-order view. Before, these methods were spread across <code>List</code>, <code>Deque</code> and specific classes.
- In the example: <code>firstEntry()</code> prints <code>a=1</code>; <code>reversed()</code> prints <code>{b=2, a=1}</code> and is a live view; <code>map.putFirst("b", 2)</code> moves an existing key to the front.
- <code>List</code> and <code>Deque</code> extend <code>SequencedCollection</code>, <code>LinkedHashSet</code> implements <code>SequencedSet</code>, <code>LinkedHashMap</code> implements <code>SequencedMap</code>. <code>HashSet</code> and <code>HashMap</code> still have no guaranteed order: adding interfaces to the JDK doesn't make them ordered.
- <code>reversed()</code> returns a linked view, not an independent copy. Which changes are allowed depends on the source. In sorted collections the comparator sets the order, so inserting "at the front" with <code>addFirst</code>/<code>putFirst</code> isn't supported. A method being in the interface doesn't mean the operation is allowed: optional operations and <code>UnsupportedOperationException</code> apply.
- If the project builds with <code>--release 17</code>, these APIs don't exist. Common mistake: seeing the method in the IDE with JDK 21 and quietly breaking the build or runtime on Java 17.

<b>Senior extra:</b>

- <code>getFirst()</code>/<code>getLast()</code> on an empty collection throw <code>NoSuchElementException</code>, unlike <code>Deque.peekFirst()</code>, which returns <code>null</code>.
- As a parameter type, <code>SequencedCollection</code> says "I need an order" at compile time: passing a <code>HashSet</code> won't compile.

<b>Follow-ups:</b>

- [ ] Name 4 methods that <code>SequencedCollection</code> adds. Which of these implement it: <code>ArrayList</code>, <code>HashSet</code>, <code>LinkedHashSet</code>, <code>TreeSet</code>?
- [ ] A <code>LinkedHashMap</code> with <code>a=1, b=2</code>. What do <code>firstEntry()</code> and <code>reversed()</code> print, and is <code>reversed()</code> a copy or a view?

---

## 2.2 ArrayList vs LinkedList and the Big O of their main operations

<b>Question:</b> How are <code>ArrayList</code> and <code>LinkedList</code> built inside? What's the Big O of <code>get(i)</code>, <code>add(e)</code> at the end, <code>add(0, e)</code> at the start, and insert/remove in the middle? Which one would you actually use in practice, and why?

### Lap 1 — <date start="2026-11-26" />

<b>My answer:</b>

> arraylist is build inside as array, but length is dynamically increased, the threshhold meet 0.75  it grows 1.5. and in memory the items in arraylist are stores consecutevly, so all the elements next to each other<br />linkelist is build different, for singly linked list there are pointer to next element and payload of the value we store in item, and on doubly linked list there is also pointer to previous element<br />get(i) is O1 on arraylist and O(n) linked list on worst case, because on memory the elements are not net to each other and stored on any part of the memory, it needs to brute forcely traverse the linkedlist<br />add(e) is On worst case for arraylist because when elemnt added and size on threashhold and needs to be largened it needs to copy all the elemnts and find new consecuve memory part to store, but on linkedlist it is O1 because it only change pointers, once it get previuos element and point to new element and change new element next to next element<br />add(0, e) for Arraylist, it is On, because it needs to take all the e;ements and put new first and paste all the elements, for LinkedList it is O1 it just makes head is new element now and next is old head<br />middle remove on arralyist is it again have taking and moving all the half elements, but linked list it is only takes to go to n/2 elemnt by iterating and adding with O1

<b>Level:</b> 6/10 (Junior+). The structure and the Big O are mostly right, with good reasons (shifting the tail, walking the nodes, growth by 1.5×). But the 0.75 threshold is mixed in from <code>HashMap</code>, <code>add(e)</code> wasn't called amortized O(1), and the practical choice wasn't answered.

<b>Wrong:</b>

- <code>ArrayList</code> has no 0.75 threshold. That's <code>HashMap</code>'s load factor. <code>ArrayList</code> grows only when the array is full (<code>size == capacity</code>), to 1.5×: <code>oldCapacity + (oldCapacity &gt;&gt; 1)</code>.
- Only the references sit next to each other in the array. The element objects themselves can be anywhere on the heap.
- <code>ArrayList.add(e)</code> is amortized O(1), not O(n). One resize is O(n), but it happens rarely (each time the array grows 1.5×), so on average one add is O(1).

<b>Missing:</b>

- Practice: <code>ArrayList</code> almost always. <code>LinkedList</code> is almost never faster; for work at both ends use <code>ArrayDeque</code>.
- Java's <code>LinkedList</code> is doubly linked (<code>Node</code> with <code>item</code>, <code>next</code>, <code>prev</code>), and <code>get(i)</code> walks from the nearer end.
- Middle insert in <code>LinkedList</code> is O(n) in total: walking there is O(n), linking is O(1). It's O(1) only when you already have the node (e.g. through a <code>ListIterator</code>).
- Memory and cache: a separate node object per element vs one reference per slot in a dense array.

<b>Repo answer:</b>

- <code>ArrayList</code> wraps a dynamic array <code>Object[] elementData</code>. Default capacity is 10 (the array is created lazily, on the first <code>add</code>). When full, the new capacity is <code>oldCapacity + (oldCapacity &gt;&gt; 1)</code> — 1.5× growth; elements are copied with <code>Arrays.copyOf()</code> (inside, <code>System.arraycopy</code>, a fast block memory copy). <code>get(i)</code>/<code>set(i)</code> are O(1). Insert/remove in the middle is O(N): the whole tail shifts by one. References in the array are dense, so iteration uses the cache well; the element objects themselves don't have to be next to each other.
- <code>LinkedList</code> is a doubly linked list of <code>Node&lt;E&gt;</code> (<code>item</code>, <code>next</code>, <code>prev</code>). <code>get(i)</code> is O(N): it walks from the nearer end (from the head for <code>i &lt; size/2</code>, else from the tail). Insert at the start/end is O(1); in the middle it's also O(N), because you first have to reach the node. "O(1) insert" is true only if you already have a reference to the node (e.g. via <code>ListIterator</code>). Each position needs a separate node object; exact size depends on the JVM, alignment and compressed oops; extra pointer hops use the CPU cache worse.
- Table: <code>get(i)</code> O(1) vs O(N) · <code>add(e)</code> at the end O(1) amortized vs O(1) · <code>add(0, e)</code> O(N) vs O(1) · insert/remove in the middle O(N) vs O(N) · <code>remove(Object)</code> O(N) vs O(N) · extra memory: a reference in the array plus spare capacity vs a separate node object per position.
- Practical conclusion: despite the Big O, <code>LinkedList</code> is almost never faster. On iteration and index access it usually loses to the array. A series of inserts at the start without searching for a position can really favour <code>LinkedList</code>; the winner depends on the load and measurements. Its real niche is a <code>Deque</code> with work at both ends, but even there <code>ArrayDeque</code> is usually better.
- <code>ArrayList</code> implements the marker interface <code>RandomAccess</code>. Algorithms such as <code>Collections.binarySearch</code> check it and use index access instead of an iterator.

<b>Senior extra:</b>

- Rough memory numbers (64-bit HotSpot with compressed oops): a <code>LinkedList</code> node is about 24 bytes (header + 3 references), an <code>ArrayList</code> slot is 4 bytes.
- Big O hides constants: even for middle inserts <code>ArrayList</code> often wins in benchmarks. <code>System.arraycopy</code> shifts memory in one block, while <code>LinkedList</code> walks node by node with a likely cache miss on each step.

<b>Follow-ups:</b>

- [ ] What's the amortized Big O of <code>ArrayList.add(e)</code>, and when exactly does <code>ArrayList</code> grow? Is there a 0.75 threshold?
- [ ] Which list do you use by default, and why? When is a middle insert in <code>LinkedList</code> really O(1)?

---

## 2.24 size vs capacity, and why new ArrayList\<>(100) has no hundred elements

<b>Question:</b> What's the difference between size and capacity? What happens on each line? When is it worth setting the capacity up front? Does <code>new HashMap&lt;&gt;(100)</code> hold 100 entries without a resize?

```java
List<String> list = new ArrayList<>(100);
System.out.println(list.size());
list.set(0, "A");
```

### Lap 1 — <date start="2026-11-26" />

<b>My answer:</b>

> size is about how many items in the list, capacity is max how many it can store<br />when we excaly know how many insertions there will be we can set the capacity<br />System.out.println(list.size()); //0<br />list.set(0, "A"); it only sets first element<br />Does <code>new HashMap<>(100)</code> hold 100 entries without a resize? - hashmap stores items as bucket, it hold hash of key and metadata(key, value). so when we set 100 size idk but i should probably allocate 100 upfront memory for buckets, but buckets itself cna grow, after 8 same hash entry each node will upgrade from linkedlist to RB Tree

<b>Level:</b> 5/10 (Junior+). Size vs capacity, when to reserve, and <code>size() == 0</code> are right. But he fell into the main trap (<code>set(0, ...)</code> on an empty list), and the <code>HashMap</code> part wasn't answered: load factor and rounding to a power of two were missing.

<b>Wrong:</b>

- <code>list.set(0, "A")</code> throws <code>IndexOutOfBoundsException</code>. <code>size</code> is 0, and <code>set</code> only replaces an existing element; it doesn't create a position. Capacity is reserved space, not elements.
- Treeify: it's 8 nodes in one bucket (same bucket index, not necessarily the same hash), and only if the table has at least 64 buckets. With a smaller table <code>HashMap</code> resizes instead.

<b>Missing:</b>

- <code>new HashMap&lt;&gt;(100)</code> does not hold 100 entries: capacity is rounded up to 128 buckets, the threshold is 128 × 0.75 = 96, so the 97th <code>put</code> resizes to 256.
- For 100 entries without a resize: <code>HashMap.newHashMap(100)</code> (Java 19+). On Java 17: <code>new HashMap&lt;&gt;((int) Math.ceil(100 / 0.75))</code>.
- <code>ensureCapacity(n)</code> reserves space without adding elements; <code>trimToSize()</code> cuts the reserve down to <code>size</code>.
- Trade-off: a big random capacity wastes memory.

<b>Repo answer:</b>

- <code>size</code> is the number of logical elements; <code>capacity</code> is the free room in the internal array. <code>new ArrayList&lt;&gt;(100)</code> reserves capacity but creates an empty list: <code>get(0)</code> and <code>set(0, value)</code> aren't allowed yet. <code>set</code> replaces an existing element; it doesn't create positions. After <code>add("a")</code>, <code>size == 1</code> and <code>set(0, "A")</code> works.
- Reserving helps when the number of elements is known: fewer array growths and copies. But a big random capacity can hold memory for nothing. <code>ensureCapacity</code> manages the reserve without adding elements; <code>trimToSize</code> can cut the reserve down to <code>size</code>. Don't call trim after every remove: the next <code>add</code> has to grow again.
- For <code>HashMap</code>, the initial capacity is the number of buckets, not a guaranteed number of entries before resize: the load factor matters. In Java 19+ <code>HashMap.newHashMap(expectedMappings)</code> takes the expected number of mappings; on Java 17 you pick the initial capacity with the load factor in mind. It's a resource estimate, not a size limit: a bounded cache needs its own eviction.
- Common mistake: treating a pre-sized list like <code>new String[100]</code>. If you need a hundred empty logical slots, choose the model explicitly: an array, or a list filled with values.

<b>Senior extra:</b>

- <code>new ArrayList&lt;&gt;()</code> vs <code>new ArrayList&lt;&gt;(0)</code>: the default constructor jumps to 10 on the first <code>add</code>; <code>(0)</code> grows in tiny steps (1, 2, 3, 4, 6, 9, …), with more copies.
- A list with 100 real positions: <code>new ArrayList&lt;&gt;(Collections.nCopies(100, null))</code>. Then <code>set(0, "A")</code> works.

<b>Follow-ups:</b>

- [ ] <code>new ArrayList&lt;&gt;(100)</code>, then <code>set(0, "A")</code>. What happens, and why? What's the difference between size and capacity?
- [ ] How many entries does <code>new HashMap&lt;&gt;(100)</code> hold before the first resize, and how do you create a map for 100 entries without a resize?

---

## 2.23 Why <code>List&lt;Integer&gt;.remove(1)</code> removes the second element, not the number 1

<b>Question:</b> What does this print, and why? And what would <code>remove(1)</code> do if the same list were declared as <code>Collection&lt;Integer&gt; numbers</code>?

```java
List<Integer> numbers = new ArrayList<>(List.of(1, 2, 1));
numbers.remove(1);
System.out.println(numbers);
numbers.remove(Integer.valueOf(1));
System.out.println(numbers);
```

### Lap 1 — <date start="2026-11-26" />

<b>My answer:</b>

> 1, 1 - because remove 1 has 2 implementations, one for index remove other for value remove taking as Object, because 1 is int it goes for index remove as method overloading<br />numbers.remove(Integer.valueOf(1)); it will now remove first 1, because it is now type of Object and finds first value and removes<br />And what would <code>remove(1)</code> do if the same list were declared as <code>Collection<Integer> numbers</code>? idk

<b>Level:</b> 7/10 (Middle). Both prints are right (<code>[1, 1]</code>, then <code>[1]</code>), with the right reason: two overloads, an <code>int</code> picks the index version, an <code>Integer</code> fits <code>Object</code>. The <code>Collection&lt;Integer&gt;</code> part wasn't known.

<b>Wrong:</b> none.

<b>Missing:</b>

- <code>Collection&lt;Integer&gt;</code> has no index version, only <code>remove(Object)</code>. So <code>1</code> is boxed and removed by value: <code>[1, 2, 1]</code> becomes <code>[2, 1]</code>. The overload is picked at compile time from the declared type, not from the real object.
- Return types differ: <code>remove(int)</code> returns the removed element, <code>remove(Object)</code> returns <code>boolean</code>. The return type doesn't pick the overload: <code>boolean ok = numbers.remove(1)</code> is a compile error.
- Index out of range → <code>IndexOutOfBoundsException</code>; a missing value → <code>false</code>. <code>removeIf(n -&gt; n == 1)</code> removes all matches.
- Refactoring trap: changing a variable from <code>int</code> to <code>Integer</code> silently changes which method is called.

<b>Repo answer:</b>

- <code>List</code> has two overloads: <code>remove(int index)</code> and <code>remove(Object value)</code>. An integer literal is an <code>int</code>, so the compiler picks remove-by-index without boxing. An <code>Integer</code> wrapper fits <code>Object</code> without unboxing and picks remove-by-value.
- In the example: <code>remove(1)</code> removes index 1 (the number 2) → <code>[1, 1]</code>; <code>remove(Integer.valueOf(1))</code> removes the first 1 → <code>[1]</code>.
- Return types differ too: the index version returns the removed element, the value version returns <code>boolean</code>. But the compiler doesn't pick an overload by the wanted return type: <code>boolean ok = numbers.remove(1)</code> won't switch the method, it gives a type error.
- The static type of the reference changes which methods exist. <code>Collection&lt;Integer&gt;</code> has no index version; <code>collection.remove(1)</code> boxes and removes by value. One more reason to read the signature of the interface the code works through, not just the implementation.
- An index out of range gives <code>IndexOutOfBoundsException</code>; a missing value gives <code>false</code>. <code>removeIf(n -&gt; n == 1)</code> removes all matches, so it's a different contract. Common refactoring mistake: replacing an <code>int</code> variable with <code>Integer</code> and quietly changing the meaning of the call.

<b>Senior extra:</b>

- Why <code>int</code> wins: overload resolution runs in phases. Phase 1 allows no boxing/unboxing, and <code>remove(int)</code> matches exactly there, so <code>remove(Object)</code> (which needs boxing) is never even considered. Phase 2 allows boxing, phase 3 varargs.
- A related silent bug: <code>Set&lt;Long&gt; ids</code>, then <code>ids.remove(1)</code> or <code>ids.contains(1)</code>. The <code>1</code> is boxed to <code>Integer</code>, which never equals a <code>Long</code>, so you get <code>false</code> with no error. Same with <code>map.get(1)</code> on a <code>Map&lt;Long, ...&gt;</code> returning <code>null</code>. Write <code>1L</code>.

<b>Follow-ups:</b>

- [ ] <code>Collection&lt;Integer&gt; numbers = new ArrayList&lt;&gt;(List.of(1, 2, 1));</code> then <code>numbers.remove(1)</code>. What's left, and why does the declared type change which method is called?

---

## 2.9 Iterator and Iterable: what they're for, how the iterator's remove() works, and what's under for-each

<b>Question:</b> What's the difference between <code>Iterable</code> and <code>Iterator</code>? What does a for-each loop turn into after compiling, for a list and for an array? How does <code>Iterator.remove()</code> work, and what are its rules? Why is it safe when <code>list.remove(x)</code> inside a for-each isn't?

### Lap 1 — <date start="2026-11-26" />

<b>My answer:</b>

> <code>Iterable</code> is interface, Iterator is class, they are both used for making class valid for iteration, <code>Iterable</code>  is mainly for class level, Iterator  is used using one chunk of code make iterable<br />for-each makes list iterable after compiling. it has modCount variable that is responsible for not changing items of list while iterating, when it is tries to modifiy ConcurrentModificationexc. is thrown. array idk what happens with array<br />Iterator.remove() will remove item from collection and it should not be invalid index or not being iterated<br />i dont get this question Why is it safe when <code>list.remove(x)</code> inside a for-each isn't?

(Claude then explained the last part with code: <code>list.remove(s)</code> inside for-each vs <code>it.remove()</code> in a <code>while</code> loop.)

<b>Level:</b> 3/10 (Junior). Knows <code>Iterable</code> is an interface and that <code>modCount</code> and <code>ConcurrentModificationException</code> exist. But <code>Iterator</code> was called a class, the for-each desugaring and arrays were missing, and the <code>remove()</code> rules and why it's safe weren't known.

<b>Wrong:</b>

- <code>Iterator</code> is an interface too, not a class. Each collection returns its own implementation (e.g. <code>ArrayList</code> has a private inner class <code>Itr</code>).
- for-each doesn't "make a list iterable". The list is already <code>Iterable</code>; for-each is syntax sugar that the compiler turns into <code>iterator()</code> + <code>while (hasNext()) next()</code>.
- <code>modCount</code> counts structural changes (add/remove, size changes), not "changing items". <code>list.set(i, x)</code> during the loop is fine and doesn't throw CME.

<b>Missing:</b>

- Roles: <code>Iterable</code> = "you can loop over me", one abstract method <code>iterator()</code>. <code>Iterator</code> = the cursor: <code>hasNext()</code> (doesn't move, safe to call many times), <code>next()</code> (returns and moves on; past the end → <code>NoSuchElementException</code>), <code>remove()</code>.
- Arrays: for-each over an array becomes a plain index loop, no iterator.
- <code>it.remove()</code> removes the element last returned by <code>next()</code>. Once per <code>next()</code>; before the first <code>next()</code> or twice in a row → <code>IllegalStateException</code>.
- Why it's safe: the iterator keeps <code>expectedModCount</code>. <code>list.remove(x)</code> changes <code>modCount</code> behind the iterator's back, so the next <code>next()</code> sees the mismatch and throws CME. <code>it.remove()</code> removes and updates <code>expectedModCount</code> itself. Simpler: <code>removeIf(predicate)</code>.

<b>Repo answer:</b>

- <code>Iterable</code> is a promise "you can iterate over me": a single abstract method <code>iterator()</code> that returns an <code>Iterator</code>. Implement <code>Iterable</code> and the object works in for-each.
- <code>Iterator</code> is the cursor itself. <code>hasNext()</code> checks for a next element and doesn't move (call it as many times as you like, nothing gets skipped). <code>next()</code> returns the element and moves on; past the end it throws <code>NoSuchElementException</code>.
- for-each is syntax sugar. The compiler turns it into roughly: <code>Iterator&lt;String&gt; it = list.iterator(); while (it.hasNext()) { String s = it.next(); ... }</code>. For arrays it generates a normal index loop instead.
- If the implementation supports it, <code>Iterator.remove()</code> removes an element from a normal collection during this iteration: it removes the last element returned by <code>next()</code> and syncs the collection's <code>modCount</code>, so no <code>ConcurrentModificationException</code>. Limits: <code>remove()</code> only once after each <code>next()</code>; a second call in a row or a call before the first <code>next()</code> → <code>IllegalStateException</code>. Removing with <code>list.remove(x)</code> inside for-each breaks the iteration contract and can throw CME; the exception isn't guaranteed, e.g. if <code>next()</code> isn't called again. To remove by a condition without a manual iterator, use <code>collection.removeIf(predicate)</code>.
- Since Java 8 <code>Iterable</code> has default methods: <code>forEach(Consumer)</code> — iteration without an explicit iterator — and <code>spliterator()</code> — an object that can split the source into parts; the Stream API and parallel streams are built on spliterators.

<b>Senior extra:</b>

- The famous "no CME" case: list <code>[a, b, c]</code>, remove <code>"b"</code> inside for-each. No exception: <code>hasNext()</code> checks <code>cursor != size</code>, and after the remove the size (2) equals the cursor (2), so the loop just ends. <code>"c"</code> is silently never visited.
- When you implement <code>Iterable</code> yourself, return a new <code>Iterator</code> on every <code>iterator()</code> call, so two loops (or nested loops) over the same object don't share one cursor.

<b>Follow-ups:</b>

- [ ] Is <code>Iterator</code> a class or an interface? What does <code>for (String s : list)</code> turn into after compiling, and what about an array?
- [ ] Why does <code>list.remove(x)</code> inside a for-each throw <code>ConcurrentModificationException</code>, while <code>it.remove()</code> doesn't? What are the two rules of <code>it.remove()</code>?

---

## 2.6 Fail-fast vs fail-safe iterators

<b>Question:</b> What's the difference between fail-fast and fail-safe iterators? Give examples of collections for each. How does a fail-fast iterator notice the change? What does the <code>CopyOnWriteArrayList</code> iterator see if the list changes during the loop, and what does the <code>ConcurrentHashMap</code> iterator see? Can you rely on <code>ConcurrentModificationException</code> to catch thread-safety bugs?

### Lap 1 — <date start="2026-11-26" />

<b>My answer:</b>

> fail-fast is is when modCount check throws CME, it immideatly throws exception is it is failt fast, when there is structural change on collection<br />fail-safe is workaround of fail-fast, like using Itarator and controlling modCount, so it keeps updating the modCount<br />How does a fail-fast iterator notice the change? - by checking expectedModCount and modCount, basically checking structural changes on list, like add, remove, sort, but there is one nuance that when before last element get removed the CME wont get trigggered because last hasNext will check the size and just skips the last element<br />What does the <code>CopyOnWriteArrayList</code> iterator see if the list changes during the loop, and what does the <code>ConcurrentHashMap</code> iterator see? - <code>CopyOnWriteArrayList</code> it will check and set modCoun to new value every mod change so it is safe to modify with this collection. <code>ConcurrentHashMap</code> i guess by default we cannot iterate map, it is jey-value DS so we workaround it we iterate EntrySet, or KeySet or Values. i geuss this is how we  use oteration on map<br />Can you rely on <code>ConcurrentModificationException</code> to catch thread-safety bugs? nope it is totally different thing, thread safety only done by using thread safe versions of the Collections, <code>ConcurrentModificationException</code>  is about modCount problem

<b>Level:</b> 5/10 (Junior+). The fail-fast part is solid: <code>expectedModCount</code> vs <code>modCount</code>, structural changes including <code>sort</code>, and the "remove the second-to-last element" case from 2.9. "No" on relying on CME is right too. But fail-safe was described as <code>it.remove()</code>, <code>CopyOnWriteArrayList</code> was said to use <code>modCount</code>, and the <code>ConcurrentHashMap</code> iterator wasn't known.

<b>Wrong:</b>

- Fail-safe isn't "a workaround with an iterator that keeps updating <code>modCount</code>". That's <code>it.remove()</code> on a fail-fast collection. "Fail-safe" (not an official JCF term) means iterators of concurrent collections that never throw CME because they don't check <code>modCount</code> at all: snapshot or weakly consistent.
- <code>CopyOnWriteArrayList</code> doesn't update <code>modCount</code>. Its iterator works on a snapshot of the array taken when the iterator was created, so it doesn't see changes made during the loop. <code>it.remove()</code> on it throws <code>UnsupportedOperationException</code>.

<b>Missing:</b>

- Examples: fail-fast — <code>ArrayList</code>, <code>HashMap</code>, <code>HashSet</code>, most of <code>java.util</code>. Snapshot — <code>CopyOnWriteArrayList</code>. Weakly consistent — <code>ConcurrentHashMap</code>.
- <code>ConcurrentHashMap</code> iterator (through <code>keySet()</code>/<code>values()</code>/<code>entrySet()</code>, as with any map): walks the live table, may or may not see changes made during the loop, never throws CME.
- Why you can't rely on CME: the <code>modCount</code> check isn't synchronized. It's best effort; no exception doesn't mean no bug.
- <code>Collections.synchronizedList()</code> iterators are fail-fast too: you must loop inside <code>synchronized (list) { ... }</code>.

<b>Repo answer:</b>

<ul>
<li>
It's about how an iterator behaves when the collection changes during iteration — by another thread, or by the same thread but not through the iterator.
</li>
<li>
Fail-fast (<code>ArrayList</code>, <code>HashMap</code>, <code>HashSet</code>, most <code>java.util</code> collections): the collection keeps a counter of structural changes, <code>modCount</code>, and every <code>add</code>/<code>remove</code> increments it. The iterator stores <code>expectedModCount</code> when created and compares it on each <code>next()</code>. If they differ → <code>ConcurrentModificationException</code>. "Structural" because <code>list.set(i, x)</code> doesn't touch the counter: size and structure didn't change, so the iterator won't fail.
</li>
<li>
Snapshot and weakly consistent (<code>CopyOnWriteArrayList</code>, <code>ConcurrentHashMap</code>): "fail-safe" isn't a separate JCF guarantee. These iterators don't throw CME on concurrent changes, but they work differently. The <code>CopyOnWriteArrayList</code> iterator works on a snapshot of the array at creation time and simply won't see changes. The <code>ConcurrentHashMap</code> iterator walks the live table and reflects changes "as it happens": it sees some fresh entries and not others, but a correct state is guaranteed.
</li>
<li>
<p />

1. CME is best effort, not a guarantee. The <code>modCount</code> check isn't synchronized, and in multithreaded code no exception doesn't mean no problem. It's an early bug-detection mechanism, not a synchronization tool.
</li>
<li>
<p />

2. For a normal fail-fast collection, the consistent way to change the structure during this iteration is the iterator's own supported methods (<code>remove()</code>, and for <code>ListIterator</code> also <code>add()</code>/<code>set()</code>), which keep <code>modCount</code> in sync. More in question 9.
</li>
<li>
<p />

3. <code>Collections.synchronizedList()</code> and similar wrappers are not fail-safe: inside they have a normal fail-fast iterator. Iteration must run under manual synchronization on the wrapper itself (<code>synchronized (list) { for (...) }</code>), otherwise you get <code>ConcurrentModificationException</code> or races.
</li>
</ul>

<b>Senior extra:</b>

- Weakly consistent has another side: on <code>ConcurrentHashMap</code>, <code>size()</code>, <code>isEmpty()</code> and <code>containsValue()</code> are only estimates while other threads are updating the map. Don't build logic like "if size() \< limit then put" on them.
- CME also catches single-thread bugs outside loops: since Java 9, <code>HashMap.computeIfAbsent</code> throws CME if the mapping function changes the same map.

<b>Follow-ups:</b>

- [ ] What does "fail-safe" really mean? Name one collection with a snapshot iterator and one with a weakly consistent iterator.
- [ ] A <code>CopyOnWriteArrayList</code> gets a new element while you loop over it. Does the loop see it? What does <code>it.remove()</code> do there?

---

## 2.32 Inserting an element during iteration, and what previous() returns

<b>Question:</b> What does each <code>next()</code> and <code>previous()</code> return, and what's printed at the end? Bonus: what happens if you call <code>it.set("X")</code> right after <code>it.add("B")</code>?

```java
var tasks = new ArrayList<>(List.of("A", "C"));
ListIterator<String> it = tasks.listIterator();
it.next();
it.add("B");
it.next();
it.previous();
it.set("D");
System.out.println(tasks);
```

### Lap 1 — <date start="2026-11-26" />

<b>My answer:</b>

> [it.next](http://it.next)(); - A because it in beginning point to null then head<br />it.add("B"); - B, A, C<br />[it.next](http://it.next)(); - now pinter on A<br />it.previous(); - now on B again<br />it.set("D"); - now it is D, A, C<br />so i then end D, A, C

<b>Level:</b> 2/10 (not there yet). The first <code>next()</code> returning <code>A</code> is right, and so is "the cursor starts before the first element". After that the model breaks: <code>add</code> was taken as "insert at the front" and the cursor as sitting on an element, so every later step is wrong. The bonus wasn't answered.

<b>Wrong:</b>

- <code>add("B")</code> inserts right where the cursor is (before the next element), not at the front. After <code>next()</code> returned <code>A</code>, the cursor is between <code>A</code> and <code>C</code>, so the list becomes <code>[A, B, C]</code> and the cursor ends up after <code>B</code>.
- The second <code>next()</code> returns <code>C</code>, not <code>A</code>.
- <code>previous()</code> right after <code>next()</code> returns the same element again (<code>C</code>) and moves the cursor back before it.
- <code>set("D")</code> replaces the element last returned by <code>next()</code>/<code>previous()</code>, which is <code>C</code>. Output: <code>[A, B, D]</code>, not <code>[D, A, C]</code>.

<b>Missing:</b>

- The model: the cursor is always between elements, never on one. <code>next()</code> jumps over the element on its right and returns it; <code>previous()</code> jumps over the element on its left and returns it.
- Step by step: <code>| A C</code> → <code>next()</code> = A: <code>A | C</code> → <code>add("B")</code>: <code>A B | C</code> → <code>next()</code> = C: <code>A B C |</code> → <code>previous()</code> = C: <code>A B | C</code> → <code>set("D")</code>: <code>A B | D</code>.
- Bonus: <code>set()</code> right after <code>add()</code> throws <code>IllegalStateException</code>: there's no "last returned" element to replace. Same for <code>remove()</code> right after <code>add()</code>.

<b>Repo answer:</b>

- Step by step: <code>next()</code> → <code>A</code>, cursor between <code>A</code> and <code>C</code>; <code>add("B")</code> → <code>A, B | C</code>; <code>next()</code> → <code>C</code>; <code>previous()</code> → also <code>C</code>; <code>set("D")</code> → <code>[A, B, D]</code>.
- In a <code>ListIterator</code> the cursor sits between elements. <code>add</code> inserts right before the next element; the cursor ends up after the inserted one. If <code>next</code> was just called, an immediate <code>previous</code> returns the same element and moves the cursor back. <code>set</code> replaces the element last returned by <code>next</code> or <code>previous</code>.
- <code>set</code> right after <code>add("B")</code>: at that point there's no last element allowed to be replaced, so it's <code>IllegalStateException</code>. All of this assumes a mutable list that supports these operations.

<b>Senior extra:</b>

- <code>nextIndex()</code>/<code>previousIndex()</code> tell you where the cursor is. <code>list.listIterator(list.size())</code> starts at the end: the standard way to loop backwards is <code>while (it.hasPrevious()) it.previous()</code>.
- <code>ListIterator.add</code> is the one case where a <code>LinkedList</code> insert is really O(1), because you already hold the position (see 2.2). On <code>ArrayList</code> it's still O(n): the tail shifts.

<b>Follow-ups:</b>

- [ ] Where is a <code>ListIterator</code> cursor: on an element or between elements? Starting with <code>[A, C]</code>, after <code>next()</code> and <code>add("B")</code>, what's the list, and what does the next <code>next()</code> return?
- [ ] What does <code>previous()</code> return right after <code>next()</code> returned <code>C</code>? Which element does <code>set("D")</code> replace, and what happens with <code>set</code> right after <code>add</code>?

---

## 2.14 Sorting collections: Collections.sort, TimSort, stability and complexity

<b>Question:</b> How do <code>Collections.sort(list)</code> and <code>list.sort(...)</code> work inside? Which algorithm does Java use to sort objects, and which for primitives (<code>Arrays.sort(int[])</code>)? Why are they different? What's the Big O? What does "stable" mean, and why does it matter for objects? Bonus: what's wrong with <code>Comparator&lt;Integer&gt; bad = (a, b) -&gt; a &gt; b ? 1 : -1;</code>?

### Lap 1 — <date start="2026-11-26" />

<b>My answer:</b>

<quote>
<p />

- How do <code>Collections.sort(list)</code> and <code>list.sort(...)</code> work inside? is not the same, all does increasing order
- Which algorithm does Java use to sort objects, and which for primitives (<code>Arrays.sort(int[])</code>)? Why are they different? it uses Comparable , and compareTo method, by default for letters it is alphabetical and for  numbers it is incrasing, <code>Arrays.sort(int[])</code> it is value comparision.
- What's the Big O? What does "stable" mean, and why does it matter for objects?  it depends on sorting algoritm, logn, nlogn, n\^2<br />it only check less or more, what is equal it will treat like -1, it might be bug
</quote>

<b>Level:</b> 2/10 (not there yet). The bonus is right: equal values get -1 instead of 0, so it's a bug. <code>Comparable</code>/<code>compareTo</code> and natural order are relevant too. But the algorithms (TimSort, Dual-Pivot QuickSort), stability and a concrete Big O were missing, and <code>Collections.sort</code> vs <code>list.sort</code> was wrong.

<b>Wrong:</b>

- They're the same: since Java 8 <code>Collections.sort(list)</code> just calls <code>list.sort(null)</code>.
- <code>Comparable</code>/<code>compareTo</code> defines the order, not the algorithm. Objects are sorted with TimSort, primitives with Dual-Pivot QuickSort.
- Sorting can't be O(log n): every element has to be looked at at least once. Java's sorts are O(N log N); TimSort is O(N) on almost-sorted data.

<b>Missing:</b>

- Stable = elements that are equal by the comparator keep their original order. That matters for objects (two different users with the same last name). For primitives it's meaningless, because two equal <code>int</code>s are the same, which is why primitives can use an unstable QuickSort.
- TimSort: a merge sort + insertion sort hybrid that finds already sorted runs and merges them. O(N log N) worst, O(N) best, up to N/2 extra memory.
- The bad comparator breaks the contract (<code>compare(x, x)</code> must be 0, and it must be antisymmetric). TimSort can then throw <code>IllegalArgumentException: Comparison method violates its general contract!</code>. Fix: <code>Integer::compare</code>.
- <code>Arrays.sort(int[])</code> can't take a <code>Comparator</code> (only <code>T[]</code> can). Box first, or use <code>IntStream.sorted()</code>.

<b>Repo answer:</b>

- <code>Collections.sort(list)</code> delegates to <code>list.sort(null)</code> since Java 8. The default <code>List.sort</code> copies the elements into an array, sorts it and writes them back; <code>ArrayList</code> overrides it and sorts its internal array. The algorithm then depends on what's in the array: primitives or objects.
- Objects → TimSort (a hybrid of merge sort and insertion sort, ported from Python, by Tim Peters). It scans for already ordered runs, finishes short runs with insertion sort, then merges runs like merge sort. Worst and average O(N log N), best (almost sorted) O(N). Stable: elements equal by the comparator keep their original relative order. That's critical for objects: two different objects can be "equal" by the comparator, and losing their order breaks multi-level sorting. Cost: up to N/2 extra memory for the merge buffer.
- Primitives → Dual-Pivot QuickSort (<code>Arrays.sort(int[])</code>, <code>long[]</code> etc., by Vladimir Yaroslavskiy). Two pivots split the array into three parts (<code>&lt; p1</code>, between, <code>&gt; p2</code>), so fewer recursive passes than classic QuickSort. The exact algorithm and thresholds depend on the type and the JDK version (insertion sort and other branches; counting sort possible for <code>byte</code>/<code>short</code>/<code>char</code>). The old "always O(N²) worst case" doesn't apply to modern versions: the Java 21 Javadoc says O(N log N) on all inputs. Very cache-friendly (primitives sit densely). Not stable, and that's fine: two equal <code>int</code>s can't be told apart. That's exactly why QuickSort isn't used for objects.
- <code>Arrays.parallelSort()</code> (Java 8+): splits the array, sorts parts in parallel in <code>ForkJoinPool.commonPool</code>, then merges. The gain depends on size, data type, cores and comparison cost; there's no universal threshold.
- Order is either natural (elements implement <code>Comparable</code>, <code>compareTo()</code>) or given by a <code>Comparator</code>, e.g. <code>Comparator.comparing(User::getLastName).thenComparingInt(User::getAge)</code>. The comparator must be a proper order: transitive, antisymmetric, <code>compare(x, x) == 0</code>. If not, TimSort can fail with <code>IllegalArgumentException: Comparison method violates its general contract!</code>. <code>(a, b) -&gt; a &gt; b ? 1 : -1</code> returns -1 instead of 0 for equal elements; correct is <code>Integer::compare</code>.
- Common follow-up: "Why can't you sort an <code>int[]</code> with a comparator?" <code>Arrays.sort</code> overloads with a <code>Comparator</code> only take <code>T[]</code>. Box first (<code>Arrays.stream(ints).boxed()</code>) or use <code>IntStream</code> with <code>sorted()</code>.

<b>Senior extra:</b>

- Never write a comparator as <code>(a, b) -&gt; a - b</code>: for big values the subtraction overflows and the sign flips (e.g. <code>Integer.MIN_VALUE - 1</code>). Use <code>Integer.compare</code> or <code>Comparator.comparingInt</code>.
- Where stability really pays off: the "sort twice" trick. Sort by age first, then by last name: thanks to stability, people with the same last name stay sorted by age. <code>thenComparing</code> does the same in one pass.

<b>Follow-ups:</b>

- [ ] Which algorithm sorts objects and which sorts primitives in Java, and why are they different? What does "stable" mean?
- [ ] What's the Big O of <code>list.sort(...)</code> in the worst case and on almost-sorted data? What can TimSort do with a comparator like <code>(a, b) -&gt; a &gt; b ? 1 : -1</code>?

---

## 2.28 How binarySearch encodes a missing element, and what it needs from the sort order

<b>Question:</b> What does <code>Collections.binarySearch</code> require from the list? What does <code>Collections.binarySearch(List.of(10, 20, 30), 25)</code> return? How do you get the position where 25 should be inserted from that number, and why not just <code>Math.abs(index)</code>? If the list has several equal elements, which one does it find? On a big <code>LinkedList</code>, is binary search still O(log n)?

### Lap 1 — <date start="2026-11-26" />

<b>My answer:</b>

<quote>
sorted list, and returns item if finds with logn BigO<br />How do you get the position where 25 should be inserted from that number? Why not just use <code>Math.abs(index)</code>? by cutting list by half, left and right pointer do the job by comparing and shifting

- If the list has several equal elements, which one does it find? first one it sees
- On a big <code>LinkedList</code>, is binary search still O(log n)? i dont think we can do binary search on linked list, it is not get by index, it gets at least On
</quote>

<b>Level:</b> 4/10 (Junior). "Must be sorted", O(log n) and "a <code>LinkedList</code> costs O(n) because there's no index access" are right. But it returns an index, not the item; the negative return value, the insertion point and the <code>Math.abs</code> trap were missing; and there's no promise about which equal element is found.

<b>Wrong:</b>

- It returns an index, not the item: found → index ≥ 0; not found → a negative number.
- Several equal elements: there's no promise of the first (or last) one. It returns whichever one the halving lands on. For the first one you need a separate lower-bound search.
- You can call it on a <code>LinkedList</code> (it works on any <code>List</code>); it's just slow: O(log n) comparisons, but O(n) steps through the nodes.

<b>Missing:</b>

- Not found → it returns <code>-(insertionPoint) - 1</code>. For 25 the insertion point is 2, so it returns -3. Back: <code>insertionPoint = -index - 1</code>.
- Why not <code>Math.abs</code>: insertion point 0 returns -1, and <code>abs</code> gives 1, which is wrong. The "- 1" is there so "not found, insert at 0" (-1) differs from "found at 0" (0).
- The list must be sorted by the same order (comparator) you search with; otherwise the result is undefined.
- Cost: sorting first is O(N log N) and changes the original order. For frequent inserts plus nearest-value lookups, use <code>TreeSet</code>/<code>TreeMap</code> (<code>floor</code>/<code>ceiling</code>).

<b>Repo answer:</b>

- Binary search needs the input sorted in the same order that's used for searching. Sorting by one comparator and searching by another breaks the precondition; the result doesn't have to be correct. Found → a non-negative index; not found → <code>-(insertionPoint) - 1</code>.
- Example: <code>binarySearch([10, 20, 30], 25)</code> → <code>-3</code>; <code>insertionPoint = -index - 1</code> → <code>2</code>; <code>mutable.add(insertionPoint, 25)</code> → <code>[10, 20, 25, 30]</code>.
- The insertion point is where the missing element can be inserted while keeping the order. Plain <code>Math.abs(index)</code> is wrong: insertion point 0 must also be told apart from a found index 0. With several equal elements the API doesn't promise the first or the last occurrence; range bounds need a separate lower/upper bound algorithm.
- Binary search means O(log N) comparisons, but not necessarily O(log N) access time. On a big <code>LinkedList</code> without <code>RandomAccess</code>, moving the iterator can take O(N) steps. For frequent lookups an array-based list is usually better; for constant inserts and nearest-value search consider <code>TreeSet</code>/<code>TreeMap</code>.
- Common mistake: "speeding up" a search with <code>binarySearch</code> and forgetting the cost of sorting first and how it changes the original order of the data.

<b>Senior extra:</b>

- Inside, <code>Collections.binarySearch</code> picks the version: index-based if the list is <code>RandomAccess</code> or small (under 5000 elements), iterator-based otherwise.
- The famous bug when writing it yourself (e.g. in live coding): <code>mid = (low + high) / 2</code> overflows on huge arrays. The JDK uses <code>(low + high) &gt;&gt;&gt; 1</code>; <code>low + (high - low) / 2</code> works too.

<b>Follow-ups:</b>

- [ ] <code>Collections.binarySearch(List.of(10, 20, 30), 25)</code>: what does it return, how do you get the insertion point from it, and why not <code>Math.abs</code>?
- [ ] The list has several equal elements. Which one does <code>binarySearch</code> find? Can you call it on a <code>LinkedList</code>, and what does it cost?

---

## 2.1 How HashMap works: hashing, buckets, collisions, trees and resize

<b>Question:</b> How does <code>HashMap</code> work inside? Structure (what's in the table, what one node holds); <code>put(key, value)</code> step by step (how the bucket index is computed, what happens on a collision); resize (when and how); trees (when a bucket turns into a tree, and why); Big O of <code>get</code> and <code>put</code>, normal and worst case.

### Lap 1 — <date start="2026-11-26" />

<b>My answer:</b>

<quote>
<p />

- Structure: what's in the table, and what does one node hold? it is array of buckets, bucket/node hold hash, key, value, next like linkedlist
- <code>put(key, value)</code> step by step: how is the bucket index computed, and what happens on a collision? first it calculated last 4 digit hash and finds the index of the bucket then it will check if hash of keys equal hash of last 4 digit and (keys real hash are equal or .equal check of keys) if finds update or insert to last
- Resize: when does it happen, and how does it work? threashhold is 0.75 by default it is 16 and when bucket size is 12 it will grow to 2x
- Trees: when does a bucket turn into a tree, and why? same hash keys of last 4 digit but different jey hash might go to same bocket and  will be added as likedlist untill size is 8 after 9th element added it upgrades to RB Tree, because iteration will be slow on linkedlist
- Big O of <code>get</code> and <code>put</code>, both the normal case and the worst case. get is O1, because it is array of buckets, put is calculate-hash-time+find-index-time+decide-insert-update-time, when we do put most time it is just time to iterate on linked list but when RB tree update it will be fast
</quote>

<b>Level:</b> 6/10 (Junior+). A solid base: the node fields (<code>hash</code>, <code>key</code>, <code>value</code>, <code>next</code>), the index from the low bits, compare the hash then <code>==</code>/<code>equals</code>, update or append to the tail, threshold 12 for 16, grow 2×, treeify on the 9th node in a bucket. Missing: the <code>hash()</code> bit spreading, how resize moves nodes, the 64-bucket condition and the worst-case Big O.

<b>Wrong:</b>

- Not "the last 4 digits": the index is <code>(n - 1) &amp; hash</code>, the lowest log2(n) bits. That's 4 bits only while the table has 16 buckets; at 32 it's 5 bits, and so on.
- Resize happens when the number of entries in the whole map (<code>size</code>) goes over the threshold (12 for 16 buckets), not when one bucket reaches a size.

<b>Missing:</b>

- <code>hash()</code> mixes the bits before the index: <code>h ^ (h &gt;&gt;&gt; 16)</code>, so the high bits also affect the bucket. A <code>null</code> key has hash 0 and goes to bucket 0.
- How resize works: no re-hashing. For each node, one bit (<code>hash &amp; oldCap</code>) decides: stay at <code>index</code> or move to <code>index + oldCap</code>. The table itself is created lazily, on the first <code>put</code>.
- Treeify happens only if the table has at least 64 buckets; otherwise <code>HashMap</code> resizes instead. A tree part turns back into a list at 6 or fewer nodes when a bucket is split during resize.
- Big O: <code>get</code>/<code>put</code> are expected O(1) (<code>put</code> amortized, because of resize). Worst case O(n) with a list; a tree makes it O(log n) for comparable keys, but that's not guaranteed.

<b>Repo answer:</b>

- <code>HashMap</code> is a hash table: an array of buckets (<code>Node&lt;K,V&gt;[] table</code>); each bucket is the head of a linked list, and since Java 8, with many collisions, a red-black tree. <code>Node</code> holds <code>final int hash</code> (cached), <code>final K key</code>, <code>V value</code>, <code>Node next</code>.
- Defaults: <code>DEFAULT_INITIAL_CAPACITY = 16</code> (the array is created lazily on the first <code>put()</code>; size is always a power of two); <code>DEFAULT_LOAD_FACTOR = 0.75</code>; <code>threshold = capacity * loadFactor</code> — above it the array doubles (12 for 16); <code>TREEIFY_THRESHOLD = 8</code> (in OpenJDK 21's normal <code>put</code>, the treeify request comes when a 9th node is added to a list of 8 — not a universal "8 = tree" API rule); <code>UNTREEIFY_THRESHOLD = 6</code> (for tree parts when a bucket splits on resize; normal removal also checks the tree shape); <code>MIN_TREEIFY_CAPACITY = 64</code> (if treeify is requested but the array is under 64, a normal resize happens instead: the collision is almost surely from bad spreading, and growing the table is cheaper).
- Extra hashing: the key's <code>hashCode()</code> isn't used directly. <code>hash()</code> returns <code>(key == null) ? 0 : (h = key.hashCode()) ^ (h &gt;&gt;&gt; 16)</code>. Why: the index is <code>(n - 1) &amp; hash</code>, i.e. only the low <code>log2(n)</code> bits (4 bits for n = 16). If keys differ only in the high bits (typical for bad <code>hashCode</code>s), without mixing they'd all land in one bucket. A <code>null</code> key gets hash 0 and lives in bucket 0 together with any other keys that hash there; only one <code>null</code> key exists because map keys are unique, not because of a special bucket.
- <code>put</code>: 1) compute <code>hash(key)</code>; 2) index <code>i = (n - 1) &amp; hash</code> — the power of two lets a bit mask replace the expensive <code>hash % n</code>; 3) empty bucket → new <code>Node</code>; 4) occupied → walk the chain (list or tree): same hash and equal key (<code>==</code> or <code>equals()</code>) → overwrite the value; otherwise add a new node at the end of the list (Java 8: tail; Java 7 added at the head); 5) a long enough chain calls <code>treeifyBin</code>: with <code>capacity &lt; 64</code> it resizes, otherwise it turns the list into a tree; 6) <code>size &gt; threshold</code> → <code>resize()</code>.
- <code>get</code>: the same <code>hash()</code> and index; check the first node (a first-try hit is the most common case), then walk the chain comparing the hash first, then the key. The hash is stored in the node so <code>hashCode()</code> isn't called again.
- Resize: the array doubles (16 → 32 → 64 …), <code>threshold</code> is recomputed, entries are redistributed. Since Java 8 no re-hashing is needed: one bit, <code>e.hash &amp; oldCap</code>, per node. 0 → stays at the old index; 1 → moves to <code>index + oldCap</code>. Nodes split into two chains (lo and hi) keeping their relative order. In old Java 7 code, unsynchronized concurrent resizes could create cycles in chains. The new transfer doesn't make <code>HashMap</code> thread-safe.
- Red-black trees (Java 8+): with a long chain and enough capacity a balanced tree (<code>TreeNode</code>) appears. For distinct hashes or comparable keys it gives logarithmic lookup. With equal hashes and non-comparable keys, finding an equal key may need to search both branches and stay linear: the tree gives no unconditional O(log N). The threshold 8 comes from the Poisson distribution: with a perfect hash the chance of 8+ entries in one bucket is about 0.00000006 — so trees only appear with a bad <code>hashCode</code> or an intentional attack (hash flooding). Tree order is by hash; with equal hashes keys are compared via <code>Comparable</code>, and if the class isn't comparable, via <code>tieBreakOrder</code> (identity hash code).
- Untreeify: on resize, tree parts of at most 6 nodes turn back into lists. On removal the decision also depends on the tree shape. The gap between 6 and 8 (hysteresis) stops a bucket flipping back and forth around the boundary.
- Why load factor 0.75: a compromise between memory and chain length. At 0.5 fewer collisions but more memory on empty buckets and more resizes; at 1.0 less memory but longer chains and slower lookups. 0.75 is the empirical middle.
- Common follow-up: "What's the complexity of <code>get()</code>?" Expected O(1) with good hash spreading; insertion is amortized expected O(1) because of resize. Worst-case lookup can be O(N), including with a tree when non-comparable keys have bad hashes.

<b>Senior extra:</b>

- Why <code>String</code> keys survive hash flooding: <code>String</code> is <code>Comparable</code>, so the tree can order keys with equal hashes and lookups stay O(log n). For your own key class, implementing <code>Comparable</code> helps the same way.
- <code>hashCode() { return 1; }</code> is legal (the contract holds), but every key lands in one bucket: the map turns into one long chain or tree. Correct is not the same as fast.

<b>Follow-ups:</b>

- [ ] How is the bucket index computed (the exact formula), and what does <code>hash()</code> do to <code>hashCode()</code> first? Why must the table size be a power of two?
- [ ] When does a bucket really turn into a tree (two conditions), and what's the worst-case Big O of <code>get</code>?

---

## 2.33 Why fully iterating two HashMaps of the same size can cost differently

<b>Question:</b> Two <code>HashMap</code>s both hold 50 entries. One was created with <code>new HashMap&lt;&gt;()</code>, the other with <code>new HashMap&lt;&gt;(1_000_000)</code>. Does looping over <code>entrySet()</code> cost the same for both? Why or why not? And how is it different for a <code>LinkedHashMap</code>?

### Lap 1 — <date start="2026-11-26" />

<b>My answer:</b>

> i guess <code>HashMap<>(1_000_000)</code>.<br />is faster because before it needs to think about resizing it will hold the items even with 0.75 capacity<br /><code>new HashMap<>()</code>, nneds to constantly resize and rehash so it is slow<br />entrySet() i think is same for both, LinkedHashMap is sorted hashmap, it stores items as sorted putting will be slow but iterating will be same

<b>Level:</b> 2/10 (not there yet). Answered about <code>put</code> and resizing instead of iteration, and said iteration costs the same, which is the opposite of the point. "The pre-sized map avoids resizes" is true but not what was asked. <code>LinkedHashMap</code> was called sorted.

<b>Wrong:</b>

- Iteration doesn't cost the same. A <code>HashMap</code> iterator walks the whole bucket table, empty buckets included: the cost is O(capacity + size). <code>new HashMap&lt;&gt;(1_000_000)</code> has 1,048,576 buckets (rounded up to a power of two); the default map with 50 entries has 128. So the big one is thousands of times slower to iterate.
- The default map doesn't "constantly resize and rehash": for 50 entries it resizes 3 times (16 → 32 → 64 → 128), and since Java 8 there's no re-hashing (the one-bit split from 2.1).
- <code>LinkedHashMap</code> isn't sorted. It keeps insertion order (or access order). Sorted is <code>TreeMap</code>. And <code>put</code> isn't slow: still O(1), plus linking the entry into a doubly linked list.

<b>Missing:</b>

- <code>LinkedHashMap</code> iteration walks its linked entries: O(size), whatever the capacity. The price is two extra references per entry (<code>before</code>/<code>after</code>).
- The expected O(1) of a single <code>get</code> says nothing about the cost of a full pass over the map.
- Practice: if a map is iterated often (e.g. every second), don't oversize it, and measure. For a rare report, just pick a sensible initial capacity.

<b>Repo answer:</b>

- Say both maps have 50 entries, but the first was created for hundreds of thousands of keys. Iterating a normal <code>HashMap</code> walks the bucket table, empty buckets included. The cost of iterating <code>entrySet()</code> is proportional to the table capacity plus the number of entries. The expected cost of a single <code>get</code> doesn't describe the cost of building a full report.
- If the operation runs every second, measure iteration over a typical and an oversized table, using the key-value pairs in both runs. Keep the number of entries and their distribution the same, so the comparison shows only the capacity change.
- <code>LinkedHashMap</code> iterates over linked entries; its cost is proportional to the map size. For that it stores extra links. For a rare report it's usually simpler to start with a sensible initial capacity for a normal map.

<b>Senior extra:</b>

- <code>HashMap</code> never shrinks. If a map once held a million entries and you <code>remove</code> them or call <code>clear()</code>, the table stays big: iteration (and <code>clear()</code> itself) stays O(capacity). To shrink, create a new map: <code>map = new HashMap&lt;&gt;(map)</code>.
- <code>containsValue()</code> has the same cost: it scans the whole table, O(capacity + size), unlike <code>containsKey()</code>.

<b>Follow-ups:</b>

- [ ] Two <code>HashMap</code>s with 50 entries, one created with capacity 1,000,000. Why is iterating its <code>entrySet()</code> slower, and what's the cost formula?
- [ ] Is <code>LinkedHashMap</code> sorted? What order does it keep, and why doesn't its iteration depend on capacity?

---

## 2.11 Requirements for objects used as HashMap keys

<b>Question:</b> What does an object need to be a good <code>HashMap</code> key? What does this print, and why? Where is the entry now, can you <code>remove</code> it, and does a resize fix it? Bonus: can you use an <code>int[]</code> as a key?

```java
class Key {
    int id;
    Key(int id) { this.id = id; }
    @Override public int hashCode() { return id; }
    @Override public boolean equals(Object o) {
        return o instanceof Key k && k.id == id;
    }
}

Map<Key, String> map = new HashMap<>();
Key key = new Key(1);
map.put(key, "value");
key.id = 42;
System.out.println(map.get(key));
```

### Lap 1 — <date start="2026-11-26" />

<b>My answer:</b>

> id should be final, we cannot use mutable key for hashmap, it is bad. and hashcode and equals must use the same fields and must be consistant<br />System.out.println(map.get(key)); it is null now, because hashcode changed and not equal to existing one<br />we can remove by reassigning to 1 and remove, Does a resize fix it? it might fixt because each resize will cause reindexing and at some point get might work<br />int\[\] i dont think so, i think because we cannot basically do equals and hashcode on this, only using Arrays it might work

<b>Level:</b> 7/10 (Middle). The core is right: fields used by the key must not change, <code>get</code> returns <code>null</code> because the new hash points to another bucket, and "set <code>id</code> back to 1, then <code>remove</code>" really works. Wrong on resize (it never re-reads <code>hashCode()</code>), and the <code>int[]</code> and "same fields" points were half right.

<b>Wrong:</b>

- Resize doesn't fix it. Resize places nodes by the hash cached in the <code>Node</code> at <code>put</code> time and never calls <code>key.hashCode()</code> again, so the entry stays where hash 1 puts it. Even if <code>get</code> landed in that bucket, it compares the stored hash (1) with the new one (42) first, so it would still return <code>null</code>.
- "equals and hashCode must use the same fields": the real rule is one-way. Objects equal by <code>equals()</code> must have the same <code>hashCode()</code>. <code>hashCode()</code> may use fewer fields (even a constant is legal, just slow). The bug is a field in <code>hashCode()</code> that <code>equals()</code> doesn't use.
- An <code>int[]</code> can be a key (it compiles and works), but by identity: <code>equals()</code>/<code>hashCode()</code> come from <code>Object</code>, so only the very same array reference finds the value. Another array with the same content is a different key.

<b>Missing:</b>

- Full immutability isn't required: only the fields used in <code>equals()</code>/<code>hashCode()</code> must not change while the object is a key.
- The lost entry is still in the map (<code>size()</code> counts it), so it's a memory leak. <code>get</code>/<code>remove</code> with the changed key can't reach it, but iteration still sees it: <code>entrySet().removeIf(...)</code> or <code>iterator.remove()</code> can remove it.
- Good keys in practice: <code>String</code>, <code>Integer</code>, value classes and records with immutable fields. For array content as a key, use <code>List.of(...)</code> or a wrapper with <code>Arrays.equals</code>/<code>Arrays.hashCode</code>.
- Records: the component references are final, but a <code>List</code> or array inside can still change.

<b>Repo answer:</b>

- A <code>HashMap</code> key must implement <code>equals()</code>/<code>hashCode()</code> correctly and must not change the state lookup depends on while it's used as a key. Full immutability isn't required: changing a field that doesn't affect equality and the hash is fine. The compiler doesn't check this; it comes from how a hash table works.
- Requirements: equality and hash are consistent (exactly the same set of fields isn't required; a constant hash is legal but inefficient); keys equal by <code>equals()</code> must have the same <code>hashCode()</code> (not the other way round — collisions are legal); fields used in <code>equals()</code>/<code>hashCode()</code> must not change while the object is a key in the map.
- In the example <code>get</code> prints <code>null</code>: the element is "lost". On <code>put()</code> the key went into a bucket by the old hash. After the change, <code>get()</code> computes the new <code>hashCode()</code> and goes to another bucket — the entry isn't there. The entry itself didn't go anywhere: it sits in the old bucket, unreachable for both <code>get()</code> and <code>remove()</code>. In effect it's a leak. <code>resize()</code> doesn't fix it: it moves entries by the hash stored in the node, without recomputing <code>key.hashCode()</code>.
- A separate trap: arrays as keys. Their <code>equals()</code>/<code>hashCode()</code> are inherited from <code>Object</code> and compare references. Two arrays with the same content are different keys; you can get the value only with the very same reference.
- So in practice keys are <code>String</code>, <code>Integer</code> and value classes with stable equality. In a record the component references are final, but the contents of a list or array inside stay mutable; that has to be handled separately.

<b>Senior extra:</b>

- The same trap in sets: <code>set.add(obj)</code>, change a field, and <code>set.contains(obj)</code> is <code>false</code>, while <code>set.add(obj)</code> adds a "duplicate". In a <code>TreeMap</code>/<code>TreeSet</code>, changing a field used by <code>compareTo</code> breaks the tree order the same way.
- Classic JPA bug: an entity with <code>equals()</code>/<code>hashCode()</code> on a generated <code>id</code> (or Lombok <code>@Data</code> on all fields) is put into a <code>HashSet</code> before <code>persist</code>. After <code>persist</code> the <code>id</code> is set, the hash changes, and the entity "disappears" from the set.

<b>Follow-ups:</b>

- [ ] After <code>key.id = 42</code>, can a resize ever make <code>map.get(key)</code> work again? What does resize use to place a node, and what does <code>get</code> compare first?
- [ ] Can you use an <code>int[]</code> as a <code>HashMap</code> key? What happens with two different arrays with the same content, and how do you make content-based keys?

---

## 2.7 How HashSet works and why there's a plain HashMap inside

<b>Question:</b> How does <code>HashSet</code> work under the hood? What does it keep inside, and how does <code>add()</code> know whether to return <code>true</code> or <code>false</code>? How are <code>LinkedHashSet</code>, <code>TreeSet</code> and <code>EnumSet</code> built in comparison? Bonus: why does iterating over a <code>HashSet</code> seem to give a random order?

### Lap 1 — <date start="2026-11-27" />

<b>My answer:</b>

> hashset under the hood uses hashmap, it uses hashmap key unique tech and creates hashmap, all the values will be set dummy<br />adding will be instant, and adding to hashmap and item will be key and value is dummy<br /><code>true</code> if add() inside it is map get and is get is null it return true, else false<br />LinkedHashSet only keeps entry sort, <code>TreeSet</code> can be sorted giving comparable or comparator, <code>EnumSet</code> idk<br />why does iterating over a <code>HashSet</code> seem to give a random order? i think under the hood it is actually hashmap and hashmap has no order

<b>Level:</b> 6/10 (Junior+). The core is right: a <code>HashMap</code> inside, the element is the key, the value is a dummy, and <code>TreeSet</code> sorts by <code>Comparable</code> or a <code>Comparator</code>. Wrong on how <code>add()</code> decides (it's <code>put</code>, not <code>get</code>), <code>EnumSet</code> not known, and the backing maps of <code>LinkedHashSet</code>/<code>TreeSet</code> not named.

<b>Wrong:</b>

- <code>add()</code> doesn't call <code>get</code>. It's one call: <code>return map.put(e, PRESENT) == null;</code>. <code>put</code> returns the old value: <code>null</code> means the element is new (<code>true</code>), <code>PRESENT</code> means it was already there (<code>false</code>).
- Wording: <code>LinkedHashSet</code> keeps <b>insertion order</b>, it doesn't sort anything.

<b>Missing:</b>

- <code>LinkedHashSet</code> wraps a <code>LinkedHashMap</code>, <code>TreeSet</code> wraps a <code>TreeMap</code> (so <code>O(log n)</code>, not <code>O(1)</code>).
- <code>EnumSet</code> is not a map at all: it's a bit mask (one <code>long</code> for up to 64 constants), and it iterates in the enum's declaration order.
- The order isn't really random: it's the bucket order of the inner <code>HashMap</code>, set by the hash codes and the table size, so it can change after a resize.
- The elements need the same correct <code>equals()</code>/<code>hashCode()</code> as <code>HashMap</code> keys (a changed element gets lost in the set, like in 2.11).

<b>Repo answer:</b>

- <code>HashSet</code> isn't its own data structure. It's a thin wrapper over <code>HashMap</code>: a field <code>private transient HashMap&lt;E,Object&gt; map</code>. The element becomes the key, and the value is one shared constant dummy, <code>PRESENT</code>.
- <code>add()</code>, <code>remove()</code>, <code>contains()</code> just delegate to <code>map.put()</code>, <code>map.remove()</code>, <code>map.containsKey()</code>. So you get the same <code>O(1)</code> and the same <code>equals()</code>/<code>hashCode()</code> requirements as for <code>HashMap</code> keys.
- The dummy is there so <code>add()</code> can return a <code>boolean</code>: if the element wasn't there, <code>map.put()</code> returns <code>null</code> (result <code>true</code>); if it was, it returns <code>PRESENT</code> (result <code>false</code>).
- The whole family works the same way: <code>LinkedHashSet</code> wraps <code>LinkedHashMap</code> (insertion order), <code>TreeSet</code> wraps <code>TreeMap</code> (sorted order, <code>O(log N)</code>).
- <code>EnumSet</code> is the exception: not a wrapper over a map but a bit mask (one <code>long</code> if there are at most 64 constants). Adding or checking one constant uses its bit; whole-set operations work on a few machine words; iteration follows the enum declaration order. Rule: <code>EnumMap</code> for enum map keys (see 2.10), <code>EnumSet</code> for enum sets.
- Common follow-up: why the order of a <code>HashSet</code> looks random. It's the bucket order of the inner <code>HashMap</code>: it depends on the elements' hash codes and changes after a resize.

<b>Senior extra:</b>

- <code>TreeSet</code> finds duplicates with <code>compareTo</code>/<code>compare</code>, not <code>equals</code>. <code>new BigDecimal("1.0")</code> and <code>new BigDecimal("1.00")</code>: a <code>HashSet</code> keeps both (<code>equals</code> checks the scale), a <code>TreeSet</code> keeps one (<code>compareTo</code> returns 0).
- <code>new HashSet&lt;&gt;(100)</code> sets a capacity, not "room for 100": with load factor 0.75 the table of 128 resizes at the 97th element. Since Java 19, <code>HashSet.newHashSet(100)</code> computes the right capacity for you.
- Inside, <code>EnumSet</code> is <code>RegularEnumSet</code> (one <code>long</code>) or <code>JumboEnumSet</code> (a <code>long[]</code>, for more than 64 constants). Every <code>HashSet</code> element costs a whole <code>HashMap.Node</code>, so for many small ints a <code>BitSet</code> is far smaller.

<b>Follow-ups:</b>

- [ ] What does <code>map.put</code> return, and why does <code>HashSet.add</code> need only one <code>put</code> call instead of a <code>get</code> and then a <code>put</code>?
- [ ] How is an <code>EnumSet</code> stored inside, and what changes when the enum has more than 64 constants?

---

## 2.34 Printing repeated values once each, in the right order

<b>Question:</b> You have a <code>List&lt;String&gt; values</code>. Write code that returns every value that appears more than once, with each one listed only once. Before you write it: for the input <code>[A, B, B, A]</code>, what order should the result be in? Then give the code for that order, plus its time and memory cost.

<b>Clarifying question (his):</b>

> so i have list with duplicate value and i need to make it like Set?

Clarified: not deduplicating the whole list. Only values seen 2+ times, each once (<code>[A, B, C, B, A, A]</code> → <code>A</code> and <code>B</code>, no <code>C</code>).

### Lap 1 — <date start="2026-11-30" />

<b>My answer:</b>

> i would use map, key as letter and value as count, the get only count >1, and order it random with this. memory On time On<br />list = a, b, b, a<br /><code>HashMap&lt;String, Integer&gt; m</code><br />list.foreach() \{<br />   m.put(i, m.getOrDefault(i, 0) + 1);<br />\}<br /><br />m.forach if(value > 1) sout(i)

<b>Level:</b> 5/10 (Junior+). The counting map works and is linear, and the cost is right. But the question was about the order, and "random" skips it: he didn't ask which order is needed, and didn't show how to get <code>[A, B]</code> or <code>[B, A]</code>.

<b>Wrong:</b>

- Wording: <code>HashMap</code> order is not "random", it's unspecified (bucket order, see 2.7). It can change after a resize, so you can't promise any order with it.

<b>Missing:</b>

- Order is the point of the question. For <code>[A, B, B, A]</code> there are two fair answers: by first appearance <code>[A, B]</code>, or by when the repeat is found <code>[B, A]</code> (<code>B</code> repeats first). Ask which one is needed.
- First-appearance order: the same counting code with a <code>LinkedHashMap</code> gives <code>[A, B]</code>.
- Repeat-found order: two sets, <code>if (!seen.add(v)) repeats.add(v);</code> with <code>seen</code> a <code>HashSet</code> and <code>repeats</code> a <code>LinkedHashSet</code> gives <code>[B, A]</code>. It uses the <code>add()</code> boolean from 2.7.
- Memory is <code>O(number of distinct values)</code>, time is <code>O(n)</code> on average. Calling <code>Collections.frequency(values, v)</code> for each element is the trap: <code>O(n²)</code>.

<b>Repo answer:</b>

- First clarify when a value should go into the result. For <code>[A, B, B, A]</code> the repeat of <code>B</code> is found first, but the list starts with <code>A</code>.
- Two sets: <code>seen</code> (<code>HashSet</code>) and <code>repeats</code> (<code>LinkedHashSet</code>); for each value, <code>if (!seen.add(value)) repeats.add(value);</code>. Result <code>[B, A]</code>. The first set says if the value was seen; the second keeps the order in which repeats were found and skips the third and later matches.
- If you need the order of <b>first appearance</b>, collect counts into a <code>LinkedHashMap</code> in one pass, then print keys with count > 1: <code>[A, B]</code>.
- Both need memory for the number of distinct values; with a normal hash spread the time is linear. <code>Collections.frequency(values, v)</code> for each element counts again every time, which turns one pass into quadratic work on a big list.

<b>Senior extra:</b>

- <code>m.merge(v, 1, Integer::sum)</code> is the idiomatic counter: one call instead of <code>getOrDefault</code> + <code>put</code>.
- With streams, <code>Collectors.groupingBy(Function.identity(), Collectors.counting())</code> uses a <code>HashMap</code>, so the order is lost. Pass <code>LinkedHashMap::new</code> as the map factory to keep first-appearance order.

<b>Follow-ups:</b>

- [ ] For <code>[A, B, B, A]</code>, write the version that returns <code>[B, A]</code> (the order in which repeats are found) using two sets.
- [ ] When you <code>put</code> a key that is already in a <code>LinkedHashMap</code> (insertion order), does the key move to the end? Why does that make the counting version give <code>[A, B]</code>?

---

## 2.5 HashMap vs TreeMap vs LinkedHashMap

<b>Question:</b> How do <code>HashMap</code>, <code>LinkedHashMap</code> and <code>TreeMap</code> differ? Cover the structure inside each one, iteration order, cost of <code>get</code>/<code>put</code>, <code>null</code> keys, and what each one needs from the key. Bonus: you put a key that isn't <code>Comparable</code> into a <code>TreeMap</code> with no <code>Comparator</code>. When exactly does it fail, and with what exception?

### Lap 1 — <date start="2026-11-30" />

<b>My answer:</b>

> hashmap<br />it is array of buckets, each bucket is linkedlist by default, the after 8 hash collision, it grows to RB Tree, 0.75 th, 16 buvket by default, grows 2x bucket count<br />order is not garanteed, it is order of buckets, but buckets get reordered after size grow<br />get O1, put, O1 or On when we need to upgrade to tree<br />null jey allowed only once<br />all need rule of hashcode and equals, equal objects must have same hashcode and same hashcode dont mean equal object<br /><br /><code>LinkedHashMap</code> like hashmap, but jeeps insertion order, inside it uses linkedlist, with pointer, null only once allowed<br /><br /><code>TreeMap</code> like hashmap but inside it uses tree, it stores values as tree, always ordered, we can give treemap custom comparator, or make our objects implement comparable for general order

<b>Level:</b> 6/10 (Junior+). <code>HashMap</code> is solid (buckets, treeify, 0.75, 16, doubling, bucket order, <code>null</code> key, the <code>equals</code>/<code>hashCode</code> contract) and <code>LinkedHashMap</code> is right in short. <code>TreeMap</code> is thin: no <code>O(log n)</code>, no <code>null</code> rule, no navigation, and the bonus wasn't answered. One wrong fact on the cost of <code>put</code>.

<b>Wrong:</b>

- The <code>O(n)</code> <code>put</code> is the <b>resize</b> (every entry moves into a table twice as big), not the move to a tree. Treeifying touches one bucket of about 8 nodes. That's why <code>put</code> is amortized <code>O(1)</code>.
- Treeify happens when a node is added to a bucket that already has 8 nodes (it gets its 9th), and only if the table has at least 64 buckets. Below 64, <code>HashMap</code> doubles the table instead, even when <code>size</code> is far below the 0.75 threshold. Example, 11 keys with the same hash in a new map: 9th → table 32, 10th → 64, 11th → tree.
- Wording: <code>TreeMap</code> isn't "like hashmap": there's no hashing and no buckets, it never calls <code>hashCode()</code> or <code>equals()</code>. It only uses <code>compareTo</code>/<code>compare</code>.

<b>Missing:</b>

- <code>TreeMap</code> is a red-black tree: <code>get</code>/<code>put</code>/<code>remove</code> are <code>O(log n)</code>, and it has navigation (<code>firstKey</code>, <code>lastKey</code>, <code>floorKey</code>, <code>ceilingKey</code>, <code>subMap</code>) that hash maps don't have.
- <code>null</code> key in <code>TreeMap</code>: <code>NullPointerException</code> with natural ordering; allowed only if your <code>Comparator</code> handles <code>null</code>.
- <code>LinkedHashMap</code>: a doubly linked list (<code>before</code>/<code>after</code>) through all entries, and an access-order mode (<code>accessOrder=true</code>) for an LRU cache (2.15). Costs a bit more memory.
- Bonus: a non-<code>Comparable</code> key without a <code>Comparator</code> fails on the <b>first</b> <code>put</code> with <code>ClassCastException</code> (since Java 7).

<b>Repo answer:</b>

- Three maps with different order and cost guarantees:
  - Structure: <code>HashMap</code> a hash table; <code>LinkedHashMap</code> a hash table + doubly linked list; <code>TreeMap</code> a red-black tree.
  - Order: not defined; insertion or access order; sorted by key.
  - <code>get</code>/<code>put</code>: <code>O(1)</code> amortized; <code>O(1)</code> amortized; <code>O(log N)</code>.
  - <code>null</code> key: one allowed; one allowed; only if the <code>Comparator</code> allows <code>null</code> (natural ordering → <code>NullPointerException</code>).
  - Key needs: <code>equals</code>/<code>hashCode</code>; <code>equals</code>/<code>hashCode</code>; <code>Comparable</code> or a <code>Comparator</code>.
- <code>HashMap</code> is the default choice: the fastest, but the iteration order isn't guaranteed and can change after a resize.
- <code>LinkedHashMap</code> adds <code>before</code>/<code>after</code> links to the <code>HashMap</code> nodes, joining all entries into a doubly linked list. Iteration is in insertion order; with <code>accessOrder=true</code> it's in last-access order, which is how you build an LRU cache (2.15). The price is a bit more memory and work per operation.
- <code>TreeMap</code> keeps keys always sorted, by natural ordering (<code>Comparable</code>) or by a <code>Comparator</code> from the constructor. Search, insert and delete are <code>O(log N)</code>. It gives navigation: <code>firstKey()</code>, <code>lastKey()</code>, <code>floorKey()</code>, <code>ceilingKey()</code>, <code>subMap()</code> (see 2.16).
- Common follow-up: a key that isn't <code>Comparable</code> and no comparator. Since Java 7 the very first <code>put()</code> fails: inserting into an empty tree does a check <code>compare(key, key)</code>, so <code>ClassCastException</code> comes at once. "The first <code>put()</code> works, the second fails" was true only in Java 6.

<b>Senior extra:</b>

- Iteration cost differs: <code>HashMap</code> walks the whole table, <code>O(capacity + size)</code> (2.33), while <code>LinkedHashMap</code> walks its list, <code>O(size)</code>. A huge, mostly empty <code>HashMap</code> is slow to iterate; a <code>LinkedHashMap</code> isn't.
- Tree bins in <code>HashMap</code> sort nodes by hash, then by <code>compareTo</code> if the keys are <code>Comparable</code>. Keys that aren't <code>Comparable</code> and have the same hash can still make lookups in that bucket slow, so making keys <code>Comparable</code> helps worst-case speed.
- There's no thread-safe <code>TreeMap</code>. For a sorted map shared between threads, use <code>ConcurrentSkipListMap</code> (also <code>O(log n)</code>, with the same navigation methods).

<b>Follow-ups:</b>

- [ ] What makes <code>HashMap.put</code> sometimes <code>O(n)</code>, and why is it still called amortized <code>O(1)</code>? When does a bucket turn into a tree, and what happens instead when the table is small?
- [ ] On a <code>TreeMap</code> with natural ordering, what does <code>put(null, v)</code> do? With a key class that isn't <code>Comparable</code> and no <code>Comparator</code>, which <code>put</code> fails and with what exception?

---

## 2.35 A permission set with EnumSet that gets no extra right after an update

<b>Question:</b> You have <code>enum Action { READ, COMMENT, DELETE }</code>. Guests can <code>READ</code> and <code>COMMENT</code>. Trial users get everything guests have, minus <code>COMMENT</code>. (1) Write both permission sets with <code>EnumSet</code>, so that changing the trial set never changes the guest set. (2) Tomorrow someone adds <code>EXPORT</code> to the enum. With your code, do guests get it? Is there another way to write the same guest set today that would give them <code>EXPORT</code> by accident? (3) How would you hand the guest permissions to other code that should only check them, not change them?

### Lap 1 — <date start="2026-11-30" />

<b>My answer:</b>

> idk, when is enumset never ever used in my life

<b>Level:</b> 0/10 (not there yet). No answer: he has never used <code>EnumSet</code> (same gap as in 2.7).

<b>Wrong:</b> none

<b>Missing:</b>

- <code>EnumSet</code> is a <code>Set</code> of enum constants stored as bits. You make one with factory methods: <code>EnumSet.of(...)</code>, <code>noneOf(Action.class)</code>, <code>allOf(Action.class)</code>, <code>copyOf(set)</code>, <code>complementOf(set)</code>, <code>range(a, b)</code>.
- Copy, don't assign: <code>EnumSet.copyOf(guest)</code>, then <code>remove(COMMENT)</code>. <code>trial = guest</code> makes both variables point to one mutable set.
- List allowed rights explicitly, so a new <code>EXPORT</code> stays off. <code>complementOf(EnumSet.of(DELETE))</code> is the same set today but turns <code>EXPORT</code> on after the update.
- For code that should only check: hand out <code>Set.copyOf(guest)</code>.

<b>Repo answer:</b>

```java
enum Action { READ, COMMENT, DELETE }
EnumSet<Action> guest = EnumSet.of(Action.READ, Action.COMMENT);
EnumSet<Action> trial = EnumSet.copyOf(guest);
trial.remove(Action.COMMENT);
```

- Now the guest still has two permissions and the trial user has one. <code>trial = guest</code> instead of copying would give both variables one shared mutable set. At an API boundary you can return <code>Set.copyOf(guest)</code> if the calling code may only check permissions.
- Check for model changes: tomorrow <code>EXPORT</code> appears. With the permissions listed explicitly, the guest keeps it switched off. <code>EnumSet.complementOf(EnumSet.of(Action.DELETE))</code> builds the same set today, but after the update it switches <code>EXPORT</code> on automatically. For a "grant access explicitly" model that's a big difference.

<b>Senior extra:</b>

- Where you meet it in real code: servlet filter registration takes <code>EnumSet&lt;DispatcherType&gt;</code> (<code>EnumSet.of(DispatcherType.REQUEST)</code>), NIO <code>Files.newByteChannel(path, EnumSet.of(StandardOpenOption.CREATE, StandardOpenOption.WRITE))</code>, and file permissions come back as a <code>Set&lt;PosixFilePermission&gt;</code>. Checks like <code>granted.containsAll(required)</code> are bit operations, so they're very fast.
- <code>Collections.unmodifiableSet(guest)</code> is only a read-only <b>view</b>: if someone changes <code>guest</code>, the view changes too. <code>Set.copyOf(guest)</code> is a real immutable copy (but no longer an <code>EnumSet</code>).
- Storing such a set with JPA (<code>@ElementCollection</code>), use <code>@Enumerated(EnumType.STRING)</code>, not <code>ORDINAL</code>: adding a constant in the middle of the enum shifts the ordinals and silently changes everyone's rights.

<b>Follow-ups:</b>

- [ ] Write <code>guest</code> = <code>READ</code> + <code>COMMENT</code> and <code>trial</code> = <code>guest</code> minus <code>COMMENT</code> with <code>EnumSet</code>, so changing <code>trial</code> doesn't touch <code>guest</code>. What goes wrong with <code>trial = guest</code>?
- [ ] After <code>EXPORT</code> is added, which one gives guests <code>EXPORT</code>: <code>EnumSet.of(READ, COMMENT)</code> or <code>EnumSet.complementOf(EnumSet.of(DELETE))</code>? Which is safer for permissions, and why?

---

## 2.15 LinkedHashMap: insertion order, access order and an LRU cache out of the box

<b>Question:</b> <code>LinkedHashMap</code> has two ordering modes. What are they, and how do you pick one? Build an LRU cache on top of <code>LinkedHashMap</code> that holds at most N entries. Bonus: several threads call only <code>get()</code> on an access-order <code>LinkedHashMap</code>, and nobody calls <code>put</code>. Is that safe? Why or why not?

### Lap 1 — <date start="2026-11-30" />

<b>My answer:</b>

<quote>
<p />

1. insertion order and  order by key, by default it is insertion order, but we can give comparator for order by key<br />2. LRU cache is about keeping the recent accesed item early. so we cannot just use linkedlist because removing from middle and traversing will kill performance. so we use linkedhashmap as key is some generated id of object and it holds generated id of next object, so when we get middle item we just remove the item and add before first, for that we keep reference to first item<br />3. okay, we have LinkedHashMap and doing get is slow, traversing cost is On, it is bad we only have get calls, so there is get call cuncurrent, i guess no problem with get with concurrent calls
</quote>

<b>Level:</b> 3/10 (Junior). Insertion order as the default is right, and the LRU idea (a hash map pointing into a linked list, so you can move an item from the middle in <code>O(1)</code>) is exactly how <code>LinkedHashMap</code> is built. But the second mode is wrong, the real API (<code>accessOrder=true</code> + <code>removeEldestEntry</code>) is missing, <code>get</code> isn't <code>O(n)</code>, and concurrent <code>get</code> is not safe.

<b>Wrong:</b>

- The second mode is <b>access order</b>: <code>new LinkedHashMap&lt;&gt;(16, 0.75f, true)</code>. <code>LinkedHashMap</code> takes no comparator; "sorted by key" is <code>TreeMap</code>.
- <code>get</code> is <code>O(1)</code>, not <code>O(n)</code>: the hash table finds the entry, and moving it to the end of the list is just relinking <code>before</code>/<code>after</code>.
- Concurrent <code>get</code> on an access-order map is <b>not</b> safe. Each <code>get</code> moves the entry to the end of the list, so it writes links. Two threads doing that at once can break the list.

<b>Missing:</b>

- LRU in a few lines: extend <code>LinkedHashMap</code>, call <code>super(16, 0.75f, true)</code>, override <code>removeEldestEntry</code> to return <code>size() &gt; maxSize</code>. By default it returns <code>false</code> (never evicts).
- In access order, <code>get()</code> and a repeated <code>put()</code> of an existing key move the entry to the end; the head is the least recently used and is evicted first.
- For a thread-safe LRU: <code>Collections.synchronizedMap(...)</code> around it, or a library like Caffeine.

<b>Repo answer:</b>

- <code>LinkedHashMap</code> extends <code>HashMap</code> and adds <code>before</code>/<code>after</code> links to each entry, joining all of them into a doubly linked list. The hash table gives the same <code>O(1)</code> <code>get</code>/<code>put</code>; the list gives a predictable iteration order.
- Two modes, picked in the constructor: insertion order (default, <code>new LinkedHashMap&lt;&gt;()</code>) and access order (<code>new LinkedHashMap&lt;&gt;(16, 0.75f, true)</code>), where every <code>get()</code> moves the entry to the "fresh" end.
- Insertion order: iteration follows <code>put()</code> order, useful when you need a map with stable iteration (for example, printing a config).
- Access order: any access (including <code>get()</code> and a repeated <code>put()</code> of an existing key) moves the entry to the end of the list. The least recently used entries end up at the start.
- LRU cache with no logic of your own, just one overridden method:

```java
class LruCache<K, V> extends LinkedHashMap<K, V> {
    private final int maxSize;

    LruCache(int maxSize) {
        super(16, 0.75f, true);   // accessOrder = true
        this.maxSize = maxSize;
    }

    @Override
    protected boolean removeEldestEntry(Map.Entry<K, V> eldest) {
        return size() > maxSize;  // return true and the oldest entry is removed
    }
}
```

- By default <code>removeEldestEntry</code> always returns <code>false</code> (never evicts anything).
- Interview trap: <code>LinkedHashMap</code> isn't thread-safe, and in access-order mode even <code>get()</code> is a structural modification (it relinks the list), so even <code>get()</code> can invalidate an existing iterator. CME is best effort; not getting one doesn't make access thread-safe. For a concurrent LRU use <code>ConcurrentHashMap</code> + your own logic, or Caffeine.

<b>Senior extra:</b>

- Your design (a <code>HashMap&lt;K, Node&gt;</code> + your own doubly linked list with dummy head and tail) is the classic answer when the interviewer says "no <code>LinkedHashMap</code>" (LeetCode 146 "LRU Cache"). <code>LinkedHashMap</code> is the same thing, already written.
- Trap in single-threaded code too: looping over an access-order map's <code>keySet()</code> and calling <code>map.get(key)</code> inside the loop throws <code>ConcurrentModificationException</code>, because each <code>get</code> changes the order.
- In Spring, <code>Collections.synchronizedMap</code> puts one lock on every <code>get</code>, which becomes a bottleneck under load. The usual choice is Caffeine (<code>spring.cache.caffeine.spec=maximumSize=500,expireAfterAccess=10m</code>): reads don't take a global lock, and its eviction policy (W-TinyLFU) gets a better hit rate than plain LRU.

<b>Follow-ups:</b>

- [ ] Write the <code>LruCache</code> class on top of <code>LinkedHashMap</code>: which constructor do you call, which method do you override, and what does that method return by default?
- [ ] Why can two threads that only call <code>get()</code> break an access-order <code>LinkedHashMap</code>, and how would you make an LRU cache thread-safe?

---

## 2.16 TreeMap and NavigableMap: the red-black tree and navigation methods

<b>Question:</b> How is <code>TreeMap</code> built inside, and what do <code>get</code>, <code>put</code> and <code>remove</code> cost? How does it decide that two keys are the same key? Take a <code>TreeMap</code> with the keys 10, 20 and 30. What do <code>floorKey(25)</code>, <code>ceilingKey(25)</code>, <code>higherKey(20)</code>, <code>headMap(20)</code> and <code>subMap(10, 30)</code> return? Are those sub-maps copies?

### Lap 1 — <date start="2026-11-30" />

<b>My answer:</b>

> Tree map is map uses trees for construction inside. It uses tree structure and it uses red black tree for tree map. And forget its slogan. It's a typical binary search, and for put it's still login because we need to traverse for put, and remove is O1 because when we do put, it's not the same as hash map. A tree map has to keep structure of tree, and the roots should be kept. Because of that, put is login. So for floor key 25, we get 20. Ceiling key 25, we get 30. Hierarchy 20, we get 25. We get not 25, we get 30. For head map, I don't know, it's head map, sub maps, we get 20.

(Voice input: "login" = log n, "forget its slogan" = "for get it's log n", "Hierarchy 20" = <code>higherKey(20)</code>.)

<b>Level:</b> 5/10 (Junior+). Red-black tree, <code>O(log n)</code> <code>get</code>/<code>put</code>, and <code>floorKey</code>/<code>ceilingKey</code>/<code>higherKey</code> are right. Wrong on <code>remove</code> and <code>subMap</code>; missing how a "same key" is decided, <code>headMap</code>, and that the sub-maps are live views.

<b>Wrong:</b>

- <code>remove</code> is <code>O(log n)</code>, not <code>O(1)</code>: it has to find the node and then rebalance the tree, just like <code>put</code>.
- <code>subMap(10, 30)</code> returns <code>{10, 20}</code>: <code>from</code> is included, <code>to</code> is not, so the range is <code>[10, 30)</code>.
- Wording: "binary <b>search tree</b>" (self-balancing), not "binary search".

<b>Missing:</b>

- Same key = <code>compareTo</code>/<code>compare</code> returns 0. <code>equals()</code> and <code>hashCode()</code> aren't used at all, so <code>new BigDecimal("1.0")</code> and <code>new BigDecimal("1.00")</code> overwrite each other.
- <code>headMap(20)</code> = <code>{10}</code>: keys strictly less than 20.
- The sub-maps are live views, not copies: changes show both ways.
- Why <code>O(log n)</code> even in the worst case: rotations and recoloring after insert/delete keep the height about <code>log n</code>. A plain binary search tree fed sorted keys turns into a list (<code>O(n)</code>).

<b>Repo answer:</b>

- <code>TreeMap</code> is a balanced red-black tree (a self-balancing binary search tree: rotations and recoloring on insert/delete keep the height about <code>log N</code>). <code>get</code>, <code>put</code>, <code>remove</code> are all <code>O(log N)</code>, and the iterator walks keys in sorted order.
- Keys must be comparable to each other: either they implement <code>Comparable</code>, or a <code>Comparator</code> is passed to the constructor. <code>compareTo</code>/<code>compare</code> fully replaces <code>equals</code>: two keys with <code>compareTo == 0</code> are the same key, even if <code>equals()</code> would say <code>false</code>. Classic trap: <code>new BigDecimal("1.0")</code> and <code>new BigDecimal("1.00")</code> aren't equal by <code>equals</code>, but <code>compareTo</code> gives 0, so in a <code>TreeMap</code> they overwrite each other.
- The main value is the <code>NavigableMap</code> interface, with navigation hash maps don't have. For keys 10=a, 20=b, 30=c: <code>firstKey()</code> 10; <code>lastKey()</code> 30; <code>floorKey(25)</code> 20 (largest key ≤ 25); <code>ceilingKey(25)</code> 30 (smallest key ≥ 25); <code>lowerKey(20)</code> 10 (strictly less); <code>higherKey(20)</code> 30 (strictly greater); <code>headMap(20)</code> <code>{10=a}</code> (keys \< 20); <code>tailMap(20)</code> <code>{20=b, 30=c}</code> (keys ≥ 20); <code>subMap(10, 30)</code> <code>{10=a, 20=b}</code> (range <code>[10, 30)</code>); <code>descendingMap()</code> reverse order.
- All views (<code>headMap</code>, <code>subMap</code>, ...) are live, not copies: changes are visible both ways.
- When <code>TreeMap</code> is worth it: you need sorted order, range queries ("all events in a period"), or the nearest value. Without sorting and navigation, <code>HashMap</code> is usually cheaper for lookups; measure on real data.

<b>Senior extra:</b>

- The <code>NavigableMap</code> overloads let you set the bounds: <code>subMap(10, true, 30, true)</code>, <code>headMap(20, true)</code>, <code>tailMap(20, false)</code>. Putting a key outside a view's range (<code>subMap(10, 30).put(40, ...)</code>) throws <code>IllegalArgumentException</code>.
- <code>floorKey</code>/<code>ceilingKey</code> return <code>null</code> when there's no such key. <code>int k = map.floorKey(5);</code> then throws <code>NullPointerException</code> on unboxing.
- Typical real uses: price or tariff bands by threshold (<code>bands.floorEntry(amount)</code>), time ranges (<code>events.subMap(from, to)</code>), and the consistent hashing ring in system design (<code>ring.ceilingEntry(hash)</code>, falling back to <code>firstEntry()</code> to wrap around).

<b>Follow-ups:</b>

- [ ] How does <code>TreeMap</code> decide that two keys are the same key, and what happens with <code>new BigDecimal("1.0")</code> and <code>new BigDecimal("1.00")</code>? What does <code>remove</code> cost, and why?
- [ ] For keys 10, 20, 30: what do <code>headMap(20)</code> and <code>subMap(10, 30)</code> return, and which bounds are included? Are they copies? What happens if you put 40 into <code>subMap(10, 30)</code>?

---

## 2.10 Special Map implementations: WeakHashMap, EnumMap and IdentityHashMap

<b>Question:</b> When would you use <code>WeakHashMap</code>, <code>EnumMap</code> or <code>IdentityHashMap</code> instead of a plain <code>HashMap</code>? For each one: how does it work inside, and what's the trap?

### Lap 1 — <date start="2026-11-30" />

<b>My answer:</b>

> In practice, I almost never use these ones. I guess weak hash map refers to its reference. So its reference is weak, so garbage collector gets work earlier, so it doesn't get stored in heap for a long time. So when the reference is weak, it gets garbage collected faster, earlier. I guess enum map only holds enums, and it's string version ASCII. And identity hash map, it's probably uses identity by default, like maybe number or hash code or something.

<b>Level:</b> 3/10 (Junior). The direction is right for <code>WeakHashMap</code> (weak references, GC) and <code>IdentityHashMap</code> (identity), but the details are wrong or missing, <code>EnumMap</code>'s inside is wrong, and no use cases or traps were given.

<b>Wrong:</b>

- "Weak" doesn't mean "collected faster". The map's reference just doesn't keep the <b>key</b> alive. While something else holds a strong reference to the key, it stays; when the last one is gone, GC can collect the key and the entry disappears from the map.
- <code>EnumMap</code> has nothing to do with strings or ASCII: inside it's a plain array of values indexed by the constant's <code>ordinal()</code>. No hashing, no buckets.
- <code>IdentityHashMap</code> compares keys with <code>==</code> (the same object), not <code>equals()</code>, and uses <code>System.identityHashCode()</code> instead of <code>hashCode()</code>.

<b>Missing:</b>

- <code>WeakHashMap</code> use: attach extra data to objects whose life you don't control, without a memory leak. Traps: <code>size()</code> can drop with no <code>remove()</code>; a value that strongly references its key keeps the entry forever; dead entries are cleaned only on the next access to the map.
- <code>EnumMap</code>: keys from one enum only, <code>null</code> key not allowed (<code>null</code> values are), iteration in declaration order. The fastest and most compact choice for enum keys.
- <code>IdentityHashMap</code> breaks the <code>Map</code> contract on purpose. Used in serialization, deep copy and graph traversal to mark objects already seen. Keys don't need correct <code>equals()</code>/<code>hashCode()</code>.

<b>Repo answer:</b>

- Three maps for jobs where a plain <code>HashMap</code> doesn't fit or is too much.
- <code>WeakHashMap</code>: keys are held through <code>WeakReference</code>. When no strong references to a key are left, GC removes the key object and the entry disappears from the map. Classic use: attach metadata to objects whose lifecycle you don't control ("object → extra info" cache) without a memory leak. Trap: <code>size()</code> can shrink between two calls with no <code>remove()</code>, since GC runs when it wants. Subtler trap: the value must not strongly reference its own key (directly or through a chain), or the key never becomes collectable and the entry is never removed. Also, entries aren't removed instantly but on the next map access that drains the <code>ReferenceQueue</code>, so "dead" keys can sit in the table for a while.
- <code>EnumMap</code>: keys can only be constants of one enum. Inside it's just an array of values indexed by <code>ordinal()</code>: no hashing, no buckets, no chains. So it's the fastest and most compact, and iteration follows the enum declaration order. <code>null</code> key is forbidden, <code>null</code> values are allowed. For keys of one enum type, <code>EnumMap</code> is usually the better choice; concurrency needs or an existing contract may call for another implementation.
- <code>IdentityHashMap</code>: compares keys by reference (<code>==</code>) instead of <code>equals()</code> and uses <code>System.identityHashCode()</code> instead of <code>hashCode()</code>. It breaks the <code>Map</code> contract on purpose, because identity is exactly what's needed. Used in serialization and deep copy (mark graph objects already handled so you don't loop forever) and in graph traversals. Side bonus: keys don't need correct <code>equals()</code>/<code>hashCode()</code>, and it doesn't break if those change.

<b>Senior extra:</b>

- <code>WeakHashMap</code> is a poor cache: entries vanish at the next GC no matter how much memory is free, and only the keys are weak. With string literal keys or small <code>Integer</code> keys (-128..127, cached), entries never go away, because the string pool and the <code>Integer</code> cache hold strong references forever.
- The same weak-key idea is inside <code>ThreadLocal</code> (<code>ThreadLocalMap</code>): the key is weak but the value is strong. In a thread pool, threads live forever, so values leak unless you call <code>threadLocal.remove()</code> in <code>finally</code> (MDC, security context, per-request data).
- <code>Collections.newSetFromMap(new IdentityHashMap&lt;&gt;())</code> gives an identity set, the usual "visited" set for graph walks. Inside, <code>IdentityHashMap</code> keeps keys and values side by side in one array with linear probing, not buckets of nodes.

<b>Follow-ups:</b>

- [ ] In a <code>WeakHashMap</code>, when exactly does an entry disappear? Give two cases where it never disappears.
- [ ] What is inside an <code>EnumMap</code>, and how does <code>IdentityHashMap</code> compare keys? Name one real use for <code>IdentityHashMap</code>.

---

## 2.27 getOrDefault, putIfAbsent, computeIfAbsent and merge with null values

<b>Question:</b> A <code>HashMap</code> can hold <code>null</code> values. What does this print, and what's in the map after each line? How do you tell "key is missing" from "key is mapped to <code>null</code>"? Bonus: is <code>getOrDefault(k, expensive())</code> lazy?

```java
Map<String, Integer> counts = new HashMap<>();
counts.put("a", null);
System.out.println(counts.getOrDefault("a", 7));
counts.computeIfAbsent("a", k -> 1);
counts.merge("a", 2, Integer::sum);
counts.merge("a", 1, (oldValue, delta) -> null);
```

### Lap 1 — <date start="2026-11-30" />

<b>My answer:</b>

> So key values are allowed. So a null is valid, and printing means when you cannot get a, we get 7, but it shows null, and yet our default don't show 7, it shows null. So the fourth line is compute. If absent, it's compute if absent. So it doesn't work, it only works for keys. So merge a2 integer sum, it will be runtime error, because integer sum need to work with integer value. So null dot integer value will be runtime exception. So merge one alt value delta null. This probably shows null, and the last line it should work. So how do you tell k is missing from k is mapped to null? K is missing means there is no item with given k. It can still map to null, it's okay, it just returns when we do null. So k is a null. That's interesting. That's good question, because when we do get, it returns null when the value is null and when it cannot find. So how do we do that? Maybe we just use is absent, or maybe we do is there should be some method in map that tells item exists with this given k. So get or default k expensive lazy. Is this lazy? What do you mean lazy? So if it's not lazy, expensive method will cost us a lot, because to work expensive, even if get will return some value, it's gonna be bad. So I think it's not lazy, it's eager. Expensive will work, and get or default will cost us a lot.

<b>Level:</b> 4/10 (Junior). Right: <code>getOrDefault</code> prints <code>null</code> (the key exists), <code>get</code> can't tell missing from <code>null</code>, and <code>getOrDefault(k, expensive())</code> is eager. Wrong on the next three lines: <code>computeIfAbsent</code> does replace the <code>null</code>, the first <code>merge</code> gives 3 (no exception), and the last <code>merge</code> removes the entry. <code>containsKey</code> not named.

<b>Wrong:</b>

- <code>computeIfAbsent("a", k -&gt; 1)</code> does work: it treats a key mapped to <code>null</code> as absent and replaces <code>null</code> with 1. Map: <code>{a=1}</code>.
- <code>merge("a", 2, Integer::sum)</code> doesn't throw: the value is 1 now, so it becomes 3. Even if the old value were <code>null</code>, <code>merge</code> wouldn't call the function at all, it would just store 2.
- <code>merge</code> with a function that returns <code>null</code> <b>removes</b> the entry. Map: <code>{}</code>. Nothing is printed on that line.

<b>Missing:</b>

- <code>containsKey(k)</code> is the method that tells "missing" from "mapped to <code>null</code>".
- <code>getOrDefault</code> returns the default only when the key is missing, while <code>putIfAbsent</code>/<code>computeIfAbsent</code> treat a <code>null</code> value as missing.
- If the <code>computeIfAbsent</code> function returns <code>null</code>, nothing is stored, so it runs again next time.
- A lazy default: <code>V v = map.get(k); if (v == null) v = expensive();</code> (when you don't store <code>null</code> values), or <code>computeIfAbsent</code> if you also want to store the result.

<b>Repo answer:</b>

- If a map allows <code>null</code>, <code>get(k) == null</code> can't tell a missing key from a mapping <code>k → null</code>. Use <code>containsKey</code> to check presence. The methods treat <code>null</code> differently: <code>getOrDefault</code> returns the default only when there's no entry, while <code>putIfAbsent</code> and <code>computeIfAbsent</code> treat a <code>null</code> value as "no useful value".
- In the example: <code>getOrDefault("a", 7)</code> prints <code>null</code> (the key exists); <code>computeIfAbsent("a", k -&gt; 1)</code> replaces <code>null</code> with 1; <code>merge("a", 2, Integer::sum)</code> makes it 3; <code>merge("a", 1, (oldValue, delta) -&gt; null)</code> removes the entry.
- In <code>computeIfAbsent</code>, a <code>null</code> result from the function stores nothing, so the next call may compute again. That's awkward for negative caching; represent "no result" with a separate sentinel or <code>Optional</code> value under an agreed contract.
- In <code>merge</code>, the new value you pass must not be <code>null</code>. If there's no old value, or it's <code>null</code>, the new value is stored without calling the remapping function. A <code>null</code> result from the remapping function removes the entry.
- On a plain <code>HashMap</code> these methods aren't thread-safe. Atomicity depends on the implementation, for example <code>ConcurrentHashMap</code>, which forbids <code>null</code> altogether. The function must not modify the same map: that can break the contract or throw.
- Common mistake: thinking <code>getOrDefault(k, expensive())</code> is lazy. The argument is computed before the method is even entered.

<b>Senior extra:</b>

- <code>ConcurrentHashMap</code> forbids <code>null</code> keys and values because of exactly this ambiguity: in a concurrent map, "<code>get</code> returned <code>null</code>, now check <code>containsKey</code>" is a race, since another thread can change the map between the two calls.
- Multimap trap: <code>map.putIfAbsent(k, new ArrayList&lt;&gt;()).add(v)</code> creates a new list on every call and throws <code>NullPointerException</code> the first time (<code>putIfAbsent</code> returns the <b>old</b> value, <code>null</code>). The right idiom is <code>map.computeIfAbsent(k, x -&gt; new ArrayList&lt;&gt;()).add(v)</code>.
- <code>ConcurrentHashMap.computeIfAbsent</code> is atomic and runs the function at most once per key, but it locks that bin while the function runs. Keep the function short (no HTTP or DB calls) and never update the same map inside it; a recursive <code>computeIfAbsent</code> throws <code>IllegalStateException: Recursive update</code>.

<b>Follow-ups:</b>

- [ ] After <code>counts.put("a", null)</code>, what do <code>computeIfAbsent("a", k -&gt; 1)</code> and then <code>merge("a", 2, Integer::sum)</code> do? When does <code>merge</code> call its function, and what happens when the function returns <code>null</code>?
- [ ] Which method tells "key missing" from "key mapped to <code>null</code>", and why does <code>ConcurrentHashMap</code> not allow <code>null</code> at all?

---

## 2.8 PriorityQueue and the Queue/Deque method pairs: offer/poll/peek vs add/remove/element

<b>Question:</b> <code>Queue</code> has two versions of each basic operation: insert, take the head, and look at the head. Name both versions of each, and say how they differ. When would you pick one over the other? Then <code>PriorityQueue</code>: what's inside it, which element is at the head, and what do <code>offer</code>, <code>poll</code>, <code>peek</code> and <code>contains</code> cost? Bonus: if you print a <code>PriorityQueue</code> with a for-each loop, do you get the elements in priority order?

### Lap 1 — <date start="2026-11-30" />

<b>My answer:</b> (answered in three parts)

> Part 1: Q has for insertion, there is one just insert. It just adds in the end, and there is another insert. You can give index. It traverses until that index and adds our value. So take the head. So take the head means it just returns the head or remove the head. There are two versions, and look at the git, take head. I guess it just returns the head. So I don't know the second version of this look at head. And yeah, they all have, like, when we want to insert at some place, certain place, we give index, or we just want to in the end, we just do insert.<br /><br />Part 2: Priority queue is very good data structure. It's basically queue which is sorted. So for numbers it's incrementing sort, for string it's alphabetical sort, or we can just give our comparable with compare the method. Which element is the hit? It depends our sorting. For numbers it's 1. For maybe letters it's say offer is basically put. Pull means it's remove. Pick is get. Contains is boolean, returns true false depending on if it exists or not. Offer, pull, pick, contains, it's offer, pull, offer and pull will cost us n log n, because we need to keep the order after we remove or add. Pick is on, it just returns, and contains is also on, it's basically pick with boolean.<br /><br />Bonus: I guess you don't. For each loop, I don't think you get order with for each loop. We can do while and has next and keep doing next. This one gives you order because order only kept inside the structure. You don't get order for each loop.

<b>Level:</b> 3/10 (Junior). Right: the head is the smallest element (natural order or a comparator), what <code>offer</code>/<code>poll</code>/<code>peek</code> do, and that for-each doesn't give priority order. Wrong: the <code>Queue</code> pairs (no index insert; the pairs are "throw vs return a special value"), "sorted" instead of a heap, the costs, and that <code>hasNext</code>/<code>next</code> would give order.

<b>Wrong:</b>

- <code>Queue</code> has no insert at an index (that's <code>List.add(index, e)</code>). The two versions differ in how they fail: one throws, the other returns a special value. <code>add</code>/<code>offer</code>, <code>remove</code>/<code>poll</code>, <code>element</code>/<code>peek</code>.
- <code>PriorityQueue</code> isn't sorted: it's a binary min-heap in an array. Only the head is guaranteed to be the smallest.
- <code>offer</code>/<code>poll</code> are <code>O(log n)</code>, not <code>O(n log n)</code>: one sift up or down along the height of the heap.
- <code>peek</code> is <code>O(1)</code>. <code>contains</code> is <code>O(n)</code>: it scans the whole array, it isn't "peek with a boolean".
- <code>while</code> + <code>hasNext()</code>/<code>next()</code> gives the same order as for-each: for-each is that same iterator (2.9). Only calling <code>poll()</code> again and again gives priority order.
- Wording: you pass a <code>Comparator</code> (with <code>compare</code>) to the constructor, or the elements implement <code>Comparable</code> (with <code>compareTo</code>).

<b>Missing:</b>

- Exceptions and values: <code>add</code> → <code>IllegalStateException</code> when full, <code>remove</code>/<code>element</code> → <code>NoSuchElementException</code> when empty; <code>offer</code> → <code>false</code>, <code>poll</code>/<code>peek</code> → <code>null</code>.
- When to use which: <code>offer</code>/<code>poll</code>/<code>peek</code> when a full or empty queue is a normal situation (bounded queues like <code>ArrayBlockingQueue</code>, an empty queue). In practice almost always these.
- <code>Deque</code> has the same pairs for both ends: <code>offerFirst</code>/<code>offerLast</code>, <code>pollFirst</code>/<code>pollLast</code>, <code>peekFirst</code>/<code>peekLast</code>.
- <code>PriorityQueue</code> forbids <code>null</code> elements; <code>remove(Object)</code> is <code>O(n)</code> too.

<b>Repo answer:</b>

- Each basic <code>Queue</code> operation comes in two versions: one throws on failure, the other returns a special value. Insert: <code>add(e)</code> → <code>IllegalStateException</code>, <code>offer(e)</code> → <code>false</code>. Take the head: <code>remove()</code> → <code>NoSuchElementException</code>, <code>poll()</code> → <code>null</code>. Look at the head: <code>element()</code> → <code>NoSuchElementException</code>, <code>peek()</code> → <code>null</code>.
- Two versions exist because a queue can be bounded (for example <code>ArrayBlockingQueue</code>) or empty, and that's a normal situation, not an error. In practice <code>offer</code>/<code>poll</code>/<code>peek</code> are almost always used. <code>Deque</code> has the same pairs for both ends: <code>offerFirst</code>/<code>offerLast</code>, <code>pollFirst</code>/<code>pollLast</code>, <code>peekFirst</code>/<code>peekLast</code>.
- <code>PriorityQueue</code> is a <code>Queue</code> on a binary min-heap (a plain array). The head is always the smallest element, by natural ordering (<code>Comparable</code>) or by the <code>Comparator</code> passed to the constructor. <code>null</code> elements are forbidden by the class contract, even with a custom comparator that can compare <code>null</code>.
- Costs: <code>offer()</code>/<code>poll()</code> <code>O(log N)</code>; <code>peek()</code> <code>O(1)</code>; <code>contains()</code>/<code>remove(Object)</code> <code>O(N)</code>.
- Interview trap: the <code>PriorityQueue</code> iterator does <b>not</b> walk elements in priority order; it just walks the inner heap array. The order is guaranteed only when you take elements one by one with <code>poll()</code>.

<b>Senior extra:</b>

- <code>new PriorityQueue&lt;&gt;(collection)</code> builds the heap in <code>O(n)</code> (heapify), faster than <code>n</code> calls to <code>offer</code> (<code>O(n log n)</code>). A max-heap is <code>new PriorityQueue&lt;&gt;(Comparator.reverseOrder())</code>.
- Elements with equal priority don't come out in FIFO order: the heap isn't stable. If you need FIFO among equals, add a sequence number to the comparator.
- <code>PriorityQueue</code> isn't thread-safe. The concurrent versions are <code>PriorityBlockingQueue</code> (<code>take()</code> waits while it's empty) and <code>DelayQueue</code> (an element comes out only when its delay has passed, handy for scheduled retries).

<b>Follow-ups:</b>

- [ ] Name the three pairs of <code>Queue</code> methods. In each pair, which one throws and which one returns a special value, and what exactly do they throw or return?
- [ ] What's inside a <code>PriorityQueue</code>, and what do <code>offer</code>, <code>poll</code>, <code>peek</code> and <code>contains</code> cost? Why don't for-each and <code>hasNext</code>/<code>next</code> give priority order, and what does?

---

## 2.18 ArrayDeque: why it's used for stacks and queues instead of Stack and LinkedList

<b>Question:</b> For a stack or a queue in Java, people usually use <code>ArrayDeque</code> instead of <code>Stack</code> or <code>LinkedList</code>. How is <code>ArrayDeque</code> built inside, and what do operations at both ends cost? Why is it better than <code>Stack</code> as a stack, and better than <code>LinkedList</code> as a queue? Why doesn't it allow <code>null</code>, and what can't it do?

### Lap 1 — <date start="2026-11-30" />

<b>My answer:</b>

> idk

<b>Level:</b> 0/10 (not there yet). No answer.

<b>Wrong:</b> none

<b>Missing:</b>

- Inside: a ring buffer (circular array). <code>head</code> and <code>tail</code> indexes move around the array; when it's full, it grows. Operations at both ends are amortized <code>O(1)</code>.
- Better than <code>Stack</code>: <code>Stack</code> extends <code>Vector</code>, so every method is <code>synchronized</code>, and it allows index access, which breaks the idea of a stack. <code>Stack</code>'s own Javadoc says to use <code>Deque</code>.
- Better than <code>LinkedList</code>: one array instead of a separate node (with two links) per element, so less memory, no allocation per insert, and better CPU cache use.
- No <code>null</code>, because <code>poll()</code>/<code>peek()</code> return <code>null</code> to mean "empty". Can't: index access (it's not a <code>List</code>) or blocking waits (use a <code>BlockingQueue</code>).

<b>Repo answer:</b>

- <code>ArrayDeque</code> is a double-ended queue on a circular array (ring buffer): the <code>head</code> and <code>tail</code> fields "run" around the array, and when it's full the buffer grows (the growth factor depends on the implementation). Operations on both ends (<code>offerFirst</code>/<code>offerLast</code>, <code>pollFirst</code>/<code>pollLast</code>, <code>peekFirst</code>/<code>peekLast</code>) are amortized <code>O(1)</code>. <code>null</code> elements are forbidden because <code>poll()</code> returns <code>null</code> as the sign of an empty queue.
- As a stack (instead of <code>Stack</code>):

```java
Deque<Task> stack = new ArrayDeque<>();
stack.push(task);    // = addFirst
stack.pop();         // = removeFirst; throws on an empty stack
stack.peek();        // look at the top
```

- The same stack operations, but without <code>synchronized</code> on every method (inherited from <code>Vector</code>) and without index access, which breaks the stack abstraction. The <code>Stack</code> Javadoc itself points to <code>Deque</code>.
- As a queue (instead of <code>LinkedList</code>): the same <code>O(1)</code> at the ends, but references to elements sit in one array instead of nodes with two links scattered around the heap. Less memory, no allocation per insert, and the CPU cache works. Usually better for memory and locality; measure actual performance.
- What <code>ArrayDeque</code> can't do: index access (it's not a <code>List</code>) and blocking waits (for producer-consumer you need a <code>BlockingQueue</code>, see 2.19).

<b>Senior extra:</b>

- Moving from <code>Stack</code> to <code>ArrayDeque</code> changes iteration order: <code>Stack</code> iterates bottom to top (it's a <code>Vector</code>), while <code>ArrayDeque</code> used with <code>push</code> iterates top to bottom. Code that prints or serializes the stack will see the reverse order.
- The array grows but never shrinks: after a big spike, the deque keeps the big array. It isn't thread-safe; concurrent versions are <code>ConcurrentLinkedDeque</code> and <code>LinkedBlockingDeque</code>.
- It's the default for a BFS queue and for stack problems (valid parentheses, monotonic stack, iterative DFS).

<b>Follow-ups:</b>

- [ ] How is <code>ArrayDeque</code> built inside, why are both ends <code>O(1)</code>, and why doesn't it allow <code>null</code>?
- [ ] Why is <code>ArrayDeque</code> better than <code>Stack</code> as a stack, and better than <code>LinkedList</code> as a queue?

---

## 2.36 Processing a string with Backspace and keeping the input order

<b>Question:</b> In a small text editor, <code>#</code> works as Backspace: it deletes the last typed character. At the start of the line it does nothing. Write <code>static String applyKeys(String input)</code>. For example, <code>"##ab#c"</code> should give <code>"ac"</code>. Which collection do you use, in what order do you read the result back, and what are the time and memory costs?

<b>Clarifying question (his, about 2.18):</b>

> what <code>ArrayDeque</code> is used for both fundamentally different DS? i did not know that, how we switch it

Answered: no switch. Stack and queue are rules for which end you use, not different storage. Stack: <code>push</code> = <code>addFirst</code>, <code>pop</code> = <code>removeFirst</code> (same end). Queue: <code>offer</code> = <code>offerLast</code>, <code>poll</code> = <code>pollFirst</code> (opposite ends). Declare <code>Queue&lt;T&gt;</code> or <code>Deque&lt;T&gt;</code> for the role you mean, and don't mix styles on one object.

### Lap 1 — <date start="2026-11-30" />

<b>My answer:</b>

> stack ,last in last out, so when we see # we do stack removw<br />we need to reverse the stack or read as revesed<br />it is On

<b>Level:</b> 5/10 (Junior+). The approach is right: a stack, remove on <code>#</code>, fix the order at the end, <code>O(n)</code> time. But no code, the <code>#</code> at the start (empty stack) isn't handled, and the reverse step isn't needed with a deque.

<b>Wrong:</b>

- Wording: a stack is last in, <b>first</b> out (LIFO).
- <code>remove()</code>/<code>pop()</code> on an empty deque throws <code>NoSuchElementException</code>, and <code>"##ab#c"</code> starts with two <code>#</code>. Use <code>pollLast()</code> (returns <code>null</code> when empty) or check <code>isEmpty()</code> first.

<b>Missing:</b>

- No reverse needed: add with <code>addLast</code>, delete with <code>pollLast</code>, then iterate from the front. The letters come out in input order.
- The code itself, and the memory cost: <code>O(n)</code>.
- Code points vs <code>char</code>: walk the input with <code>codePoints()</code>, so one <code>#</code> deletes a whole emoji (two <code>char</code>s).

<b>Repo answer:</b>

- Keep what was typed left to right and change only the right end. <code>"##ab#c"</code> must leave <code>"ac"</code>.

```java
static String applyKeys(String input) {
    var letters = new ArrayDeque<Integer>();
    input.codePoints().forEach(cp -> {
        if (cp == '#') letters.pollLast();
        else letters.addLast(cp);
    });
    var result = new StringBuilder();
    for (int cp : letters) result.appendCodePoint(cp);
    return result.toString();
}
```

- <code>pollLast()</code> safely returns <code>null</code> on an empty deque. A normal iteration reads what's left from start to end. If you add with <code>push()</code> at the head and then iterate in the same direction, the letters come out in reverse.
- <code>O(n)</code> time and <code>O(n)</code> memory. Here one Backspace deletes one Unicode code point, so <code>"A😀#"</code> gives <code>"A"</code>. A real editor needs a separate rule for deleting graphemes: a letter with a combining mark can be several code points.

<b>Senior extra:</b>

- Simplest version for plain text: a <code>StringBuilder</code> is the stack. <code>if (c == '#') { if (sb.length() &gt; 0) sb.setLength(sb.length() - 1); } else sb.append(c);</code>. No boxing: <code>ArrayDeque&lt;Integer&gt;</code> boxes every code point.
- If you only need to compare two such strings (LeetCode 844 "Backspace String Compare"), walk both from the right with a "skip" counter: <code>O(n)</code> time and <code>O(1)</code> memory.
- For real user-visible characters (flags, letters with accents), split by graphemes with <code>BreakIterator.getCharacterInstance()</code>.

<b>Follow-ups:</b>

- [ ] What happens with <code>stack.pop()</code> on <code>"##ab#c"</code>, and which method handles a <code>#</code> at the start safely?
- [ ] How do you keep the letters in input order without reversing at the end? Write <code>applyKeys</code> with <code>ArrayDeque</code>.

---

## 2.30 Think-through: finding the top-K events, and why changing a priority breaks PriorityQueue

<b>Question:</b> A million events come into memory, each with an integer <code>score</code>. You need to keep the 10 events with the highest score. Each event is a snapshot that never changes after it arrives. You can't keep the whole million and sort it. (1) Which structure do you use, how does it work, and what does it cost in time and memory? (2) In a normal priority queue, what happens if you change an element's priority field after it's already inside? (3) Harder: you need the <b>current</b> top 10, and the scores of events you've already seen can change at any time. Does your structure from part 1 still work? Why or why not?

<b>Clarifying question (his):</b>

> Does this million events come as batch, like list is million elements, or million single requests with single score?

Clarified: treat it as a stream. Events arrive one at a time, each is seen once, you can't store them all, and at any moment you should be able to give the top 10 so far.

### Lap 1 — <date start="2026-11-30" />

<b>My answer:</b>

> When using lead code, I used data structure heap. It's like array of order. It was a beautiful data structure, but I guess I would use priority queue, which is priority to queue. So size is 10, so it keeps only 10 with highest ones, and they are ordered. So cost is only storing that one and keeping 10 elements. Time and store is on because we need to still manage 1 million elements. So if we change priority of the priority queue, I guess it needs to restructure and reorder its items. We have a problem because with giving size 10 for priority queue, all the other elements other than our current 10 will be lost. So changing the priority will kill our algorithm, or it's a problem. So when we returned our top 10, but at that time it already changed our top 10. It shows bad code. I mean, not bad, it's wrong top 10. Top 10 already changed, so this I guess it's about with request response thing. Maybe we use streaming. Maybe in every 1 second we keep giving our top 10.

<b>Level:</b> 5/10 (Junior+). Right: a heap / <code>PriorityQueue</code> holding 10 elements, and the key point of part 3: everything outside the 10 is lost, so after a score change the answer can be wrong. Wrong or missing: min-heap and when to <code>poll</code>, the 10 aren't sorted, memory is <code>O(K)</code>, and a field change does <b>not</b> make the queue reorder. "Send the top 10 every second" is about delivery, not about getting the right top 10.

<b>Wrong:</b>

- Changing a field doesn't make the queue reorder: <code>PriorityQueue</code> doesn't notice. The heap is fixed only during <code>offer</code>/<code>poll</code>/<code>remove</code>; after a change, <code>peek()</code> can return an element that isn't the minimum any more.
- Memory is <code>O(K)</code> (10 elements), not <code>O(n)</code>. Time is <code>O(N log K)</code>.
- The 10 inside aren't ordered: it's a heap, only the head is known (2.8). Sort the final 10 yourself.
- <code>new PriorityQueue&lt;&gt;(10)</code> is only an initial capacity, not a limit: the queue still grows. You keep it at 10 yourself.

<b>Missing:</b>

- A <b>min</b>-heap by score: the head is the weakest of the current top 10. For each event: <code>offer</code>, then if <code>size() &gt; 10</code>, <code>poll()</code> (drops the weakest).
- A tie-break by <code>id</code> so equal scores give a stable result.
- Fixing a changed priority in a normal queue: <code>remove(obj)</code> (<code>O(M)</code>) and <code>offer</code> it again, or use immutable records with versions.
- Part 3 needs all active candidates stored and indexed (for example <code>HashMap&lt;id, Event&gt;</code> + a <code>TreeSet</code> ordered by score then id, or a Redis sorted set / a DB index), or an outside source to recompute from. <code>O(K)</code> memory isn't possible here.

<b>Repo answer:</b>

- For a streaming top-K over immutable snapshots, a min-heap of at most K elements is enough: the head is the worst of the current winners. Add each new event, and when the size goes over K, take out the minimum. <code>O(N log K)</code> time and <code>O(K)</code> extra memory.

```java
record Event(long id, int score) { }
PriorityQueue<Event> best = new PriorityQueue<>(
        Comparator.comparingInt(Event::score).thenComparingLong(Event::id));
for (Event event : incoming) {
    best.offer(event);
    if (best.size() > 10) best.poll();
}
List<Event> result = new ArrayList<>(best);
result.sort(best.comparator().reversed());
```

- The extra <code>id</code> makes the choice deterministic for equal scores. The queue's iterator doesn't sort the result, so the final ten are sorted separately. If K can be zero or negative, check that at the input.
- A normal queue with changing priorities has another problem: changing a field doesn't restore the heap invariant, and <code>peek()</code> may return an object that's no longer the minimum. Removing and re-inserting restores the order among the stored elements (<code>remove(Object)</code> costs <code>O(M)</code> for a queue of size M). Other options: an indexed structure, or immutable versioned records, tracking the current version and removing stale ones. Versioned records alone don't keep memory at <code>O(K)</code>. Making the field <code>volatile</code> isn't enough: visibility doesn't rebuild the heap.
- For the current top-K with arbitrary score updates, keeping only K winners isn't enough. With K=1, events A=100 and B=90 leave only A; after A changes to 1, the right winner is B, which was already dropped. Even remove/reinsert won't bring back a lost candidate. You need to store and index all active candidates, or have an outside source to recompute from. The <code>O(K)</code> memory guarantee is for the first task with fixed snapshots, not this one.
- Dangerous answer: "<code>PriorityQueue</code> will re-sort itself on the next <code>peek</code>". Comparisons happen during structural operations; it doesn't track arbitrary mutations.

<b>Senior extra:</b>

- Cheap skip: when the heap already has K elements and <code>event.score() &lt;= best.peek().score()</code>, skip the event. Most of a million events then never touch the heap (no <code>offer</code> + <code>poll</code> churn).
- For the updatable version in production, a Redis sorted set is the usual tool: <code>ZADD leaderboard &lt;score&gt; &lt;id&gt;</code> (the same command updates), <code>ZREVRANGE leaderboard 0 9</code> for the top 10, <code>O(log N)</code> per update. In plain Java, the <code>TreeSet</code> + <code>HashMap</code> pair only works if you remove the old entry before changing the score, the same trap as with the heap.
- Pushing the top 10 every second (WebSocket/SSE) is a fine way to <b>deliver</b> the result, but it doesn't make the result correct.

<b>Follow-ups:</b>

- [ ] Write top-10 with <code>PriorityQueue</code>: min-heap or max-heap, what's at the head, and when do you <code>poll</code>? What do time and memory cost?
- [ ] You change the score of an element already inside a <code>PriorityQueue</code>. What can <code>peek()</code> return now, and how do you fix it? For the updatable top-10, what do you store instead?

---

## 2.3 How ConcurrentHashMap works and why it beats Collections.synchronizedMap()

<b>Question:</b> A synchronized map and a <code>ConcurrentHashMap</code> are both thread-safe, but <code>ConcurrentHashMap</code> is much faster under many threads. Why? (Asked in parts, by voice: the difference; how <code>get</code>/<code>put</code> work inside; why no <code>null</code>; is "check <code>containsKey</code>, then <code>put</code>" safe on each map?)

### Lap 1 — <date start="2026-11-30" />

<b>My answer:</b> (voice, in parts)

> Part 1: Uh, I guess synchronized map and concurrent cache map. Uh, I don't know the difference, but uh, concurrent hash map uh, only makes retrieve each method. Like every put, get, and all the other contains and put ups and every single one is synchronized. So every single one is every single method is thread safe. So this is how it works. I don't I don't remember what do you mean by synchronized. Is it like data structure?<br /><br />(after the explanation) So concurrent hash map is different. Every single method has its own block, So not not every single method, uh, only put method has its lock, so it's faster.<br /><br />Ah, yes, yes, yes. Only one budget, right? So uh, until eight element, it's linked list. So after the eight element, it's three.<br /><br />Part 2 (null): Because uh, because because of get, when we do uh, get by key and the value is actually null, it means it contains key. True. If it's not, it doesn't know, it doesn't exist. Or the value is actually null. So this is the problem. So it it has to have validation. So it need to have contains key method. So it breaks concurrency. Because of that, concurrent hash map does not allow. null values.<br /><br />Part 3 (check-then-put): So using it and checking for null is yes, it's good. Um, uh, I don't I don't know sure for concurrent hash map, but simple hash map it's it's actually recommended. Maybe maybe for both of them. I say it's for both of them it's recommended.

<b>Level:</b> 4/10 (Junior). The <code>null</code> reason was right, and after the explanation he got the per-bucket locking and the list → tree buckets. But he first described <code>synchronizedMap</code> as <code>ConcurrentHashMap</code>, and said check-then-put is safe.

<b>Wrong:</b>

- "Every method is synchronized" describes <code>Collections.synchronizedMap</code> (a wrapper with one lock for the whole map), not <code>ConcurrentHashMap</code>.
- The lock isn't per method: it's per <b>bucket</b> (on the bucket's first node), only for writes. <code>get</code> takes no lock.
- Check-then-put (<code>if (!map.containsKey(k)) map.put(k, v)</code>) is <b>not</b> safe on either map: two calls, not atomic, another thread can put between them. Use <code>putIfAbsent</code>/<code>computeIfAbsent</code>/<code>merge</code> (atomic per key on <code>ConcurrentHashMap</code>); on a synchronized map, wrap both calls in <code>synchronized (map)</code>.
- Wording: "bucket", "tree" (voice: "budget", "three").

<b>Missing:</b>

- <code>put</code> into an empty bucket uses CAS, no lock.
- <code>size()</code> is an estimate under concurrent writes (<code>baseCount</code> + <code>CounterCell[]</code>, like <code>LongAdder</code>); <code>mappingCount()</code> returns a <code>long</code>.
- Java 7 and earlier: 16 segments, each a <code>ReentrantLock</code> (<code>concurrencyLevel</code>). Java 8 replaced them with CAS + per-bucket locks.
- Resize is cooperative: threads that meet a <code>ForwardingNode</code> help move buckets.

<b>Repo answer:</b>

- <code>Collections.synchronizedMap(map)</code> is a wrapper where <b>every</b> method is synchronized on one monitor. Ten threads reading different keys wait in line. Compound operations still need outside synchronization: <code>if (!map.containsKey(k)) map.put(k, v)</code> isn't atomic.
- <code>ConcurrentHashMap</code> (Java 8+) is built like <code>HashMap</code> (bucket array, lists, trees) with fine-grained concurrency:
  - <code>get()</code> takes no locks at all. Node fields (<code>val</code>, <code>next</code>) are <code>volatile</code>, and publishing the table and nodes gives the needed visibility. A successful read of a key happens-after setting the value it sees; it's not an atomic snapshot of the whole map. Reads don't block writes.
  - <code>put()</code> into an empty bucket uses CAS on the array element: the thread atomically takes the empty slot without a lock.
  - <code>put()</code> into a non-empty bucket uses <code>synchronized</code> on the bucket's first node. One chain is locked; other buckets stay free for reads and writes. Parallelism is up to the number of buckets.
  - Resize is cooperative: a thread that finds a move in progress (<code>ForwardingNode</code>) helps move buckets instead of waiting.
  - <code>size()</code> is approximate: the counter is spread over cells (<code>baseCount</code> + <code>CounterCell[]</code>, like <code>LongAdder</code>), summed without a global lock. <code>mappingCount()</code> is the same estimate as a <code>long</code>. Under concurrent changes it's not good for invariants; with no concurrent writes it's exact.
- Up to Java 7: <b>segments</b>, 16 independent <code>Segment</code>s (subclasses of <code>ReentrantLock</code>), count set by <code>concurrencyLevel</code> (default 16). Java 8 dropped them: CAS and per-bucket locks are cheaper and scale better.
- <code>null</code> is forbidden, keys and values. The reason is semantic: in a normal map <code>get() == null</code> means "no key"; in a concurrent map it could also mean "just removed". With <code>null</code> allowed you couldn't tell them apart without a lock. Use a sentinel object if you need a placeholder.
- Atomic compound operations out of the box: <code>putIfAbsent</code>, <code>computeIfAbsent</code>, <code>compute</code>, <code>merge</code> are atomic for the key, so check-and-add is safe without outside locking. Trap: the <code>computeIfAbsent</code> function must not modify the same map (deadlock or <code>IllegalStateException: Recursive update</code>).
- Bulk operations without iterators: <code>forEach</code>, <code>search</code>, <code>reduce</code> with <code>parallelismThreshold</code> run on the common ForkJoinPool when big enough. No automatic speed-up; depends on cost and threshold.

<b>Senior extra:</b>

- Iterating a <code>synchronizedMap</code> still needs <code>synchronized (map) { ... }</code> around the loop, or you can get <code>ConcurrentModificationException</code>. <code>ConcurrentHashMap</code> iterators are weakly consistent: they never throw CME, but may or may not see changes made during the loop.
- Counting per key: <code>map.merge(k, 1L, Long::sum)</code>, or <code>ConcurrentHashMap&lt;K, LongAdder&gt;</code> with <code>computeIfAbsent(k, x -&gt; new LongAdder()).increment()</code> for hot counters. <code>map.put(k, map.get(k) + 1)</code> loses updates.

<b>Follow-ups:</b>

- [ ] How do <code>get</code> and <code>put</code> work inside <code>ConcurrentHashMap</code> (empty bucket vs non-empty bucket), and how is that different from <code>synchronizedMap</code>?
- [ ] Is <code>if (!map.containsKey(k)) map.put(k, v)</code> safe on <code>ConcurrentHashMap</code>? On <code>synchronizedMap</code>? What do you use instead on each?

---

## 2.17 CopyOnWriteArrayList: how it works and when it beats a synchronized list

<b>Question:</b> (asked in parts, by voice) How does <code>CopyOnWriteArrayList</code> work inside: what happens on a write, and on a read? When is it a good choice instead of a synchronized list, and when a bad one? One thread loops over it while another thread adds an element: does the loop see the new element, and can it throw <code>ConcurrentModificationException</code>?

### Lap 1 — <date start="2026-11-30" />

<b>My answer:</b> (voice, in parts)

> Part 1: So this data structure the basically means uh, only one read or mul- uh, only one write or multiple reads one at a time.<br /><br />Part 2: So it's it's good choice when uh, synchronized just locks the whole list. It's bad when we have multiple gate. Use copy and write. When we have multiple uh, gate and don't need to uh, secure only add<br /><br />Part 3: Yes, it crashes, but it's not concurrent multiplication exception. Uh, and this one is this exception throws for fail fast. Uh, so uh, so it's I mean uh, one thread already be holding uh, read log. So other thread cannot hold write log. So it cannot do write log. Write log. After read log uh, unlocks.

(Voice: "gate" = get, "log" = lock.)

<b>Level:</b> 2/10 (not there yet). He described a read-write lock, not copy-on-write. Only "good when there are many reads" was partly right.

<b>Wrong:</b>

- It's not a read-write lock. A write (<code>add</code>/<code>set</code>/<code>remove</code>) takes a lock, copies the whole array, changes the copy, and swaps the <code>volatile</code> array reference. Reads take no lock and never wait; a writer doesn't wait for readers.
- The loop doesn't crash and doesn't wait: the iterator works on a snapshot of the array from when it was created. It doesn't see the new element and never throws <code>ConcurrentModificationException</code>.

<b>Missing:</b>

- <code>iterator.remove()</code> (and <code>set</code>/<code>add</code> on its iterator) throws <code>UnsupportedOperationException</code>.
- Good: many reads, rare writes, small list (event listeners, config subscribers). Bad: frequent writes or a big list: each write is <code>O(n)</code> copy plus garbage.

<b>Repo answer:</b>

- <code>CopyOnWriteArrayList</code> is a thread-safe list with a radical approach: a change to the contents usually publishes a new copy of the array (an operation that changes nothing may skip the copy).
- <code>add()</code>/<code>set()</code>/<code>remove()</code>, when they really change something, usually copy the array (<code>O(N)</code> and a new allocation), swap the array reference (it's <code>volatile</code>) and release the lock. Writes are serialized with each other by an internal lock.
- Reads are completely free: no locks, no CAS, just the current array. The iterator fixes a snapshot of the array when it's created and walks it calmly while other threads write (fail-safe, see 2.6). Changes made after the iterator was created aren't visible to it.
- When it wins: <b>many reads, very few writes</b>, and a short list. Classic cases: listener lists, event subscribers, config whitelists: iterated on every event, while subscribing and unsubscribing happen rarely.
- When it fails: frequent writes or a big list. Copying the array on every <code>add()</code> eats CPU and memory (two copies live during a write). For that profile use <code>Collections.synchronizedList</code> or queues.
- The snapshot iterator doesn't support <code>remove</code>; its <code>ListIterator</code> doesn't support <code>add</code>/<code>set</code> either and throws <code>UnsupportedOperationException</code>. "Doesn't throw CME" doesn't mean "lets you change the list through the iterator".
- Related class: <code>CopyOnWriteArraySet</code>, the same idea for a <code>Set</code> (the <code>contains</code> check on add makes writes even more expensive: <code>O(N)</code> check plus <code>O(N)</code> copy).

<b>Senior extra:</b>

- Compound actions still aren't atomic as a pair: use <code>addIfAbsent</code> instead of <code>contains</code> + <code>add</code>.
- Each write makes a full array copy: adding 10,000 elements one by one copies <code>O(n²)</code> in total. Use <code>addAll</code> for batches.

<b>Follow-ups:</b>

- [ ] What exactly happens inside <code>CopyOnWriteArrayList</code> on <code>add</code>, and why don't readers ever wait?
- [ ] A thread iterates while another adds. What does the iterator see, can it throw CME, and what does <code>iterator.remove()</code> do?

---

> <b>Session stop — </b><b><date start="2026-11-30" /></b><b>:</b> 14 of 15 done today (2.7 → 2.19). Next in file order: 2.13 (the last Collections question), then the end-of-chapter review. The 2.17 and 2.19 repo answers were checked against the repo file in text the same day and replaced with the repo text.

## 2.19 Blocking queues: ArrayBlockingQueue, LinkedBlockingQueue, SynchronousQueue

<b>Question:</b> (asked in parts, by voice) Producers and consumers share a queue. With a normal queue, what happens when a consumer calls <code>poll</code> on an empty queue, and what does a blocking queue do differently? What do <code>put</code> and <code>take</code> do when the queue is empty or full? How do <code>ArrayBlockingQueue</code>, <code>LinkedBlockingQueue</code> and <code>SynchronousQueue</code> differ?

### Lap 1 — <date start="2026-11-30" />

<b>My answer:</b> (voice, in parts)

> Part 1: So in a normal queue, it throws exception. When you do poll with empty queue, for blocking queue, but not blocking queue.<br /><br />Part 2: When it's when it's empty, take uh, will throw error. Put just puts. And when it's put, when it's full, uh, it's reverse. Put full exception and it will be okay.<br /><br />Part 3: I don't know.

<b>Level:</b> 2/10 (not there yet). He thought <code>poll</code>, <code>take</code> and <code>put</code> throw; the point of a blocking queue (waiting) was missed, and the three types weren't known.

<b>Wrong:</b>

- <code>poll()</code> on an empty normal queue returns <code>null</code>; <code>remove()</code> is the one that throws (2.8).
- <code>take()</code> on an empty queue doesn't throw: the thread waits until an element arrives. <code>put()</code> on a full queue waits until there's room.

<b>Missing:</b>

- Waiting gives back-pressure: consumers sleep without busy loops, producers slow down when consumers can't keep up. Timed versions: <code>offer(e, timeout, unit)</code>, <code>poll(timeout, unit)</code>.
- <code>ArrayBlockingQueue</code>: fixed-size array, always bounded, one lock. <code>LinkedBlockingQueue</code>: linked nodes, separate put and take locks, bound optional (default <code>Integer.MAX_VALUE</code>, in effect unbounded). <code>SynchronousQueue</code>: capacity zero, a <code>put</code> waits for a <code>take</code> (direct hand-off).
- Used for producer-consumer and as the work queue of <code>ThreadPoolExecutor</code>.

<b>Repo answer:</b>

- <code>BlockingQueue</code> (package <code>java.util.concurrent</code>) is a queue that can <b>wait</b>: the consumer blocks while the queue is empty, the producer while it's full. A ready producer-consumer pattern without manual <code>wait</code>/<code>notify</code>; thread pools are built on it.
- Methods come in families by what happens on failure. Insert: <code>add(e)</code> throws, <code>offer(e)</code> returns <code>false</code>, <code>put(e)</code> blocks, <code>offer(e, t, unit)</code> waits with a timeout. Take: <code>remove()</code> throws, <code>poll()</code> returns <code>null</code>, <code>take()</code> blocks, <code>poll(t, unit)</code> waits with a timeout.
- <code>ArrayBlockingQueue</code>: bounded, on a circular array of fixed size. One lock for reads and writes. The "fair" version serves threads in arrival order, but it's slower.
- <code>LinkedBlockingQueue</code>: on a linked list, by default practically unbounded (<code>Integer.MAX_VALUE</code>, easy to get OOM, better to set the capacity explicitly). Two separate locks (head and tail), so reads and writes can run in parallel; whether that wins on throughput depends on the load.
- <code>SynchronousQueue</code>: no capacity at all. <code>put()</code> blocks until another thread does <code>take()</code>, and the other way round: a direct hand-off. <code>Executors.newCachedThreadPool()</code> is built on it.
- <code>PriorityBlockingQueue</code>: unbounded, takes elements by priority (like <code>PriorityQueue</code>, but thread-safe).
- <code>DelayQueue</code>: gives out an element only after its own delay has passed (<code>Delayed.getDelay()</code>). <code>ScheduledThreadPoolExecutor</code> has its own internal <code>DelayedWorkQueue</code> with similar meaning; it's not a <code>DelayQueue</code>.
- The link to thread pools that interviewers like: <code>fixedThreadPool</code> uses an unbounded <code>LinkedBlockingQueue</code> (tasks pile up, no new threads are created); <code>cachedThreadPool</code> uses <code>SynchronousQueue</code> (a task doesn't wait in a queue, it starts a thread right away).

<b>Senior extra:</b>

- In a <code>ThreadPoolExecutor</code>, threads above <code>corePoolSize</code> are created only when the queue is <b>full</b>. An unbounded <code>LinkedBlockingQueue</code> never fills, so <code>maximumPoolSize</code> is never used and tasks pile up until <code>OutOfMemoryError</code>. In services, build the executor yourself with a bounded queue and a rejection policy (for example <code>CallerRunsPolicy</code> for back-pressure).
- <code>newCachedThreadPool</code> allows up to <code>Integer.MAX_VALUE</code> threads, so under a load spike the thread count can explode.
- Stopping consumers cleanly: put a "poison pill" object into the queue, or interrupt the threads (<code>take()</code> throws <code>InterruptedException</code>).

<b>Follow-ups:</b>

- [ ] What do <code>put</code> and <code>take</code> do on a full and on an empty <code>BlockingQueue</code>? What does <code>poll()</code> do on an empty normal queue?
- [ ] How do <code>ArrayBlockingQueue</code>, <code>LinkedBlockingQueue</code> and <code>SynchronousQueue</code> differ, and why is the default <code>LinkedBlockingQueue</code> in a fixed thread pool risky?

---

## 2.13 Vector, Hashtable and Stack: why they're legacy and what to use instead

<b>Question:</b> <code>Vector</code>, <code>Hashtable</code> and <code>Stack</code> are called legacy classes. Why? What's wrong with each one, and what do you use instead?

### Lap 1 — <date start="2026-11-30" />

<b>My answer:</b>

> Is hash set replace vector? I actually don't know. I never used vector. I guess hash map. No. Hash map replace hash table. And hash set uses hash map, so it's not hash set uses vector. I don't know what vector is for actually. And there's a stack. With stack there is a problem. Stack gives you access by index, so it totally breaks the rules of stack, and there is no way. This is why we use array the queue, actually the queue one.

(Voice: "array the queue" = <code>ArrayDeque</code>.)

<b>Level:</b> 4/10 (Junior). Right: <code>HashMap</code> replaces <code>Hashtable</code>, and <code>Stack</code> breaks the stack idea with index access, so use <code>ArrayDeque</code>. <code>Vector</code> wasn't known, and the main "why legacy" (Java 1.0, <code>synchronized</code> on every method) was missing.

<b>Wrong:</b>

- <code>HashSet</code> doesn't replace <code>Vector</code>: <code>Vector</code> is a list, like <code>ArrayList</code>; <code>HashSet</code> is a set. <code>Vector</code> → <code>ArrayList</code>.

<b>Missing:</b>

- Why legacy: all three come from Java 1.0, before the Collections Framework (Java 1.2), and are kept only for backward compatibility.
- <code>Vector</code> = <code>ArrayList</code> with <code>synchronized</code> on every method: you pay for a lock on every call, and compound actions (check-then-add, iteration) still need outside locking. It also doubles the array when growing (<code>ArrayList</code> grows 1.5×).
- <code>Hashtable</code>: <code>synchronized</code> on every method, no <code>null</code> keys or values, the old <code>Enumeration</code>. In multithreaded code use <code>ConcurrentHashMap</code>.
- <code>Stack</code> extends <code>Vector</code>: that's where its index access and <code>synchronized</code> methods come from.

<b>Repo answer:</b>

- All three classes appeared in Java 1.0, before the Collections Framework (Java 1.2), and are kept only for backward compatibility. They have no place in new code.
- <code>Vector</code>: like <code>ArrayList</code>, but every method is <code>synchronized</code>. That protects single calls, but compound operations ("check and add", iteration) still have to be synchronized outside, and you pay for a lock on every call. <code>Vector</code> also doubles its array when growing (<code>ArrayList</code> grows 1.5×), so it uses more memory. Instead: <code>ArrayList</code>; with real multithreading, <code>CopyOnWriteArrayList</code> or <code>Collections.synchronizedList()</code> with outside synchronization when iterating.
- <code>Hashtable</code>: the same story for maps: <code>synchronized</code> on every method, no <code>null</code> keys or values, iteration through the old <code>Enumeration</code>. Instead: <code>HashMap</code>; in multithreaded code, <code>ConcurrentHashMap</code>.
- <code>Stack</code>: a stack that extends <code>Vector</code>. Because of that, the "stack" has index access to any element and insert/remove in the middle, which breaks the idea of a stack. The <code>Stack</code> Javadoc itself recommends <code>Deque</code>. Instead: <code>Deque&lt;Integer&gt; stack = new ArrayDeque&lt;&gt;()</code>, with <code>push()</code>/<code>pop()</code>/<code>peek()</code>; faster and without extra synchronization.

<b>Senior extra:</b>

- "<code>Vector</code> is thread-safe, so it's safe" is the trap: <code>if (!v.contains(x)) v.add(x)</code> is still a race, and iterating a <code>Vector</code> while another thread adds can still throw <code>ConcurrentModificationException</code> (its <code>iterator()</code> is fail-fast).
- You still meet them in old APIs: <code>Properties</code> extends <code>Hashtable</code> (<code>System.getProperties()</code>), and servlet <code>request.getHeaderNames()</code> returns an <code>Enumeration</code>. Turn one into a list with <code>Collections.list(e)</code>, or into an iterator with <code>e.asIterator()</code> (Java 9+).

<b>Follow-ups:</b>

- [ ] What is <code>Vector</code>, why is it called legacy, and what do you use instead in single-threaded and in multithreaded code?
- [ ] Why doesn't "every method is <code>synchronized</code>" make <code>if (!v.contains(x)) v.add(x)</code> safe, and what do you use instead?

---

> <b>Chapter 2 questions done (Lap 1) — </b><b><date start="2026-11-30" /></b><b>:</b> all 36 asked (2026-11-24 → 2026-11-30). Next: the end-of-chapter review (re-ask the questions with factual mistakes, the open follow-ups, a chapter summary, then the progress table on the main page).
