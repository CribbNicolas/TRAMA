//! Singly linked list (music player prototype).

struct Node {
    value: i64,
    next: Option<Box<Node>>,
}

pub struct SimpleLinkedList {
    head: Option<Box<Node>>,
    len: usize,
}

impl SimpleLinkedList {
    pub fn new() -> Self {
        SimpleLinkedList { head: None, len: 0 }
    }

    pub fn len(&self) -> usize {
        self.len
    }

    pub fn is_empty(&self) -> bool {
        self.head.is_none()
    }

    pub fn push(&mut self, value: i64) {
        let old = self.head.take();
        self.head = Some(Box::new(Node { value, next: old }));
        self.len += 1;
    }

    pub fn pop(&mut self) -> Option<i64> {
        self.head.take().map(|node| {
            self.head = node.next;
            self.len -= 1;
            node.value
        })
    }

    pub fn peek(&self) -> Option<i64> {
        self.head.as_ref().map(|n| n.value)
    }

    pub fn reverse(&mut self) {
        let mut prev: Option<Box<Node>> = None;
        let mut cur = self.head.take();
        while let Some(mut node) = cur {
            cur = node.next.take();
            node.next = prev;
            prev = Some(node);
        }
        self.head = prev;
    }

    pub fn iter(&self) -> Iter<'_> {
        Iter { next: self.head.as_deref() }
    }
}

impl Default for SimpleLinkedList {
    fn default() -> Self {
        Self::new()
    }
}

impl Drop for SimpleLinkedList {
    // Iterative drop so long lists do not overflow the stack.
    fn drop(&mut self) {
        let mut cur = self.head.take();
        while let Some(mut node) = cur {
            cur = node.next.take();
        }
    }
}

pub struct Iter<'a> {
    next: Option<&'a Node>,
}

impl<'a> Iterator for Iter<'a> {
    type Item = i64;
    fn next(&mut self) -> Option<i64> {
        self.next.map(|node| {
            self.next = node.next.as_deref();
            node.value
        })
    }
}

fn fmt_list<I: Iterator<Item = i64>>(items: I) -> String {
    let parts: Vec<String> = items.map(|x| x.to_string()).collect();
    format!("[{}]", parts.join(","))
}

pub fn run(initial: &[i64], operations: &[(String, i64)]) -> Vec<String> {
    let mut list = SimpleLinkedList::new();
    for &v in initial {
        list.push(v);
    }
    let err = || "error".to_string();
    let mut out = Vec::with_capacity(operations.len());
    for (name, arg) in operations {
        let res = match name.as_str() {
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
        };
        out.push(res);
    }
    out
}
