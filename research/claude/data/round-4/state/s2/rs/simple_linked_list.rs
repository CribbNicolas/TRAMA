//! Singly linked list of song numbers (music player prototype).

struct Node<T> {
    value: T,
    next: Option<Box<Node<T>>>,
}

pub struct SimpleLinkedList<T> {
    head: Option<Box<Node<T>>>,
    len: usize,
}

impl<T> SimpleLinkedList<T> {
    pub fn new() -> Self {
        SimpleLinkedList { head: None, len: 0 }
    }

    pub fn len(&self) -> usize {
        self.len
    }

    pub fn is_empty(&self) -> bool {
        self.head.is_none()
    }

    pub fn push(&mut self, value: T) {
        let next = self.head.take();
        self.head = Some(Box::new(Node { value, next }));
        self.len += 1;
    }

    pub fn pop(&mut self) -> Option<T> {
        self.head.take().map(|node| {
            self.head = node.next;
            self.len -= 1;
            node.value
        })
    }

    pub fn peek(&self) -> Option<&T> {
        self.head.as_ref().map(|node| &node.value)
    }

    pub fn reverse(&mut self) {
        let mut prev: Option<Box<Node<T>>> = None;
        let mut cur = self.head.take();
        while let Some(mut node) = cur {
            cur = node.next.take();
            node.next = prev;
            prev = Some(node);
        }
        self.head = prev;
    }

    pub fn iter(&self) -> Iter<'_, T> {
        Iter { next: self.head.as_deref() }
    }
}

impl<T> Default for SimpleLinkedList<T> {
    fn default() -> Self {
        Self::new()
    }
}

impl<T> Drop for SimpleLinkedList<T> {
    // Iterative drop so long lists don't overflow the stack.
    fn drop(&mut self) {
        let mut cur = self.head.take();
        while let Some(mut node) = cur {
            cur = node.next.take();
        }
    }
}

pub struct Iter<'a, T> {
    next: Option<&'a Node<T>>,
}

impl<'a, T> Iterator for Iter<'a, T> {
    type Item = &'a T;
    fn next(&mut self) -> Option<&'a T> {
        self.next.map(|node| {
            self.next = node.next.as_deref();
            &node.value
        })
    }
}

fn fmt_list<'a, I: Iterator<Item = &'a i64>>(items: I) -> String {
    let parts: Vec<String> = items.map(|x| x.to_string()).collect();
    format!("[{}]", parts.join(","))
}

pub fn run(initial: &[i64], ops: &[(String, i64)]) -> Vec<String> {
    let mut list = SimpleLinkedList::new();
    for &v in initial {
        list.push(v);
    }
    let err = || "error".to_string();
    ops.iter()
        .map(|(name, arg)| match name.as_str() {
            "push" => {
                list.push(*arg);
                "ok".to_string()
            }
            "pop" => list.pop().map_or_else(err, |v| v.to_string()),
            "peek" => list.peek().map_or_else(err, |v| v.to_string()),
            "count" => list.len().to_string(),
            "to_list" => fmt_list(list.iter()),
            "reverse" => {
                list.reverse();
                "ok".to_string()
            }
            _ => err(),
        })
        .collect()
}
